from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict


class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    poli_id: int
    appointment_date: date
    appointment_time: time
    notes: str | None = None


class AppointmentRead(AppointmentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str


class AppointmentStatusUpdate(BaseModel):
    status: str


class QueueTicketCreate(BaseModel):
    registration_id: int
    poli_id: int


class QueueTicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    registration_id: int
    poli_id: int
    queue_number: str
    status: str
    called_at: datetime | None = None
