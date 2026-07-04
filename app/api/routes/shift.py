from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import require_roles
from app.core.state import shifts, users
from app.schemas.shift import ShiftCreate, ShiftOut

router = APIRouter(prefix="/shifts", tags=["shifts"])


@router.post("", response_model=ShiftOut, status_code=status.HTTP_201_CREATED)
def create_shift(payload: ShiftCreate, current_user: dict = Depends(require_roles("admin", "super_admin"))) -> ShiftOut:
    if payload.salesperson_id not in users:
        raise HTTPException(status_code=404, detail="Salesperson not found")
    shift_id = str(uuid4())
    shift = {
        "id": shift_id,
        "salesperson_id": payload.salesperson_id,
        "start_time": payload.start_time,
        "end_time": payload.end_time,
        "status": "scheduled",
        "is_active": True,
    }
    shifts[shift_id] = shift
    return ShiftOut(**shift)


@router.patch("/{shift_id}", response_model=ShiftOut)
def update_shift(shift_id: str, payload: ShiftCreate, current_user: dict = Depends(require_roles("admin", "super_admin"))) -> ShiftOut:
    if shift_id not in shifts:
        raise HTTPException(status_code=404, detail="Shift not found")
    shifts[shift_id].update({
        "salesperson_id": payload.salesperson_id,
        "start_time": payload.start_time,
        "end_time": payload.end_time,
    })
    return ShiftOut(**shifts[shift_id])
