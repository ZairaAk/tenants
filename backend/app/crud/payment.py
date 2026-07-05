from decimal import Decimal

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import Payment, PaymentType, Tenant
from app.schemas.payment import PaymentCreate, PaymentUpdate


class CRUDPayment(CRUDBase[Payment, PaymentCreate, PaymentUpdate]):
    def get_for_tenant(
        self, db: Session, tenant_id: int, *, skip: int = 0, limit: int = 100
    ) -> list[Payment]:
        return (
            db.query(Payment)
            .filter(Payment.tenant_id == tenant_id)
            .order_by(Payment.payment_date.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_for_monthly_rent(
        self, db: Session, monthly_rent_id: int, *, skip: int = 0, limit: int = 100
    ) -> list[Payment]:
        return (
            db.query(Payment)
            .filter(Payment.monthly_rent_id == monthly_rent_id)
            .order_by(Payment.payment_date.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create(self, db: Session, *, obj_in: PaymentCreate) -> Payment:
        from app.crud.monthly_rent import allocate_advance_balance, monthly_rent as monthly_rent_crud

        db_obj = Payment(**obj_in.model_dump())
        db.add(db_obj)

        if obj_in.payment_type == PaymentType.ADVANCE:
            tenant = db.get(Tenant, obj_in.tenant_id)
            if tenant:
                tenant.advance_balance += obj_in.amount
                db.add(tenant)

                future_rents = (
                    db.query(monthly_rent_crud.model)
                    .filter(
                        monthly_rent_crud.model.tenant_id == obj_in.tenant_id,
                        monthly_rent_crud.model.status != "paid",
                        monthly_rent_crud.model.amount_due > monthly_rent_crud.model.amount_paid,
                    )
                    .order_by(monthly_rent_crud.model.year, monthly_rent_crud.model.month)
                    .all()
                )
                if future_rents:
                    remaining = allocate_advance_balance(future_rents, obj_in.amount)
                    tenant.advance_balance = remaining
                    db.add(tenant)
        elif obj_in.payment_type == PaymentType.RENT and obj_in.monthly_rent_id:
            rent = monthly_rent_crud.get(db, obj_in.monthly_rent_id)
            if rent:
                monthly_rent_crud.apply_payment(db, monthly_rent=rent, amount=obj_in.amount)

        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, *, id: int) -> Payment | None:
        from app.crud.monthly_rent import monthly_rent as monthly_rent_crud
        from app.schemas.monthly_rent import compute_rent_status

        obj = db.get(Payment, id)
        if obj is None:
            return None

        if obj.payment_type == PaymentType.ADVANCE:
            tenant = db.get(Tenant, obj.tenant_id)
            if tenant:
                tenant.advance_balance = max(Decimal("0.00"), tenant.advance_balance - obj.amount)
                db.add(tenant)
        elif obj.payment_type == PaymentType.RENT and obj.monthly_rent_id:
            rent = monthly_rent_crud.get(db, obj.monthly_rent_id)
            if rent:
                rent.amount_paid = max(Decimal("0.00"), rent.amount_paid - obj.amount)
                rent.status = compute_rent_status(rent.amount_due, rent.amount_paid)
                db.add(rent)

        db.delete(obj)
        db.commit()
        return obj


payment = CRUDPayment(Payment)
