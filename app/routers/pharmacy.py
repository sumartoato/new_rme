from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import RequireRole, get_current_active_user
from app.models.encounter import Prescription, PrescriptionItem
from app.models.master_data import Drug
from app.models.pharmacy import DispensingItem, DispensingRecord, StockMovement
from app.models.user import User
from app.schemas.pharmacy import (
    DispensingCreate,
    DispensingRead,
    StockMovementCreate,
    StockMovementRead,
)

router = APIRouter(prefix="/api/pharmacy", tags=["Farmasi"])


@router.get("/prescriptions/pending", response_model=list[dict])
def list_pending_prescriptions(db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    prescriptions = (
        db.query(Prescription)
        .options(joinedload(Prescription.items).joinedload(PrescriptionItem.drug))
        .filter(Prescription.status.in_(["pending", "validated"]))
        .all()
    )
    return [
        {
            "id": p.id,
            "encounter_id": p.encounter_id,
            "status": p.status,
            "notes": p.notes,
            "items": [
                {
                    "id": item.id,
                    "drug_id": item.drug_id,
                    "drug_name": item.drug.name,
                    "dosage": item.dosage,
                    "frequency": item.frequency,
                    "quantity": item.quantity,
                    "is_compounded": item.is_compounded,
                }
                for item in p.items
            ],
        }
        for p in prescriptions
    ]


@router.put("/prescriptions/{prescription_id}/validate")
def validate_prescription(
    prescription_id: int, db: Session = Depends(get_db), _=Depends(RequireRole("farmasi"))
):
    prescription = db.get(Prescription, prescription_id)
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")
    prescription.status = "validated"
    db.commit()
    return {"id": prescription.id, "status": prescription.status}


@router.post("/dispense", response_model=DispensingRead, status_code=201)
def dispense_prescription(
    payload: DispensingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(RequireRole("farmasi")),
):
    prescription = db.get(Prescription, payload.prescription_id)
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")

    record = DispensingRecord(prescription_id=prescription.id, dispensed_by_id=user.id)
    db.add(record)
    db.flush()

    for item in payload.items:
        prescription_item = db.get(PrescriptionItem, item.prescription_item_id)
        if not prescription_item or prescription_item.prescription_id != prescription.id:
            raise HTTPException(status_code=400, detail="Invalid prescription item")
        drug = db.get(Drug, prescription_item.drug_id)
        if drug.stock_qty < item.quantity_dispensed:
            raise HTTPException(status_code=400, detail=f"Stok obat {drug.name} tidak cukup")
        drug.stock_qty -= item.quantity_dispensed
        db.add(
            StockMovement(
                drug_id=drug.id,
                movement_type="out",
                quantity=item.quantity_dispensed,
                reference=f"dispensing:{record.id}",
            )
        )
        db.add(DispensingItem(dispensing_record_id=record.id, **item.model_dump()))

    prescription.status = "dispensed"
    db.commit()
    db.refresh(record)
    return record


@router.post("/stock-movements", response_model=StockMovementRead, status_code=201)
def create_stock_movement(
    payload: StockMovementCreate, db: Session = Depends(get_db), _=Depends(RequireRole("farmasi", "admin"))
):
    drug = db.get(Drug, payload.drug_id)
    if not drug:
        raise HTTPException(status_code=404, detail="Drug not found")
    if payload.movement_type == "in":
        drug.stock_qty += payload.quantity
    elif payload.movement_type == "out":
        if drug.stock_qty < payload.quantity:
            raise HTTPException(status_code=400, detail="Stok tidak cukup")
        drug.stock_qty -= payload.quantity
    else:
        drug.stock_qty = payload.quantity
    movement = StockMovement(**payload.model_dump())
    db.add(movement)
    db.commit()
    db.refresh(movement)
    return movement


@router.get("/stock-movements", response_model=list[StockMovementRead])
def list_stock_movements(
    drug_id: int | None = None, db: Session = Depends(get_db), _=Depends(get_current_active_user)
):
    query = db.query(StockMovement)
    if drug_id:
        query = query.filter(StockMovement.drug_id == drug_id)
    return query.order_by(StockMovement.id.desc()).limit(200).all()
