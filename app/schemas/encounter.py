from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EncounterCreate(BaseModel):
    patient_id: int
    registration_id: int | None = None
    doctor_id: int | None = None
    poli_id: int | None = None
    encounter_type: str = "rawat_jalan"


class EncounterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_number: str
    patient_id: int
    registration_id: int | None = None
    doctor_id: int | None = None
    poli_id: int | None = None
    encounter_type: str
    encounter_date: datetime
    status: str


class AnamnesisUpsert(BaseModel):
    chief_complaint: str | None = None
    present_illness: str | None = None
    past_history: str | None = None
    family_history: str | None = None
    medication_history: str | None = None
    allergy_history: str | None = None


class AnamnesisRead(AnamnesisUpsert):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_id: int


class VitalSignCreate(BaseModel):
    height_cm: float | None = None
    weight_kg: float | None = None
    systolic: int | None = None
    diastolic: int | None = None
    temperature_c: float | None = None
    respiration_rate: int | None = None
    pulse_rate: int | None = None
    spo2: int | None = None


class VitalSignRead(VitalSignCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_id: int
    bmi: float | None = None
    recorded_at: datetime


class SoapNoteCreate(BaseModel):
    subjective: str | None = None
    objective: str | None = None
    assessment: str | None = None
    plan: str | None = None


class SoapNoteRead(SoapNoteCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_id: int
    created_at: datetime


class EncounterDiagnosisCreate(BaseModel):
    icd10_id: int
    diagnosis_type: str = "primary"
    notes: str | None = None


class EncounterDiagnosisRead(EncounterDiagnosisCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_id: int


class EncounterProcedureCreate(BaseModel):
    icd9_id: int | None = None
    tariff_id: int | None = None
    notes: str | None = None


class EncounterProcedureRead(EncounterProcedureCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_id: int


class PrescriptionItemCreate(BaseModel):
    drug_id: int
    dosage: str | None = None
    frequency: str | None = None
    duration: str | None = None
    quantity: int = 1
    instructions: str | None = None
    is_compounded: bool = False


class PrescriptionCreate(BaseModel):
    notes: str | None = None
    items: list[PrescriptionItemCreate]


class PrescriptionItemRead(PrescriptionItemCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class PrescriptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_id: int
    status: str
    notes: str | None = None
    items: list[PrescriptionItemRead] = []


class ReferralCreate(BaseModel):
    referred_to: str
    reason: str | None = None


class ReferralRead(ReferralCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_id: int
    referral_date: datetime


class PatientTimelineItem(BaseModel):
    type: str
    date: datetime
    summary: str
    encounter_id: int | None = None
