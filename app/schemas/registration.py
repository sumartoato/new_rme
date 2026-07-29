from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.master_data import DoctorRead, PatientRead, PoliRead


class RegistrationCreate(BaseModel):
    patient_id: int
    visit_type: str = "rawat_jalan"
    poli_id: int | None = None
    doctor_id: int | None = None
    source: str = "offline"
    notes: str | None = None


class RegistrationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    registration_number: str
    patient_id: int
    visit_type: str
    poli_id: int | None = None
    doctor_id: int | None = None
    registration_date: datetime
    source: str
    status: str
    notes: str | None = None
    patient: PatientRead | None = None
    poli: PoliRead | None = None
    doctor: DoctorRead | None = None


class RegistrationStatusUpdate(BaseModel):
    status: str
