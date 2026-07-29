from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.routers import (
    appointment,
    auth,
    billing,
    dashboard,
    master_data,
    pharmacy,
    rawat_jalan,
    registration,
    users,
    web,
)

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

# ---- REST API (Phase 1 modules) ----
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(users.roles_router)
app.include_router(master_data.router)
app.include_router(registration.router)
app.include_router(appointment.router)
app.include_router(rawat_jalan.router)
app.include_router(rawat_jalan.patient_router)
app.include_router(pharmacy.router)
app.include_router(billing.router)
app.include_router(dashboard.router)

# ---- Minimal server-rendered UI ----
app.include_router(web.router)


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "app": settings.app_name}
