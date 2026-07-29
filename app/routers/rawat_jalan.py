from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import RequireRole, get_current_active_user
from app.models.encounter import (
    Anamnesis,
    Encounter,
    EncounterDiagnosis,
    EncounterProcedure,
    Prescription,
    PrescriptionItem,
    Referral,
    SoapNote,
    VitalSign,
)
from app.models.user import User
from app.schemas.encounter import (
    AnamnesisRead,
    AnamnesisUpsert,
    EncounterCreate,
    EncounterDiagnosisCreate,
    EncounterDiagnosisRead,
    EncounterProcedureCreate,
    EncounterProcedureRead,
    EncounterRead,
    PatientTimelineItem,
    PrescriptionCreate,
    PrescriptionRead,
    ReferralCreate,
    ReferralRead,
    SoapNoteCreate,
    SoapNoteRead,
    VitalSignCreate,
    VitalSignRead,
)
from app.services.numbering import generate_sequence_number

router = APIRouter(prefix="/api/encounters", tags=["Rawat Jalan & EMR"])


def _get_encounter_or_404(db: Session, encounter_id: int) -> Encounter:
    encounter = db.get(Encounter, encounter_id)
    if not encounter:
        raise HTTPException(status_code=404, detail="Encounter not found")
    return encounter


@router.get("", response_model=list[EncounterRead])
def list_encounters(
    patient_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    query = db.query(Encounter)
    if patient_id:
        query = query.filter(Encounter.patient_id == patient_id)
    if status:
        query = query.filter(Encounter.status == status)
    return query.order_by(Encounter.id.desc()).limit(200).all()


@router.post("", response_model=EncounterRead, status_code=201)
def create_encounter(
    payload: EncounterCreate, db: Session = Depends(get_db), _=Depends(RequireRole("dokter", "perawat"))
):
    number = generate_sequence_number(db, Encounter, Encounter.encounter_number, "ENC", pad=6)
    encounter = Encounter(encounter_number=number, **payload.model_dump())
    db.add(encounter)
    db.commit()
    db.refresh(encounter)
    return encounter


@router.get("/{encounter_id}", response_model=EncounterRead)
def get_encounter(encounter_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return _get_encounter_or_404(db, encounter_id)


@router.put("/{encounter_id}/close", response_model=EncounterRead)
def close_encounter(
    encounter_id: int, db: Session = Depends(get_db), _=Depends(RequireRole("dokter"))
):
    encounter = _get_encounter_or_404(db, encounter_id)
    encounter.status = "closed"
    db.commit()
    db.refresh(encounter)
    return encounter


# ---------- Anamnesis ----------
@router.put("/{encounter_id}/anamnesis", response_model=AnamnesisRead)
def upsert_anamnesis(
    encounter_id: int,
    payload: AnamnesisUpsert,
    db: Session = Depends(get_db),
    _=Depends(RequireRole("dokter", "perawat")),
):
    _get_encounter_or_404(db, encounter_id)
    anamnesis = db.query(Anamnesis).filter(Anamnesis.encounter_id == encounter_id).first()
    if not anamnesis:
        anamnesis = Anamnesis(encounter_id=encounter_id, **payload.model_dump())
        db.add(anamnesis)
    else:
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(anamnesis, field, value)
    db.commit()
    db.refresh(anamnesis)
    return anamnesis


# ---------- Vital Signs ----------
@router.post("/{encounter_id}/vital-signs", response_model=VitalSignRead, status_code=201)
def add_vital_sign(
    encounter_id: int,
    payload: VitalSignCreate,
    db: Session = Depends(get_db),
    user: User = Depends(RequireRole("dokter", "perawat")),
):
    _get_encounter_or_404(db, encounter_id)
    data = payload.model_dump()
    bmi = None
    if data.get("height_cm") and data.get("weight_kg"):
        height_m = float(data["height_cm"]) / 100
        if height_m > 0:
            bmi = round(float(data["weight_kg"]) / (height_m**2), 2)
    vital = VitalSign(encounter_id=encounter_id, bmi=bmi, recorded_by_id=user.id, **data)
    db.add(vital)
    db.commit()
    db.refresh(vital)
    return vital


@router.get("/{encounter_id}/vital-signs", response_model=list[VitalSignRead])
def list_vital_signs(encounter_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(VitalSign).filter(VitalSign.encounter_id == encounter_id).order_by(VitalSign.id).all()


# ---------- SOAP ----------
@router.post("/{encounter_id}/soap", response_model=SoapNoteRead, status_code=201)
def add_soap_note(
    encounter_id: int,
    payload: SoapNoteCreate,
    db: Session = Depends(get_db),
    user: User = Depends(RequireRole("dokter")),
):
    _get_encounter_or_404(db, encounter_id)
    note = SoapNote(encounter_id=encounter_id, author_id=user.id, **payload.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("/{encounter_id}/soap", response_model=list[SoapNoteRead])
def list_soap_notes(encounter_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(SoapNote).filter(SoapNote.encounter_id == encounter_id).order_by(SoapNote.id).all()


# ---------- Diagnosis ----------
@router.post("/{encounter_id}/diagnoses", response_model=EncounterDiagnosisRead, status_code=201)
def add_diagnosis(
    encounter_id: int,
    payload: EncounterDiagnosisCreate,
    db: Session = Depends(get_db),
    _=Depends(RequireRole("dokter")),
):
    _get_encounter_or_404(db, encounter_id)
    diagnosis = EncounterDiagnosis(encounter_id=encounter_id, **payload.model_dump())
    db.add(diagnosis)
    db.commit()
    db.refresh(diagnosis)
    return diagnosis


@router.get("/{encounter_id}/diagnoses", response_model=list[EncounterDiagnosisRead])
def list_diagnoses(encounter_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(EncounterDiagnosis).filter(EncounterDiagnosis.encounter_id == encounter_id).all()


# ---------- Procedures (Tindakan) ----------
@router.post("/{encounter_id}/procedures", response_model=EncounterProcedureRead, status_code=201)
def add_procedure(
    encounter_id: int,
    payload: EncounterProcedureCreate,
    db: Session = Depends(get_db),
    _=Depends(RequireRole("dokter", "perawat")),
):
    _get_encounter_or_404(db, encounter_id)
    procedure = EncounterProcedure(encounter_id=encounter_id, **payload.model_dump())
    db.add(procedure)
    db.commit()
    db.refresh(procedure)
    return procedure


@router.get("/{encounter_id}/procedures", response_model=list[EncounterProcedureRead])
def list_procedures(encounter_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(EncounterProcedure).filter(EncounterProcedure.encounter_id == encounter_id).all()


# ---------- Prescriptions (Resep) ----------
@router.post("/{encounter_id}/prescriptions", response_model=PrescriptionRead, status_code=201)
def create_prescription(
    encounter_id: int,
    payload: PrescriptionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(RequireRole("dokter")),
):
    _get_encounter_or_404(db, encounter_id)
    prescription = Prescription(encounter_id=encounter_id, prescribed_by_id=user.id, notes=payload.notes)
    db.add(prescription)
    db.flush()
    for item in payload.items:
        db.add(PrescriptionItem(prescription_id=prescription.id, **item.model_dump()))
    db.commit()
    db.refresh(prescription)
    return prescription


@router.get("/{encounter_id}/prescriptions", response_model=list[PrescriptionRead])
def list_prescriptions(encounter_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return (
        db.query(Prescription)
        .options(joinedload(Prescription.items))
        .filter(Prescription.encounter_id == encounter_id)
        .all()
    )


# ---------- Referrals (Rujukan) ----------
@router.post("/{encounter_id}/referrals", response_model=ReferralRead, status_code=201)
def create_referral(
    encounter_id: int,
    payload: ReferralCreate,
    db: Session = Depends(get_db),
    _=Depends(RequireRole("dokter")),
):
    _get_encounter_or_404(db, encounter_id)
    referral = Referral(encounter_id=encounter_id, **payload.model_dump())
    db.add(referral)
    db.commit()
    db.refresh(referral)
    return referral


# ---------- Patient Timeline (EMR history) ----------
patient_router = APIRouter(prefix="/api/patients", tags=["Rawat Jalan & EMR"])


@patient_router.get("/{patient_id}/timeline", response_model=list[PatientTimelineItem])
def patient_timeline(patient_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    timeline: list[PatientTimelineItem] = []
    encounters = db.query(Encounter).filter(Encounter.patient_id == patient_id).all()
    for encounter in encounters:
        timeline.append(
            PatientTimelineItem(
                type=f"encounter:{encounter.encounter_type}",
                date=encounter.encounter_date,
                summary=f"Kunjungan {encounter.encounter_type} ({encounter.encounter_number})",
                encounter_id=encounter.id,
            )
        )
        for diag in encounter.diagnoses:
            timeline.append(
                PatientTimelineItem(
                    type="diagnosis",
                    date=encounter.encounter_date,
                    summary=f"Diagnosa: {diag.icd10.code} - {diag.icd10.description}",
                    encounter_id=encounter.id,
                )
            )
        for doc in encounter.soap_notes:
            timeline.append(
                PatientTimelineItem(
                    type="soap",
                    date=doc.created_at,
                    summary=f"SOAP: {(doc.assessment or '')[:100]}",
                    encounter_id=encounter.id,
                )
            )
    timeline.sort(key=lambda item: item.date, reverse=True)
    return timeline
