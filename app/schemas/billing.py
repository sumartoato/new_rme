from datetime import datetime

from pydantic import BaseModel, ConfigDict


class InvoiceItemCreate(BaseModel):
    description: str
    category: str
    qty: int = 1
    unit_price: float


class InvoiceCreate(BaseModel):
    patient_id: int
    encounter_id: int | None = None
    registration_id: int | None = None
    payer_type: str = "umum"
    discount_amount: float = 0
    items: list[InvoiceItemCreate] = []


class InvoiceItemRead(InvoiceItemCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subtotal: float


class InvoiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_number: str
    patient_id: int
    encounter_id: int | None = None
    registration_id: int | None = None
    total_amount: float
    discount_amount: float
    paid_amount: float
    status: str
    payer_type: str
    items: list[InvoiceItemRead] = []


class PaymentCreate(BaseModel):
    amount: float
    payment_method: str = "cash"


class PaymentRead(PaymentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_id: int
    paid_at: datetime
