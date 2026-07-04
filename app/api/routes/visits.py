from fastapi import APIRouter, Depends

from app.api.deps import require_roles
from app.core.state import tracking_state

router = APIRouter(prefix="/visits", tags=["visits"])


@router.get("/{salesperson_id}", response_model=dict)
def fetch_visits(salesperson_id: str, current_user: dict = Depends(require_roles("admin", "super_admin", "salesperson"))) -> dict:
    state = tracking_state.get(salesperson_id, {})
    return {"salesperson_id": salesperson_id, "state": state}
