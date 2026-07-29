from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ClinicalDocument(Base):
    """Stores metadata for uploaded clinical documents (PDF, foto, scan, ECG, hasil radiologi)."""

    __tablename__ = "clinical_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), nullable=False)
    encounter_id: Mapped[int | None] = mapped_column(ForeignKey("encounters.id"))
    doc_type: Mapped[str] = mapped_column(String(50), nullable=False)  # pdf/foto/scan/ecg/radiologi
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    uploaded_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    patient: Mapped["Patient"] = relationship()
    encounter: Mapped["Encounter"] = relationship()


class CpptNote(Base):
    """Catatan Perkembangan Pasien Terintegrasi - integrated progress notes (used in rawat inap/ICU)."""

    __tablename__ = "cppt_notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), nullable=False)
    encounter_id: Mapped[int | None] = mapped_column(ForeignKey("encounters.id"))
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    profession: Mapped[str | None] = mapped_column(String(50))  # dokter/perawat/gizi/farmasi
    note: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    patient: Mapped["Patient"] = relationship()
    encounter: Mapped["Encounter"] = relationship()
