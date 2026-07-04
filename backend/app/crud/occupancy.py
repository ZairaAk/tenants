from datetime import date

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import Occupancy
from app.schemas.occupancy import OccupancyCreate, OccupancyUpdate


class CRUDOccupancy(CRUDBase[Occupancy, OccupancyCreate, OccupancyUpdate]):
    def get_active_for_room(self, db: Session, room_id: int) -> Occupancy | None:
        return (
            db.query(Occupancy)
            .filter(
                Occupancy.room_id == room_id,
                Occupancy.move_out_date.is_(None),
            )
            .first()
        )

    def get_active_for_tenant(
        self, db: Session, tenant_id: int, *, skip: int = 0, limit: int = 100
    ) -> list[Occupancy]:
        return (
            db.query(Occupancy)
            .filter(
                Occupancy.tenant_id == tenant_id,
                Occupancy.move_out_date.is_(None),
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_history_for_tenant(
        self, db: Session, tenant_id: int, *, skip: int = 0, limit: int = 100
    ) -> list[Occupancy]:
        return (
            db.query(Occupancy)
            .filter(Occupancy.tenant_id == tenant_id)
            .order_by(Occupancy.move_in_date.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_history_for_room(
        self, db: Session, room_id: int, *, skip: int = 0, limit: int = 100
    ) -> list[Occupancy]:
        return (
            db.query(Occupancy)
            .filter(Occupancy.room_id == room_id)
            .order_by(Occupancy.move_in_date.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_vacant_room_ids(self, db: Session) -> list[int]:
        active_room_ids = (
            db.query(Occupancy.room_id)
            .filter(Occupancy.move_out_date.is_(None))
            .distinct()
            .all()
        )
        occupied = {row[0] for row in active_room_ids}
        from app.models import Room

        all_active = db.query(Room.id).filter(Room.is_active.is_(True)).all()
        return [row[0] for row in all_active if row[0] not in occupied]

    def has_overlapping_occupancy(
        self,
        db: Session,
        *,
        room_id: int,
        move_in_date: date,
        move_out_date: date | None,
        exclude_id: int | None = None,
    ) -> bool:
        query = db.query(Occupancy).filter(Occupancy.room_id == room_id)
        if exclude_id is not None:
            query = query.filter(Occupancy.id != exclude_id)

        end = move_out_date or date.max
        overlap = query.filter(
            Occupancy.move_in_date <= end,
            or_(Occupancy.move_out_date.is_(None), Occupancy.move_out_date >= move_in_date),
        ).first()
        return overlap is not None


occupancy = CRUDOccupancy(Occupancy)
