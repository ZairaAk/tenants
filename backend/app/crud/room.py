from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models import Room
from app.schemas.room import RoomCreate, RoomUpdate


class CRUDRoom(CRUDBase[Room, RoomCreate, RoomUpdate]):
    def get_by_room_number(self, db: Session, room_number: str) -> Room | None:
        return db.query(Room).filter(Room.room_number == room_number).first()

    def get_active(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[Room]:
        return (
            db.query(Room)
            .filter(Room.is_active.is_(True))
            .order_by(Room.room_number)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_by_room_number(
        self, db: Session, *, query: str, skip: int = 0, limit: int = 100
    ) -> list[Room]:
        return (
            db.query(Room)
            .filter(Room.room_number.ilike(f"%{query}%"))
            .order_by(Room.room_number)
            .offset(skip)
            .limit(limit)
            .all()
        )


room = CRUDRoom(Room)
