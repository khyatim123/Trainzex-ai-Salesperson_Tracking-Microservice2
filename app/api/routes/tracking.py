from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import require_roles
from app.core.redis_store import redis_store
from app.core.state import location_history, shifts, tracking_state, users
from app.schemas.tracking import TrackingLocationPayload, TrackingStartRequest, TrackingStopRequest

router = APIRouter(prefix="/tracking", tags=["tracking"])


@router.post("/start", response_model=dict)
def start_tracking(payload: TrackingStartRequest, current_user: dict = Depends(require_roles("salesperson"))) -> dict:
    if payload.salesperson_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Cannot start tracking for another salesperson")

    shift = next((item for item in shifts.values() if item.get("salesperson_id") == current_user["id"] and item.get("is_active")), None)
    current_time = datetime.now().time()
    if shift is not None:
        allowed_start = datetime.strptime(shift["start_time"], "%H:%M").time()
        if current_time < allowed_start:
            tracking_state[payload.salesperson_id] = {"status": "PENDING_SHIFT", "started_at": datetime.now(timezone.utc).isoformat()}
            redis_store.set_json(f"tracking:user:{payload.salesperson_id}", {"status": "PENDING_SHIFT"})
            return {"message": "Tracking will start when the assigned shift begins"}

    tracking_state[payload.salesperson_id] = {"status": "TRACKING", "started_at": datetime.now(timezone.utc).isoformat()}
    redis_store.set_json(f"tracking:user:{payload.salesperson_id}", {"status": "TRACKING"})
    return {"message": "Tracking started"}


@router.post("/stop", response_model=dict)
def stop_tracking(payload: TrackingStopRequest, current_user: dict = Depends(require_roles("salesperson"))) -> dict:
    if payload.salesperson_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Cannot stop tracking for another salesperson")
    tracking_state.pop(payload.salesperson_id, None)
    redis_store.set_json(f"tracking:user:{payload.salesperson_id}", {"status": "STOPPED"})
    return {"message": "Tracking stopped"}


@router.post("/checkpoint", response_model=dict, status_code=status.HTTP_201_CREATED)
def save_checkpoint(payload: TrackingLocationPayload, current_user: dict = Depends(require_roles("salesperson"))) -> dict:
    key = f"tracking:user:{current_user['id']}"
    data = {
        "latitude": payload.latitude,
        "longitude": payload.longitude,
        "battery_level": payload.battery_level,
        "speed_kmph": payload.speed_kmph,
        "captured_at": datetime.now(timezone.utc).isoformat(),
    }
    redis_store.set_json(key, data)

    current_tracking = tracking_state.get(current_user["id"], {})
    if current_tracking.get("status") != "TRACKING":
        raise HTTPException(status_code=400, detail="Tracking not active")

    if not current_tracking.get("last_checkpoint"):
        current_tracking["last_checkpoint"] = {"latitude": payload.latitude, "longitude": payload.longitude}
        current_tracking["dwell_minutes"] = 0
    else:
        current_tracking["dwell_minutes"] = current_tracking.get("dwell_minutes", 0) + 1

    if current_tracking.get("dwell_minutes", 0) >= 10:
        location_history.append({
            "salesperson_id": current_user["id"],
            "latitude": payload.latitude,
            "longitude": payload.longitude,
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "dwell_minutes": current_tracking["dwell_minutes"],
        })

    tracking_state[current_user["id"]] = current_tracking

    return {"message": "Location checkpoint saved"}


@router.get("/live/{salesperson_id}", response_model=dict)
def get_live_location(salesperson_id: str, current_user: dict = Depends(require_roles("admin", "super_admin", "salesperson"))) -> dict:
    if current_user["role"] == "salesperson" and current_user["id"] != salesperson_id:
        raise HTTPException(status_code=403, detail="Cannot view another salesperson location")
    return redis_store.get_json(f"tracking:user:{salesperson_id}") or {"status": "idle"}
