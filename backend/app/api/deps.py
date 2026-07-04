from collections.abc import Generator

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db

DbSession = Generator[Session, None, None]


def get_db_session(db: Session = Depends(get_db)) -> Session:
    return db


def raise_not_found(resource: str, id: int) -> None:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{resource} with id {id} not found",
    )
