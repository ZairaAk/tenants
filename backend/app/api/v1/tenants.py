from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, raise_not_found
from app.crud import tenant as tenant_crud
from app.schemas.tenant import TenantCreate, TenantResponse, TenantUpdate

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.get("", response_model=list[TenantResponse])
def list_tenants(
    db: Session = Depends(get_db_session),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    active_only: bool = Query(False),
    search: str | None = Query(None, min_length=1),
) -> list[TenantResponse]:
    if search:
        return tenant_crud.search_by_name_or_phone(db, query=search, skip=skip, limit=limit)
    if active_only:
        return tenant_crud.get_active(db, skip=skip, limit=limit)
    return tenant_crud.get_multi(db, skip=skip, limit=limit)


@router.post("", response_model=TenantResponse, status_code=201)
def create_tenant(
    tenant_in: TenantCreate,
    db: Session = Depends(get_db_session),
) -> TenantResponse:
    return tenant_crud.create(db, obj_in=tenant_in)


@router.get("/{tenant_id}", response_model=TenantResponse)
def get_tenant(
    tenant_id: int,
    db: Session = Depends(get_db_session),
) -> TenantResponse:
    tenant = tenant_crud.get(db, tenant_id)
    if not tenant:
        raise_not_found("Tenant", tenant_id)
    return tenant


@router.patch("/{tenant_id}", response_model=TenantResponse)
def update_tenant(
    tenant_id: int,
    tenant_in: TenantUpdate,
    db: Session = Depends(get_db_session),
) -> TenantResponse:
    tenant = tenant_crud.get(db, tenant_id)
    if not tenant:
        raise_not_found("Tenant", tenant_id)
    return tenant_crud.update(db, db_obj=tenant, obj_in=tenant_in)


@router.delete("/{tenant_id}", response_model=TenantResponse)
def delete_tenant(
    tenant_id: int,
    db: Session = Depends(get_db_session),
) -> TenantResponse:
    tenant = tenant_crud.delete(db, id=tenant_id)
    if not tenant:
        raise_not_found("Tenant", tenant_id)
    return tenant
