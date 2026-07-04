from fastapi import FastAPI

from app.api.routes.admin import router as admin_router
from app.api.routes.auth import router as auth_router
from app.api.routes.company import router as company_router
from app.api.routes.shift import router as shift_router
from app.api.routes.tracking import router as tracking_router
from app.api.routes.visits import router as visits_router

app = FastAPI(title="Salesperson Live Tracking Management System", version="1.0.0")

app.include_router(auth_router)
app.include_router(company_router)
app.include_router(admin_router)
# app.include_router(salesperson_router)
app.include_router(shift_router)
app.include_router(tracking_router)
app.include_router(visits_router)


@app.get("/health/live")
def health_live() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready")
def health_ready() -> dict[str, str]:
    return {"status": "ready"}
