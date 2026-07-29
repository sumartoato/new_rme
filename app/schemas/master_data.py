from datetime import date, time

from pydantic import BaseModel, ConfigDict


class PatientBase(BaseModel):
    nik: str | None = None
    kk_number: str | None = None
    name: str
    gender: str
    birth_place: str | None = None
    birth_date: date | None = None
    address: str | None = None
    phone: str | None = None
    email: str | None = None
    blood_type: str | None = None
    marital_status: str | None = None
    religion: str | None = None
    bpjs_number: str | None = None
    insurance_type: str | None = "umum"
    insurance_number: str | None = None
    emergency_contact_name: str | None = None
    emergency_contact_phone: str | None = None
    allergies: str | None = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    address: str | None = None
    allergies: str | None = None
    is_active: bool | None = None


class PatientRead(PatientBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    mrn: str
    is_active: bool


class PoliBase(BaseModel):
    code: str
    name: str
    description: str | None = None


class PoliCreate(PoliBase):
    pass


class PoliRead(PoliBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool


class DoctorBase(BaseModel):
    name: str
    specialty: str | None = None
    sip_number: str | None = None
    str_number: str | None = None
    phone: str | None = None
    email: str | None = None
    consultation_fee: float | None = None


class DoctorCreate(DoctorBase):
    user_id: int | None = None


class DoctorRead(DoctorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool


class DoctorScheduleCreate(BaseModel):
    doctor_id: int
    poli_id: int
    day_of_week: int
    start_time: time
    end_time: time
    quota: int = 20


class DoctorScheduleRead(DoctorScheduleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class NurseBase(BaseModel):
    name: str
    str_number: str | None = None
    phone: str | None = None


class NurseCreate(NurseBase):
    user_id: int | None = None


class NurseRead(NurseBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool


class RoomCreate(BaseModel):
    code: str
    name: str
    room_type: str | None = None
    floor: str | None = None


class RoomRead(RoomCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class CareClassCreate(BaseModel):
    name: str
    daily_rate: float = 0


class CareClassRead(CareClassCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class BedCreate(BaseModel):
    room_id: int
    code: str
    care_class_id: int | None = None
    status: str = "available"


class BedRead(BedCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class Icd10Create(BaseModel):
    code: str
    description: str


class Icd10Read(Icd10Create):
    model_config = ConfigDict(from_attributes=True)

    id: int


class Icd9Create(BaseModel):
    code: str
    description: str


class Icd9Read(Icd9Create):
    model_config = ConfigDict(from_attributes=True)

    id: int


class DrugBase(BaseModel):
    code: str
    name: str
    category: str | None = None
    form: str | None = None
    unit: str = "pcs"
    price: float = 0
    stock_qty: int = 0
    min_stock: int = 10


class DrugCreate(DrugBase):
    pass


class DrugUpdate(BaseModel):
    name: str | None = None
    price: float | None = None
    stock_qty: int | None = None
    min_stock: int | None = None
    is_active: bool | None = None


class DrugRead(DrugBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool


class TariffBase(BaseModel):
    code: str
    name: str
    category: str
    price: float = 0


class TariffCreate(TariffBase):
    pass


class TariffRead(TariffBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
