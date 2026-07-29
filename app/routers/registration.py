from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import RequireRole, get_current_active_user
from app.models.registration import Registration
from app.schemas.registration import RegistrationCreate, RegistrationRead, RegistrationStatusUpdate
from app.services.numbering import generate_sequence_number

router = APIRouter(prefix="/api/registrations", tags=["Pendaftaran"])


def _with_relations(query):
    return query.options(
        joinedload(Registration.patient),
        joinedload(Registration.poli),
        joinedload(Registration.doctor),
    )


@router.get("", response_model=list[RegistrationRead])
def list_registrations(
    status: str | None = None,
    patient_id: int | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    query = _with_relations(db.query(Registration))
    if status:
        query = query.filter(Registration.status == status)
    if patient_id:
        query = query.filter(Registration.patient_id == patient_id)
    return query.order_by(Registration.id.desc()).limit(200).all()


@router.post("", response_model=RegistrationRead, status_code=201)
def create_registration(
    payload: RegistrationCreate, db: Session = Depends(get_db), _=Depends(RequireRole("pendaftaran"))
):
    reg_number = generate_sequence_number(db, Registration, Registration.registration_number, "REG", pad=5)
    registration = Registration(registration_number=reg_number, **payload.model_dump())
    db.add(registration)
    db.commit()
    db.refresh(registration)
    return _with_relations(db.query(Registration)).filter(Registration.id == registration.id).first()


@router.get("/{registration_id}", response_model=RegistrationRead)
def get_registration(
    registration_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)
):
    registration = _with_relations(db.query(Registration)).filter(Registration.id == registration_id).first()
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")
    return registration


@router.put("/{registration_id}/status", response_model=RegistrationRead)
def update_registration_status(
    registration_id: int,
    payload: RegistrationStatusUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    registration = db.get(Registration, registration_id)
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")
    registration.status = payload.status
    db.commit()
    return _with_relations(db.query(Registration)).filter(Registration.id == registration_id).first()
