from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, raise_not_found
from app.crud import monthly_rent as monthly_rent_crud
from app.schemas.monthly_rent import MonthlyRentCreate, MonthlyRentResponse, MonthlyRentUpdate

router = APIRouter(prefix="/monthly-rents", tags=["monthly-rents"])


@router.get("", response_model=list[MonthlyRentResponse])
def list_monthly_rents(
    db: Session = Depends(get_db_session),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    tenant_id: int | None = None,
    room_id: int | None = None,
    year: int | None = Query(None, ge=2000, le=2100),
    month: int | None = Query(None, ge=1, le=12),
) -> list[MonthlyRentResponse]:
    if tenant_id:
        return monthly_rent_crud.get_for_tenant(db, tenant_id, skip=skip, limit=limit)
    if room_id and year and month:
        return monthly_rent_crud.get_for_room_month(db, room_id, year, month)
    return monthly_rent_crud.get_multi(db, skip=skip, limit=limit)


@router.post("/generate", response_model=list[MonthlyRentResponse], status_code=status.HTTP_201_CREATED)
def generate_monthly_rents(
    db: Session = Depends(get_db_session),
    year: int | None = Query(None, ge=2000, le=2100),
    month: int | None = Query(None, ge=1, le=12),
) -> list[MonthlyRentResponse]:
    target_year = year or date.today().year
    target_month = month or date.today().month
    return monthly_rent_crud.generate_for_month(db, year=target_year, month=target_month)


@router.post("", response_model=MonthlyRentResponse, status_code=status.HTTP_201_CREATED)
def create_monthly_rent(
    rent_in: MonthlyRentCreate,
    db: Session = Depends(get_db_session),
) -> MonthlyRentResponse:
    existing = monthly_rent_crud.get_by_tenant_room_month(
        db, rent_in.tenant_id, rent_in.room_id, rent_in.year, rent_in.month
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Monthly rent already exists for this tenant, room, and month",
        )
    return monthly_rent_crud.create(db, obj_in=rent_in)


@router.get("/{rent_id}", response_model=MonthlyRentResponse)
def get_monthly_rent(
    rent_id: int,
    db: Session = Depends(get_db_session),
) -> MonthlyRentResponse:
    rent = monthly_rent_crud.get(db, rent_id)
    if not rent:
        raise_not_found("MonthlyRent", rent_id)
    return rent


@router.patch("/{rent_id}", response_model=MonthlyRentResponse)
def update_monthly_rent(
    rent_id: int,
    rent_in: MonthlyRentUpdate,
    db: Session = Depends(get_db_session),
) -> MonthlyRentResponse:
    rent = monthly_rent_crud.get(db, rent_id)
    if not rent:
        raise_not_found("MonthlyRent", rent_id)
    return monthly_rent_crud.update(db, db_obj=rent, obj_in=rent_in)


@router.delete("/{rent_id}", response_model=MonthlyRentResponse)
def delete_monthly_rent(
    rent_id: int,
    db: Session = Depends(get_db_session),
) -> MonthlyRentResponse:
    rent = monthly_rent_crud.delete(db, id=rent_id)
    if not rent:
        raise_not_found("MonthlyRent", rent_id)
    return rent
