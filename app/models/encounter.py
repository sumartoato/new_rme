from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin


class Encounter(Base, TimestampMixin):
    """A single clinical visit (Rawat Jalan / IGD / Rawat Inap) that anchors the EMR record."""

    __tablename__ = "encounters"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), nullable=False)
    registration_id: Mapped[int | None] = mapped_column(ForeignKey("registrations.id"))
    doctor_id: Mapped[int | None] = mapped_column(ForeignKey("doctors.id"))
    poli_id: Mapped[int | None] = mapped_column(ForeignKey("poli.id"))
    encounter_type: Mapped[str] = mapped_column(String(20), default="rawat_jalan")  # rawat_jalan/igd/rawat_inap
    encounter_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status: Mapped[str] = mapped_column(String(20), default="open")  # open/closed

    patient: Mapped["Patient"] = relationship()
    doctor: Mapped["Doctor"] = relationship()
    poli: Mapped["Poli"] = relationship()
    anamnesis: Mapped["Anamnesis"] = relationship(back_populates="encounter", uselist=False)
    vital_signs: Mapped[list["VitalSign"]] = relationship(back_populates="encounter")
    soap_notes: Mapped[list["SoapNote"]] = relationship(back_populates="encounter")
    diagnoses: Mapped[list["EncounterDiagnosis"]] = relationship(back_populates="encounter")
    procedures: Mapped[list["EncounterProcedure"]] = relationship(back_populates="encounter")
    prescriptions: Mapped[list["Prescription"]] = relationship(back_populates="encounter")
    referrals: Mapped[list["Referral"]] = relationship(back_populates="encounter")


class Anamnesis(Base, TimestampMixin):
    __tablename__ = "anamnesis"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.id"), unique=True, nullable=False)
    chief_complaint: Mapped[str | None] = mapped_column(Text)
    present_illness: Mapped[str | None] = mapped_column(Text)
    past_history: Mapped[str | None] = mapped_column(Text)
    family_history: Mapped[str | None] = mapped_column(Text)
    medication_history: Mapped[str | None] = mapped_column(Text)
    allergy_history: Mapped[str | None] = mapped_column(Text)

    encounter: Mapped["Encounter"] = relationship(back_populates="anamnesis")


class VitalSign(Base, TimestampMixin):
    __tablename__ = "vital_signs"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.id"), nullable=False)
    height_cm: Mapped[float | None] = mapped_column(Numeric(5, 1))
    weight_kg: Mapped[float | None] = mapped_column(Numeric(5, 1))
    bmi: Mapped[float | None] = mapped_column(Numeric(5, 2))
    systolic: Mapped[int | None] = mapped_column(Integer)
    diastolic: Mapped[int | None] = mapped_column(Integer)
    temperature_c: Mapped[float | None] = mapped_column(Numeric(4, 1))
    respiration_rate: Mapped[int | None] = mapped_column(Integer)
    pulse_rate: Mapped[int | None] = mapped_column(Integer)
    spo2: Mapped[int | None] = mapped_column(Integer)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    recorded_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))

    encounter: Mapped["Encounter"] = relationship(back_populates="vital_signs")


class SoapNote(Base, TimestampMixin):
    __tablename__ = "soap_notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.id"), nullable=False)
    subjective: Mapped[str | None] = mapped_column(Text)
    objective: Mapped[str | None] = mapped_column(Text)
    assessment: Mapped[str | None] = mapped_column(Text)
    plan: Mapped[str | None] = mapped_column(Text)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))

    encounter: Mapped["Encounter"] = relationship(back_populates="soap_notes")


class EncounterDiagnosis(Base, TimestampMixin):
    __tablename__ = "encounter_diagnoses"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.id"), nullable=False)
    icd10_id: Mapped[int] = mapped_column(ForeignKey("icd10_codes.id"), nullable=False)
    diagnosis_type: Mapped[str] = mapped_column(String(20), default="primary")  # primary/secondary
    notes: Mapped[str | None] = mapped_column(Text)

    encounter: Mapped["Encounter"] = relationship(back_populates="diagnoses")
    icd10: Mapped["Icd10"] = relationship()


class EncounterProcedure(Base, TimestampMixin):
    __tablename__ = "encounter_procedures"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.id"), nullable=False)
    icd9_id: Mapped[int | None] = mapped_column(ForeignKey("icd9cm_codes.id"))
    tariff_id: Mapped[int | None] = mapped_column(ForeignKey("tariffs.id"))
    notes: Mapped[str | None] = mapped_column(Text)

    encounter: Mapped["Encounter"] = relationship(back_populates="procedures")
    icd9: Mapped["Icd9Cm"] = relationship()
    tariff: Mapped["Tariff"] = relationship()


class Prescription(Base, TimestampMixin):
    __tablename__ = "prescriptions"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.id"), nullable=False)
    prescribed_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending/validated/dispensed/cancelled
    notes: Mapped[str | None] = mapped_column(Text)

    encounter: Mapped["Encounter"] = relationship(back_populates="prescriptions")
    items: Mapped[list["PrescriptionItem"]] = relationship(back_populates="prescription")


class PrescriptionItem(Base, TimestampMixin):
    __tablename__ = "prescription_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    prescription_id: Mapped[int] = mapped_column(ForeignKey("prescriptions.id"), nullable=False)
    drug_id: Mapped[int] = mapped_column(ForeignKey("drugs.id"), nullable=False)
    dosage: Mapped[str | None] = mapped_column(String(100))
    frequency: Mapped[str | None] = mapped_column(String(100))
    duration: Mapped[str | None] = mapped_column(String(50))
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    instructions: Mapped[str | None] = mapped_column(Text)
    is_compounded: Mapped[bool] = mapped_column(Boolean, default=False)  # racikan

    prescription: Mapped["Prescription"] = relationship(back_populates="items")
    drug: Mapped["Drug"] = relationship()


class Referral(Base, TimestampMixin):
    __tablename__ = "referrals"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.id"), nullable=False)
    referred_to: Mapped[str] = mapped_column(String(200), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    referral_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    encounter: Mapped["Encounter"] = relationship(back_populates="referrals")
