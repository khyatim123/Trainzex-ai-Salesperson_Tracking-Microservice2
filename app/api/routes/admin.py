from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import require_roles
from app.core.security import hash_password
from app.core.state import users
from app.schemas.user import UserCreate, UserOut

router = APIRouter(prefix="/admins", tags=["admins"])


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_admin(payload: UserCreate, current_user: dict = Depends(require_roles("super_admin"))) -> UserOut:
    if any(user["email"].lower() == payload.email.lower() for user in users.values()):
        raise HTTPException(status_code=400, detail="Admin already exists")
    admin_id = str(uuid4())
    admin = {
        "id": admin_id,
        "company_id": None,
        "role": "admin",
        "full_name": payload.full_name,
        "email": payload.email.lower(),
        "password_hash": hash_password(payload.password),
        "mpin_hash": None,
        "is_active": True,
        "created_at": "now",
    }
    users[admin_id] = admin
    return UserOut(**admin)


@router.get("", response_model=list[UserOut])
def list_admins(current_user: dict = Depends(require_roles("super_admin"))) -> list[UserOut]:
    return [UserOut(**user) for user in users.values() if user["role"] == "admin"]


@router.delete("/{admin_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_admin(admin_id: str, current_user: dict = Depends(require_roles("super_admin"))) -> None:
    if admin_id not in users:
        raise HTTPException(status_code=404, detail="Admin not found")
    users.pop(admin_id, None)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_salesperson(payload: UserCreate, current_user: dict = Depends(require_roles("admin", "super_admin"))) -> UserOut:
    if any(user["email"].lower() == payload.email.lower() for user in users.values()):
        raise HTTPException(status_code=400, detail="Salesperson already exists")
    salesperson_id = str(uuid4())
    salesperson = {
        "id": salesperson_id,
        "company_id": current_user.get("company_id"),
        "role": "salesperson",
        "full_name": payload.full_name,
        "email": payload.email.lower(),
        "password_hash": hash_password(payload.password),
        "mpin_hash": None,
        "is_active": True,
        "created_at": "now",
    }
    users[salesperson_id] = salesperson
    return UserOut(**salesperson)


@router.patch("/{salesperson_id}/activate", response_model=UserOut)
def activate_salesperson(salesperson_id: str, current_user: dict = Depends(require_roles("admin", "super_admin"))) -> UserOut:
    if salesperson_id not in users:
        raise HTTPException(status_code=404, detail="Salesperson not found")
    users[salesperson_id]["is_active"] = True
    return UserOut(**users[salesperson_id])


@router.patch("/{salesperson_id}/deactivate", response_model=UserOut)
def deactivate_salesperson(salesperson_id: str, current_user: dict = Depends(require_roles("admin", "super_admin"))) -> UserOut:
    if salesperson_id not in users:
        raise HTTPException(status_code=404, detail="Salesperson not found")
    users[salesperson_id]["is_active"] = False
    return UserOut(**users[salesperson_id])
