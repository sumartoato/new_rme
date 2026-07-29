from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class DispensingItemCreate(BaseModel):
    prescription_item_id: int
    quantity_dispensed: int
    batch_number: str | None = None
    expired_date: date | None = None


class DispensingCreate(BaseModel):
    prescription_id: int
    items: list[DispensingItemCreate]


class DispensingItemRead(DispensingItemCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class DispensingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    prescription_id: int
    dispensed_at: datetime
    status: str
    items: list[DispensingItemRead] = []


class StockMovementCreate(BaseModel):
    drug_id: int
    movement_type: str
    quantity: int
    reference: str | None = None


class StockMovementRead(StockMovementCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
