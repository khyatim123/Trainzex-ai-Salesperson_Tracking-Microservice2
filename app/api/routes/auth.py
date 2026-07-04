from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user, require_roles
from app.core.security import create_access_token, create_refresh_token, hash_mpin, hash_password, verify_password, verify_mpin
from app.core.state import password_reset_tokens, refresh_tokens, revoked_refresh_tokens, users, utcnow
from app.schemas.auth import LoginRequest, MessageResponse, MPINSetupRequest, MPINUpdateRequest, PasswordForgotRequest, PasswordResetRequest, SignupRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/super-admin/bootstrap", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
def bootstrap_super_admin(payload: SignupRequest) -> MessageResponse:
    if any(user["email"].lower() == payload.email.lower() for user in users.values()):
        raise HTTPException(status_code=400, detail="User already exists")

    user_id = str(uuid4())
    user = {
        "id": user_id,
        "company_id": None,
        "role": "super_admin",
        "full_name": payload.full_name,
        "email": payload.email.lower(),
        "password_hash": hash_password(payload.password),
        "mpin_hash": None,
        "is_active": True,
        "created_at": utcnow().isoformat(),
    }
    users[user_id] = user
    return MessageResponse(message="Super admin bootstrapped", user=UserOut(**user))


@router.post("/signup", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest) -> MessageResponse:
    if any(user["email"].lower() == payload.email.lower() for user in users.values()):
        raise HTTPException(status_code=400, detail="User already exists")

    user_id = str(uuid4())
    user = {
        "id": user_id,
        "company_id": None,
        "role": "salesperson",
        "full_name": payload.full_name,
        "email": payload.email.lower(),
        "password_hash": hash_password(payload.password),
        "mpin_hash": None,
        "is_active": True,
        "created_at": utcnow().isoformat(),
    }
    users[user_id] = user
    return MessageResponse(message="Salesperson signup successful", user=UserOut(**user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    user = next((item for item in users.values() if item["email"].lower() == payload.email.lower()), None)
    if user is None or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.get("is_active", True):
        raise HTTPException(status_code=403, detail="Account disabled")

    family_id = str(uuid4())
    access_token = create_access_token(user["id"], user["role"])
    refresh_token = create_refresh_token(user["id"], user["role"], family_id)
    refresh_tokens[refresh_token] = {
        "user_id": user["id"],
        "family_id": family_id,
        "expires_at": (utcnow().timestamp() + 30 * 24 * 60 * 60),
        "revoked": False,
    }
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/mpin/login", response_model=TokenResponse)
def mpin_login(payload: LoginRequest) -> TokenResponse:
    user = next((item for item in users.values() if item["email"].lower() == payload.email.lower()), None)
    if user is None or user.get("role") != "salesperson" or not user.get("mpin_hash"):
        raise HTTPException(status_code=401, detail="MPIN is not configured")
    if not verify_mpin(payload.password, user["mpin_hash"]):
        raise HTTPException(status_code=401, detail="Invalid MPIN")
    family_id = str(uuid4())
    access_token = create_access_token(user["id"], user["role"])
    refresh_token = create_refresh_token(user["id"], user["role"], family_id)
    refresh_tokens[refresh_token] = {
        "user_id": user["id"],
        "family_id": family_id,
        "expires_at": (utcnow().timestamp() + 30 * 24 * 60 * 60),
        "revoked": False,
    }
    from app.core.state import shifts, tracking_state

    current_time = datetime.now().time()
    shift = next((item for item in shifts.values() if item.get("salesperson_id") == user["id"] and item.get("is_active")), None)
    if shift is None:
        tracking_state[user["id"]] = {"status": "TRACKING", "started_at": datetime.now(timezone.utc).isoformat()}
    else:
        allowed_start = datetime.strptime(shift["start_time"], "%H:%M").time()
        if current_time < allowed_start:
            tracking_state[user["id"]] = {"status": "PENDING_SHIFT", "started_at": datetime.now(timezone.utc).isoformat()}
        else:
            tracking_state[user["id"]] = {"status": "TRACKING", "started_at": datetime.now(timezone.utc).isoformat()}
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/logout")
def logout(refresh_token: str | None = None, current_user: dict = Depends(get_current_user)) -> MessageResponse:
    if refresh_token:
        revoked_refresh_tokens.add(refresh_token)
        refresh_tokens.pop(refresh_token, None)
    return MessageResponse(message="Logged out successfully")


@router.post("/refresh", response_model=TokenResponse)
def refresh(refresh_token: str) -> TokenResponse:
    if refresh_token in revoked_refresh_tokens or refresh_token not in refresh_tokens:
        raise HTTPException(status_code=401, detail="Refresh token revoked")
    entry = refresh_tokens[refresh_token]
    user = users[entry["user_id"]]
    family_id = str(uuid4())
    access_token = create_access_token(user["id"], user["role"])
    new_refresh_token = create_refresh_token(user["id"], user["role"], family_id)
    refresh_tokens.pop(refresh_token, None)
    refresh_tokens[new_refresh_token] = {
        "user_id": user["id"],
        "family_id": family_id,
        "expires_at": (utcnow().timestamp() + 30 * 24 * 60 * 60),
        "revoked": False,
    }
    return TokenResponse(access_token=access_token, refresh_token=new_refresh_token)


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(payload: PasswordForgotRequest) -> MessageResponse:
    user = next((item for item in users.values() if item["email"].lower() == payload.email.lower()), None)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    token = str(uuid4())
    password_reset_tokens[token] = {"user_id": user["id"], "used": False}
    return MessageResponse(message="Password reset link generated", reset_token=token)


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(payload: PasswordResetRequest) -> MessageResponse:
    token = password_reset_tokens.get(payload.token)
    if token is None or token.get("used"):
        raise HTTPException(status_code=400, detail="Invalid or used token")
    user = users[token["user_id"]]
    user["password_hash"] = hash_password(payload.new_password)
    token["used"] = True
    return MessageResponse(message="Password reset successful")


@router.post("/mpin/setup", response_model=MessageResponse)
def setup_mpin(payload: MPINSetupRequest, current_user: dict = Depends(get_current_user)) -> MessageResponse:
    if current_user["role"] != "salesperson":
        raise HTTPException(status_code=403, detail="Only salespeople can set MPIN")
    users[current_user["id"]]["mpin_hash"] = hash_mpin(payload.mpin)
    return MessageResponse(message="MPIN setup successful")


@router.post("/mpin/update", response_model=MessageResponse)
def update_mpin(payload: MPINUpdateRequest, current_user: dict = Depends(get_current_user)) -> MessageResponse:
    if current_user["role"] != "salesperson":
        raise HTTPException(status_code=403, detail="Only salespeople can update MPIN")
    if not verify_mpin(payload.old_mpin, users[current_user["id"]]["mpin_hash"]):
        raise HTTPException(status_code=400, detail="Old MPIN is incorrect")
    users[current_user["id"]]["mpin_hash"] = hash_mpin(payload.new_mpin)
    return MessageResponse(message="MPIN updated successfully")


@router.post("/mpin/reset", response_model=MessageResponse)
def reset_mpin(current_user: dict = Depends(get_current_user)) -> MessageResponse:
    if current_user["role"] != "salesperson":
        raise HTTPException(status_code=403, detail="Only salespeople can reset MPIN")
    users[current_user["id"]]["mpin_hash"] = None
    return MessageResponse(message="MPIN reset successfully")


@router.get("/me", response_model=UserOut)
def get_me(current_user: dict = Depends(get_current_user)) -> UserOut:
    return UserOut(**current_user)
