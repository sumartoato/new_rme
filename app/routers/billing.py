from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import RequireRole, get_current_active_user
from app.models.billing import Invoice, InvoiceItem, Payment
from app.models.user import User
from app.schemas.billing import InvoiceCreate, InvoiceRead, PaymentCreate, PaymentRead
from app.services.numbering import generate_sequence_number

router = APIRouter(prefix="/api/billing", tags=["Billing & Kasir"])


@router.get("/invoices", response_model=list[InvoiceRead])
def list_invoices(
    patient_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    query = db.query(Invoice).options(joinedload(Invoice.items))
    if patient_id:
        query = query.filter(Invoice.patient_id == patient_id)
    if status:
        query = query.filter(Invoice.status == status)
    return query.order_by(Invoice.id.desc()).limit(200).all()


@router.post("/invoices", response_model=InvoiceRead, status_code=201)
def create_invoice(
    payload: InvoiceCreate, db: Session = Depends(get_db), _=Depends(RequireRole("kasir"))
):
    number = generate_sequence_number(db, Invoice, Invoice.invoice_number, "INV", pad=6)
    total = sum(item.qty * item.unit_price for item in payload.items) - payload.discount_amount
    invoice = Invoice(
        invoice_number=number,
        patient_id=payload.patient_id,
        encounter_id=payload.encounter_id,
        registration_id=payload.registration_id,
        payer_type=payload.payer_type,
        discount_amount=payload.discount_amount,
        total_amount=max(total, 0),
    )
    db.add(invoice)
    db.flush()
    for item in payload.items:
        db.add(
            InvoiceItem(
                invoice_id=invoice.id,
                description=item.description,
                category=item.category,
                qty=item.qty,
                unit_price=item.unit_price,
                subtotal=item.qty * item.unit_price,
            )
        )
    db.commit()
    db.refresh(invoice)
    return invoice


@router.get("/invoices/{invoice_id}", response_model=InvoiceRead)
def get_invoice(invoice_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    invoice = db.query(Invoice).options(joinedload(Invoice.items)).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


@router.post("/invoices/{invoice_id}/payments", response_model=PaymentRead, status_code=201)
def add_payment(
    invoice_id: int,
    payload: PaymentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(RequireRole("kasir")),
):
    invoice = db.get(Invoice, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if invoice.status == "paid":
        raise HTTPException(status_code=400, detail="Invoice already fully paid")

    payment = Payment(
        invoice_id=invoice.id,
        amount=payload.amount,
        payment_method=payload.payment_method,
        received_by_id=user.id,
    )
    db.add(payment)

    invoice.paid_amount = float(invoice.paid_amount) + payload.amount
    if invoice.paid_amount >= float(invoice.total_amount):
        invoice.status = "paid"
    elif invoice.paid_amount > 0:
        invoice.status = "partial"

    db.commit()
    db.refresh(payment)
    return payment
