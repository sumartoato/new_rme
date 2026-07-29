from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class DispensingRecord(Base):
    __tablename__ = "dispensing_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    prescription_id: Mapped[int] = mapped_column(ForeignKey("prescriptions.id"), nullable=False)
    dispensed_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    dispensed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status: Mapped[str] = mapped_column(String(20), default="completed")

    prescription: Mapped["Prescription"] = relationship()
    items: Mapped[list["DispensingItem"]] = relationship(back_populates="dispensing_record")


class DispensingItem(Base):
    __tablename__ = "dispensing_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    dispensing_record_id: Mapped[int] = mapped_column(ForeignKey("dispensing_records.id"), nullable=False)
    prescription_item_id: Mapped[int] = mapped_column(ForeignKey("prescription_items.id"), nullable=False)
    quantity_dispensed: Mapped[int] = mapped_column(Integer, nullable=False)
    batch_number: Mapped[str | None] = mapped_column(String(50))
    expired_date: Mapped[date | None] = mapped_column(Date)

    dispensing_record: Mapped["DispensingRecord"] = relationship(back_populates="items")
    prescription_item: Mapped["PrescriptionItem"] = relationship()


class StockMovement(Base):
    __tablename__ = "stock_movements"

    id: Mapped[int] = mapped_column(primary_key=True)
    drug_id: Mapped[int] = mapped_column(ForeignKey("drugs.id"), nullable=False)
    movement_type: Mapped[str] = mapped_column(String(20), nullable=False)  # in/out/adjustment
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    reference: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    drug: Mapped["Drug"] = relationship()
