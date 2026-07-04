from decimal import Decimal

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import MonthlyRent, RentStatus
from app.schemas.monthly_rent import MonthlyRentCreate, MonthlyRentUpdate, compute_rent_status


class CRUDMonthlyRent(CRUDBase[MonthlyRent, MonthlyRentCreate, MonthlyRentUpdate]):
    def get_for_tenant(
        self, db: Session, tenant_id: int, *, skip: int = 0, limit: int = 100
    ) -> list[MonthlyRent]:
        return (
            db.query(MonthlyRent)
            .filter(MonthlyRent.tenant_id == tenant_id)
            .order_by(MonthlyRent.year.desc(), MonthlyRent.month.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_for_room_month(
        self, db: Session, room_id: int, year: int, month: int
    ) -> list[MonthlyRent]:
        return (
            db.query(MonthlyRent)
            .filter(
                MonthlyRent.room_id == room_id,
                MonthlyRent.year == year,
                MonthlyRent.month == month,
            )
            .all()
        )

    def get_by_tenant_room_month(
        self, db: Session, tenant_id: int, room_id: int, year: int, month: int
    ) -> MonthlyRent | None:
        return (
            db.query(MonthlyRent)
            .filter(
                MonthlyRent.tenant_id == tenant_id,
                MonthlyRent.room_id == room_id,
                MonthlyRent.year == year,
                MonthlyRent.month == month,
            )
            .first()
        )

    def create(self, db: Session, *, obj_in: MonthlyRentCreate) -> MonthlyRent:
        db_obj = MonthlyRent(
            **obj_in.model_dump(),
            amount_paid=Decimal("0.00"),
            status=RentStatus.PENDING,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self, db: Session, *, db_obj: MonthlyRent, obj_in: MonthlyRentUpdate
    ) -> MonthlyRent:
        update_data = obj_in.model_dump(exclude_unset=True)
        if "amount_paid" in update_data or "amount_due" in update_data:
            amount_due = update_data.get("amount_due", db_obj.amount_due)
            amount_paid = update_data.get("amount_paid", db_obj.amount_paid)
            update_data["status"] = compute_rent_status(amount_due, amount_paid)
        return super().update(db, db_obj=db_obj, obj_in=update_data)

    def apply_payment(
        self, db: Session, *, monthly_rent: MonthlyRent, amount: Decimal
    ) -> MonthlyRent:
        monthly_rent.amount_paid += amount
        monthly_rent.status = compute_rent_status(monthly_rent.amount_due, monthly_rent.amount_paid)
        db.add(monthly_rent)
        return monthly_rent


monthly_rent = CRUDMonthlyRent(MonthlyRent)
