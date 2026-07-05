from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, raise_not_found
from app.crud import room as room_crud
from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("", response_model=list[RoomResponse])
def list_rooms(
    db: Session = Depends(get_db_session),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    active_only: bool = Query(False),
    search: str | None = Query(None, min_length=1),
) -> list[RoomResponse]:
    if search:
        return room_crud.search_by_room_number(db, query=search, skip=skip, limit=limit)
    if active_only:
        return room_crud.get_active(db, skip=skip, limit=limit)
    return room_crud.get_multi(db, skip=skip, limit=limit)


@router.post("", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(
    room_in: RoomCreate,
    db: Session = Depends(get_db_session),
) -> RoomResponse:
    existing = room_crud.get_by_room_number(db, room_in.room_number)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room number already exists",
        )
    return room_crud.create(db, obj_in=room_in)


@router.get("/{room_id}", response_model=RoomResponse)
def get_room(
    room_id: int,
    db: Session = Depends(get_db_session),
) -> RoomResponse:
    room = room_crud.get(db, room_id)
    if not room:
        raise_not_found("Room", room_id)
    return room


@router.patch("/{room_id}", response_model=RoomResponse)
def update_room(
    room_id: int,
    room_in: RoomUpdate,
    db: Session = Depends(get_db_session),
) -> RoomResponse:
    room = room_crud.get(db, room_id)
    if not room:
        raise_not_found("Room", room_id)
    if room_in.room_number:
        existing = room_crud.get_by_room_number(db, room_in.room_number)
        if existing and existing.id != room_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Room number already exists",
            )
    return room_crud.update(db, db_obj=room, obj_in=room_in)


@router.patch("/{room_id}/vacate", response_model=RoomResponse)
def vacate_room(
    room_id: int,
    db: Session = Depends(get_db_session),
) -> RoomResponse:
    room = room_crud.get(db, room_id)
    if not room:
        raise_not_found("Room", room_id)

    from app.crud.occupancy import occupancy as occupancy_crud

    active_occ = occupancy_crud.get_active_for_room(db, room_id)
    if active_occ:
        active_occ.move_out_date = date.today()
        db.add(active_occ)
        db.commit()
        db.refresh(active_occ)
    return room


@router.delete("/{room_id}", response_model=RoomResponse)
def delete_room(
    room_id: int,
    db: Session = Depends(get_db_session),
) -> RoomResponse:
    room = room_crud.delete(db, id=room_id)
    if not room:
        raise_not_found("Room", room_id)
    return room
