from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, raise_not_found
from app.crud import occupancy as occupancy_crud
from app.crud import monthly_rent as monthly_rent_crud
from app.schemas.occupancy import OccupancyCreate, OccupancyResponse, OccupancyUpdate

router = APIRouter(prefix="/occupancies", tags=["occupancies"])


@router.get("", response_model=list[OccupancyResponse])
def list_occupancies(
    db: Session = Depends(get_db_session),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    tenant_id: int | None = None,
    room_id: int | None = None,
    active_only: bool = Query(False),
) -> list[OccupancyResponse]:
    if tenant_id and active_only:
        return occupancy_crud.get_active_for_tenant(db, tenant_id, skip=skip, limit=limit)
    if tenant_id:
        return occupancy_crud.get_history_for_tenant(db, tenant_id, skip=skip, limit=limit)
    if room_id:
        return occupancy_crud.get_history_for_room(db, room_id, skip=skip, limit=limit)
    return occupancy_crud.get_multi(db, skip=skip, limit=limit)


@router.get("/vacant-rooms", response_model=list[int])
def list_vacant_room_ids(db: Session = Depends(get_db_session)) -> list[int]:
    return occupancy_crud.get_vacant_room_ids(db)


@router.post("", response_model=OccupancyResponse, status_code=status.HTTP_201_CREATED)
def create_occupancy(
    occupancy_in: OccupancyCreate,
    db: Session = Depends(get_db_session),
) -> OccupancyResponse:
    if occupancy_crud.has_overlapping_occupancy(
        db,
        room_id=occupancy_in.room_id,
        move_in_date=occupancy_in.move_in_date,
        move_out_date=occupancy_in.move_out_date,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room has overlapping occupancy for the given dates",
        )

    created = occupancy_crud.create(db, obj_in=occupancy_in)
    monthly_rent_crud.ensure_for_occupancy(
        db,
        tenant_id=created.tenant_id,
        room_id=created.room_id,
        year=created.move_in_date.year,
        month=created.move_in_date.month,
    )
    return created


@router.get("/{occupancy_id}", response_model=OccupancyResponse)
def get_occupancy(
    occupancy_id: int,
    db: Session = Depends(get_db_session),
) -> OccupancyResponse:
    occ = occupancy_crud.get(db, occupancy_id)
    if not occ:
        raise_not_found("Occupancy", occupancy_id)
    return occ


@router.patch("/{occupancy_id}", response_model=OccupancyResponse)
def update_occupancy(
    occupancy_id: int,
    occupancy_in: OccupancyUpdate,
    db: Session = Depends(get_db_session),
) -> OccupancyResponse:
    occ = occupancy_crud.get(db, occupancy_id)
    if not occ:
        raise_not_found("Occupancy", occupancy_id)

    room_id = occupancy_in.room_id if occupancy_in.room_id is not None else occ.room_id
    move_in = (
        occupancy_in.move_in_date
        if occupancy_in.move_in_date is not None
        else occ.move_in_date
    )
    move_out = (
        occupancy_in.move_out_date if occupancy_in.move_out_date is not None else occ.move_out_date
    )

    if occupancy_crud.has_overlapping_occupancy(
        db,
        room_id=room_id,
        move_in_date=move_in,
        move_out_date=move_out,
        exclude_id=occupancy_id,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room has overlapping occupancy for the given dates",
        )
    return occupancy_crud.update(db, db_obj=occ, obj_in=occupancy_in)


@router.delete("/{occupancy_id}", response_model=OccupancyResponse)
def delete_occupancy(
    occupancy_id: int,
    db: Session = Depends(get_db_session),
) -> OccupancyResponse:
    occ = occupancy_crud.delete(db, id=occupancy_id)
    if not occ:
        raise_not_found("Occupancy", occupancy_id)
    return occ
