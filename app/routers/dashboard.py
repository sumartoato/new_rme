from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_active_user
from app.models.appointment import QueueTicket
from app.models.billing import Invoice
from app.models.encounter import Encounter
from app.models.master_data import Bed, Drug, Patient
from app.models.registration import Registration
from app.schemas.dashboard import DashboardSummary

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard & Laporan"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    today = datetime.now(timezone.utc).date()

    total_patients = db.scalar(select(func.count()).select_from(Patient)) or 0
    today_registrations = (
        db.scalar(
            select(func.count()).select_from(Registration).where(func.date(Registration.registration_date) == today)
        )
        or 0
    )
    today_rawat_jalan = (
        db.scalar(
            select(func.count())
            .select_from(Encounter)
            .where(Encounter.encounter_type == "rawat_jalan")
            .where(func.date(Encounter.encounter_date) == today)
        )
        or 0
    )
    today_revenue = (
        db.scalar(
            select(func.coalesce(func.sum(Invoice.paid_amount), 0)).where(func.date(Invoice.created_at) == today)
        )
        or 0
    )
    active_queue = (
        db.scalar(select(func.count()).select_from(QueueTicket).where(QueueTicket.status == "waiting")) or 0
    )
    low_stock_drugs = (
        db.scalar(select(func.count()).select_from(Drug).where(Drug.stock_qty <= Drug.min_stock)) or 0
    )
    total_beds = db.scalar(select(func.count()).select_from(Bed)) or 0
    occupied_beds = db.scalar(select(func.count()).select_from(Bed).where(Bed.status == "occupied")) or 0
    bor_percent = round((occupied_beds / total_beds) * 100, 2) if total_beds else 0.0

    return DashboardSummary(
        total_patients=total_patients,
        today_registrations=today_registrations,
        today_rawat_jalan=today_rawat_jalan,
        today_revenue=float(today_revenue),
        active_queue=active_queue,
        low_stock_drugs=low_stock_drugs,
        occupied_beds=occupied_beds,
        total_beds=total_beds,
        bor_percent=bor_percent,
    )
