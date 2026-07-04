from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import require_roles
from app.core.state import companies, users
from app.schemas.company import CompanyCreate, CompanyOut

router = APIRouter(prefix="/companies", tags=["companies"])


@router.post("", response_model=CompanyOut, status_code=status.HTTP_201_CREATED)
def create_company(payload: CompanyCreate, current_user: dict = Depends(require_roles("super_admin"))) -> CompanyOut:
    company_id = str(uuid4())
    company = {"id": company_id, "name": payload.name, "status": "active"}
    companies[company_id] = company
    return CompanyOut(**company)


@router.get("", response_model=list[CompanyOut])
def list_companies(current_user: dict = Depends(require_roles("super_admin"))) -> list[CompanyOut]:
    return [CompanyOut(**company) for company in companies.values()]


@router.patch("/{company_id}", response_model=CompanyOut)
def update_company(company_id: str, payload: CompanyCreate, current_user: dict = Depends(require_roles("super_admin"))) -> CompanyOut:
    if company_id not in companies:
        raise HTTPException(status_code=404, detail="Company not found")
    companies[company_id]["name"] = payload.name
    return CompanyOut(**companies[company_id])


@router.patch("/{company_id}/status", response_model=CompanyOut)
def update_company_status(company_id: str, status_value: str, current_user: dict = Depends(require_roles("super_admin"))) -> CompanyOut:
    if company_id not in companies:
        raise HTTPException(status_code=404, detail="Company not found")
    if status_value not in {"active", "inactive"}:
        raise HTTPException(status_code=400, detail="Invalid company status")
    companies[company_id]["status"] = status_value
    return CompanyOut(**companies[company_id])


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_company(company_id: str, current_user: dict = Depends(require_roles("super_admin"))) -> None:
    if company_id not in companies:
        raise HTTPException(status_code=404, detail="Company not found")
    companies.pop(company_id, None)
    for user in users.values():
        if user.get("company_id") == company_id:
            user["is_active"] = False
