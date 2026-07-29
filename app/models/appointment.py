from __future__ import annotations

from datetime import date, datetime, time

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, Time, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin


class Appointment(Base, TimestampMixin):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), nullable=False)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.id"), nullable=False)
    poli_id: Mapped[int] = mapped_column(ForeignKey("poli.id"), nullable=False)
    appointment_date: Mapped[date] = mapped_column(Date, nullable=False)
    appointment_time: Mapped[time] = mapped_column(Time, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="booked")  # booked/confirmed/cancelled/completed
    notes: Mapped[str | None] = mapped_column(Text)

    patient: Mapped["Patient"] = relationship()
    doctor: Mapped["Doctor"] = relationship()
    poli: Mapped["Poli"] = relationship()


class QueueTicket(Base, TimestampMixin):
    __tablename__ = "queue_tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    registration_id: Mapped[int] = mapped_column(ForeignKey("registrations.id"), nullable=False)
    poli_id: Mapped[int] = mapped_column(ForeignKey("poli.id"), nullable=False)
    queue_number: Mapped[str] = mapped_column(String(10), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="waiting")  # waiting/called/done/skipped
    called_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    registration: Mapped["Registration"] = relationship()
    poli: Mapped["Poli"] = relationship()
