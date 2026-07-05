from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import Tenant
from app.schemas.tenant import TenantCreate, TenantUpdate


class CRUDTenant(CRUDBase[Tenant, TenantCreate, TenantUpdate]):
    def get_active(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[Tenant]:
        return (
            db.query(Tenant)
            .filter(Tenant.is_active.is_(True))
            .order_by(Tenant.name)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_by_name_or_phone(
        self, db: Session, *, query: str, skip: int = 0, limit: int = 100
    ) -> list[Tenant]:
        return (
            db.query(Tenant)
            .filter(Tenant.name.ilike(f"%{query}%") | Tenant.phone.ilike(f"%{query}%"))
            .order_by(Tenant.name)
            .offset(skip)
            .limit(limit)
            .all()
        )


tenant = CRUDTenant(Tenant)
