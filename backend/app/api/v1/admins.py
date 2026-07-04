from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, raise_not_found
from app.crud import admin as admin_crud
from app.schemas.admin import AdminCreate, AdminResponse, AdminUpdate

router = APIRouter(prefix="/admins", tags=["admins"])


@router.get("", response_model=list[AdminResponse])
def list_admins(
    db: Session = Depends(get_db_session),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
) -> list[AdminResponse]:
    return admin_crud.get_multi(db, skip=skip, limit=limit)


@router.post("", response_model=AdminResponse, status_code=status.HTTP_201_CREATED)
def create_admin(
    admin_in: AdminCreate,
    db: Session = Depends(get_db_session),
) -> AdminResponse:
    existing = admin_crud.get_by_username(db, admin_in.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already registered",
        )
    return admin_crud.create(db, obj_in=admin_in)


@router.get("/{admin_id}", response_model=AdminResponse)
def get_admin(
    admin_id: int,
    db: Session = Depends(get_db_session),
) -> AdminResponse:
    admin = admin_crud.get(db, admin_id)
    if not admin:
        raise_not_found("Admin", admin_id)
    return admin


@router.patch("/{admin_id}", response_model=AdminResponse)
def update_admin(
    admin_id: int,
    admin_in: AdminUpdate,
    db: Session = Depends(get_db_session),
) -> AdminResponse:
    admin = admin_crud.get(db, admin_id)
    if not admin:
        raise_not_found("Admin", admin_id)
    if admin_in.username:
        existing = admin_crud.get_by_username(db, admin_in.username)
        if existing and existing.id != admin_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already registered",
            )
    return admin_crud.update(db, db_obj=admin, obj_in=admin_in)


@router.delete("/{admin_id}", response_model=AdminResponse)
def delete_admin(
    admin_id: int,
    db: Session = Depends(get_db_session),
) -> AdminResponse:
    admin = admin_crud.delete(db, id=admin_id)
    if not admin:
        raise_not_found("Admin", admin_id)
    return admin
