from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import RequireRole, get_current_active_user
from app.models.master_data import (
    Bed,
    CareClass,
    Doctor,
    DoctorSchedule,
    Drug,
    Icd9Cm,
    Icd10,
    Nurse,
    Patient,
    Poli,
    Room,
    Tariff,
)
from app.schemas.master_data import (
    BedCreate,
    BedRead,
    CareClassCreate,
    CareClassRead,
    DoctorCreate,
    DoctorRead,
    DoctorScheduleCreate,
    DoctorScheduleRead,
    DrugCreate,
    DrugRead,
    DrugUpdate,
    Icd9Create,
    Icd9Read,
    Icd10Create,
    Icd10Read,
    NurseCreate,
    NurseRead,
    PatientCreate,
    PatientRead,
    PatientUpdate,
    PoliCreate,
    PoliRead,
    RoomCreate,
    RoomRead,
    TariffCreate,
    TariffRead,
)
from app.services.numbering import generate_sequence_number

router = APIRouter(prefix="/api", tags=["Master Data"])


# ---------- Patients ----------
@router.get("/patients", response_model=list[PatientRead])
def list_patients(
    q: str | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    query = db.query(Patient)
    if q:
        like = f"%{q}%"
        query = query.filter((Patient.name.ilike(like)) | (Patient.mrn.ilike(like)) | (Patient.nik.ilike(like)))
    return query.order_by(Patient.id.desc()).limit(200).all()


@router.post("/patients", response_model=PatientRead, status_code=201)
def create_patient(
    payload: PatientCreate,
    db: Session = Depends(get_db),
    _=Depends(RequireRole("pendaftaran")),
):
    mrn = generate_sequence_number(db, Patient, Patient.mrn, "MRN", pad=5)
    patient = Patient(mrn=mrn, **payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("/patients/{patient_id}", response_model=PatientRead)
def get_patient(patient_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.put("/patients/{patient_id}", response_model=PatientRead)
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    db: Session = Depends(get_db),
    _=Depends(RequireRole("pendaftaran")),
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return patient


# ---------- Poli ----------
@router.get("/poli", response_model=list[PoliRead])
def list_poli(db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(Poli).order_by(Poli.name).all()


@router.post("/poli", response_model=PoliRead, status_code=201)
def create_poli(payload: PoliCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    poli = Poli(**payload.model_dump())
    db.add(poli)
    db.commit()
    db.refresh(poli)
    return poli


# ---------- Doctors ----------
@router.get("/doctors", response_model=list[DoctorRead])
def list_doctors(db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(Doctor).order_by(Doctor.name).all()


@router.post("/doctors", response_model=DoctorRead, status_code=201)
def create_doctor(payload: DoctorCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    doctor = Doctor(**payload.model_dump())
    db.add(doctor)
    db.commit()
    db.refresh(doctor)
    return doctor


@router.get("/doctors/{doctor_id}", response_model=DoctorRead)
def get_doctor(doctor_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    doctor = db.get(Doctor, doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor


@router.post("/doctor-schedules", response_model=DoctorScheduleRead, status_code=201)
def create_doctor_schedule(
    payload: DoctorScheduleCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))
):
    schedule = DoctorSchedule(**payload.model_dump())
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


@router.get("/doctor-schedules", response_model=list[DoctorScheduleRead])
def list_doctor_schedules(
    doctor_id: int | None = None, db: Session = Depends(get_db), _=Depends(get_current_active_user)
):
    query = db.query(DoctorSchedule)
    if doctor_id:
        query = query.filter(DoctorSchedule.doctor_id == doctor_id)
    return query.all()


# ---------- Nurses ----------
@router.get("/nurses", response_model=list[NurseRead])
def list_nurses(db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(Nurse).order_by(Nurse.name).all()


@router.post("/nurses", response_model=NurseRead, status_code=201)
def create_nurse(payload: NurseCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    nurse = Nurse(**payload.model_dump())
    db.add(nurse)
    db.commit()
    db.refresh(nurse)
    return nurse


# ---------- Rooms & Beds ----------
@router.get("/rooms", response_model=list[RoomRead])
def list_rooms(db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(Room).order_by(Room.code).all()


@router.post("/rooms", response_model=RoomRead, status_code=201)
def create_room(payload: RoomCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    room = Room(**payload.model_dump())
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


@router.get("/care-classes", response_model=list[CareClassRead])
def list_care_classes(db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return db.query(CareClass).all()


@router.post("/care-classes", response_model=CareClassRead, status_code=201)
def create_care_class(payload: CareClassCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    care_class = CareClass(**payload.model_dump())
    db.add(care_class)
    db.commit()
    db.refresh(care_class)
    return care_class


@router.get("/beds", response_model=list[BedRead])
def list_beds(
    status: str | None = None, db: Session = Depends(get_db), _=Depends(get_current_active_user)
):
    query = db.query(Bed)
    if status:
        query = query.filter(Bed.status == status)
    return query.all()


@router.post("/beds", response_model=BedRead, status_code=201)
def create_bed(payload: BedCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    bed = Bed(**payload.model_dump())
    db.add(bed)
    db.commit()
    db.refresh(bed)
    return bed


@router.put("/beds/{bed_id}/status", response_model=BedRead)
def update_bed_status(
    bed_id: int, status: str, db: Session = Depends(get_db), _=Depends(RequireRole("admin", "perawat"))
):
    bed = db.get(Bed, bed_id)
    if not bed:
        raise HTTPException(status_code=404, detail="Bed not found")
    bed.status = status
    db.commit()
    db.refresh(bed)
    return bed


# ---------- ICD-10 / ICD-9-CM ----------
@router.get("/icd10", response_model=list[Icd10Read])
def list_icd10(q: str | None = None, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    query = db.query(Icd10)
    if q:
        like = f"%{q}%"
        query = query.filter((Icd10.code.ilike(like)) | (Icd10.description.ilike(like)))
    return query.limit(50).all()


@router.post("/icd10", response_model=Icd10Read, status_code=201)
def create_icd10(payload: Icd10Create, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    entry = Icd10(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/icd9", response_model=list[Icd9Read])
def list_icd9(q: str | None = None, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    query = db.query(Icd9Cm)
    if q:
        like = f"%{q}%"
        query = query.filter((Icd9Cm.code.ilike(like)) | (Icd9Cm.description.ilike(like)))
    return query.limit(50).all()


@router.post("/icd9", response_model=Icd9Read, status_code=201)
def create_icd9(payload: Icd9Create, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    entry = Icd9Cm(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


# ---------- Drugs ----------
@router.get("/drugs", response_model=list[DrugRead])
def list_drugs(
    q: str | None = None,
    low_stock: bool = False,
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    query = db.query(Drug)
    if q:
        like = f"%{q}%"
        query = query.filter((Drug.name.ilike(like)) | (Drug.code.ilike(like)))
    if low_stock:
        query = query.filter(Drug.stock_qty <= Drug.min_stock)
    return query.order_by(Drug.name).all()


@router.post("/drugs", response_model=DrugRead, status_code=201)
def create_drug(payload: DrugCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin", "farmasi"))):
    drug = Drug(**payload.model_dump())
    db.add(drug)
    db.commit()
    db.refresh(drug)
    return drug


@router.put("/drugs/{drug_id}", response_model=DrugRead)
def update_drug(
    drug_id: int,
    payload: DrugUpdate,
    db: Session = Depends(get_db),
    _=Depends(RequireRole("admin", "farmasi")),
):
    drug = db.get(Drug, drug_id)
    if not drug:
        raise HTTPException(status_code=404, detail="Drug not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(drug, field, value)
    db.commit()
    db.refresh(drug)
    return drug


# ---------- Tariffs ----------
@router.get("/tariffs", response_model=list[TariffRead])
def list_tariffs(
    category: str | None = None, db: Session = Depends(get_db), _=Depends(get_current_active_user)
):
    query = db.query(Tariff)
    if category:
        query = query.filter(Tariff.category == category)
    return query.all()


@router.post("/tariffs", response_model=TariffRead, status_code=201)
def create_tariff(payload: TariffCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    tariff = Tariff(**payload.model_dump())
    db.add(tariff)
    db.commit()
    db.refresh(tariff)
    return tariff
