from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin


class Registration(Base, TimestampMixin):
    __tablename__ = "registrations"

    id: Mapped[int] = mapped_column(primary_key=True)
    registration_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), nullable=False)
    visit_type: Mapped[str] = mapped_column(String(20), nullable=False)  # rawat_jalan/rawat_inap/igd
    poli_id: Mapped[int | None] = mapped_column(ForeignKey("poli.id"))
    doctor_id: Mapped[int | None] = mapped_column(ForeignKey("doctors.id"))
    registration_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    source: Mapped[str] = mapped_column(String(20), default="offline")  # online/offline
    status: Mapped[str] = mapped_column(String(20), default="waiting")  # waiting/in_progress/done/cancelled
    notes: Mapped[str | None] = mapped_column(Text)

    patient: Mapped["Patient"] = relationship()
    poli: Mapped["Poli"] = relationship()
    doctor: Mapped["Doctor"] = relationship()
