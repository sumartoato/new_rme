from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import RequireRole, get_current_active_user
from app.models.appointment import Appointment, QueueTicket
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentStatusUpdate,
    QueueTicketCreate,
    QueueTicketRead,
)

router = APIRouter(prefix="/api", tags=["Appointment & Antrian"])


# ---------- Appointments ----------
@router.get("/appointments", response_model=list[AppointmentRead])
def list_appointments(
    doctor_id: int | None = None,
    patient_id: int | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    query = db.query(Appointment)
    if doctor_id:
        query = query.filter(Appointment.doctor_id == doctor_id)
    if patient_id:
        query = query.filter(Appointment.patient_id == patient_id)
    return query.order_by(Appointment.appointment_date.desc()).limit(200).all()


@router.post("/appointments", response_model=AppointmentRead, status_code=201)
def create_appointment(
    payload: AppointmentCreate, db: Session = Depends(get_db), _=Depends(get_current_active_user)
):
    appointment = Appointment(**payload.model_dump())
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


@router.put("/appointments/{appointment_id}/status", response_model=AppointmentRead)
def update_appointment_status(
    appointment_id: int,
    payload: AppointmentStatusUpdate,
    db: Session = Depends(get_db),
    _=Depends(RequireRole("pendaftaran")),
):
    appointment = db.get(Appointment, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    appointment.status = payload.status
    db.commit()
    db.refresh(appointment)
    return appointment


# ---------- Queue ----------
@router.post("/queue", response_model=QueueTicketRead, status_code=201)
def create_queue_ticket(
    payload: QueueTicketCreate, db: Session = Depends(get_db), _=Depends(RequireRole("pendaftaran"))
):
    today = datetime.now(timezone.utc).date()
    count_today = db.scalar(
        select(func.count())
        .select_from(QueueTicket)
        .where(QueueTicket.poli_id == payload.poli_id)
        .where(func.date(QueueTicket.created_at) == today)
    ) or 0
    queue_number = str(count_today + 1).zfill(3)
    ticket = QueueTicket(
        registration_id=payload.registration_id,
        poli_id=payload.poli_id,
        queue_number=queue_number,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/queue", response_model=list[QueueTicketRead])
def list_queue(
    poli_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    query = db.query(QueueTicket)
    if poli_id:
        query = query.filter(QueueTicket.poli_id == poli_id)
    if status:
        query = query.filter(QueueTicket.status == status)
    return query.order_by(QueueTicket.id).all()


@router.put("/queue/{ticket_id}/call", response_model=QueueTicketRead)
def call_queue_ticket(ticket_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    ticket = db.get(QueueTicket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Queue ticket not found")
    ticket.status = "called"
    ticket.called_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.put("/queue/{ticket_id}/done", response_model=QueueTicketRead)
def finish_queue_ticket(ticket_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    ticket = db.get(QueueTicket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Queue ticket not found")
    ticket.status = "done"
    db.commit()
    db.refresh(ticket)
    return ticket
