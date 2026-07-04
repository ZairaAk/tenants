from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, raise_not_found
from app.crud import payment as payment_crud
from app.schemas.payment import PaymentCreate, PaymentResponse, PaymentUpdate

router = APIRouter(prefix="/payments", tags=["payments"])


@router.get("", response_model=list[PaymentResponse])
def list_payments(
    db: Session = Depends(get_db_session),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    tenant_id: int | None = None,
    monthly_rent_id: int | None = None,
) -> list[PaymentResponse]:
    if tenant_id:
        return payment_crud.get_for_tenant(db, tenant_id, skip=skip, limit=limit)
    if monthly_rent_id:
        return payment_crud.get_for_monthly_rent(db, monthly_rent_id, skip=skip, limit=limit)
    return payment_crud.get_multi(db, skip=skip, limit=limit)


@router.post("", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def create_payment(
    payment_in: PaymentCreate,
    db: Session = Depends(get_db_session),
) -> PaymentResponse:
    return payment_crud.create(db, obj_in=payment_in)


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db_session),
) -> PaymentResponse:
    payment = payment_crud.get(db, payment_id)
    if not payment:
        raise_not_found("Payment", payment_id)
    return payment


@router.patch("/{payment_id}", response_model=PaymentResponse)
def update_payment(
    payment_id: int,
    payment_in: PaymentUpdate,
    db: Session = Depends(get_db_session),
) -> PaymentResponse:
    payment = payment_crud.get(db, payment_id)
    if not payment:
        raise_not_found("Payment", payment_id)
    return payment_crud.update(db, db_obj=payment, obj_in=payment_in)


@router.delete("/{payment_id}", response_model=PaymentResponse)
def delete_payment(
    payment_id: int,
    db: Session = Depends(get_db_session),
) -> PaymentResponse:
    payment = payment_crud.delete(db, id=payment_id)
    if not payment:
        raise_not_found("Payment", payment_id)
    return payment
