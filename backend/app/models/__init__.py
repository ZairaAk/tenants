import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.core.database import Base


class Floor(str, enum.Enum):
    GROUND = "ground"
    FIRST = "first"
    SECOND = "second"
    UNKNOWN = "unknown"

    @classmethod
    def normalize(cls, value: object) -> "Floor":
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            normalized = value.strip().casefold()
            if normalized in {"ground", "g", "gf", "ground floor", "ground-floor"}:
                return cls.GROUND
            if normalized in {"first", "1st", "1", "first floor", "first-floor"}:
                return cls.FIRST
            if normalized in {"second", "2nd", "2", "second floor", "second-floor"}:
                return cls.SECOND
        return cls.UNKNOWN


def normalize_floor(value: object) -> Floor:
    return Floor.normalize(value)


class RoomType(str, enum.Enum):
    BHK_2 = "2bhk"
    SINGLE = "single"
    UNKNOWN = "unknown"

    @classmethod
    def normalize(cls, value: object) -> "RoomType":
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            normalized = value.strip().casefold()
            if normalized in {"2bhk", "2 bhk", "2-bhk", "bhk2", "bhk 2"}:
                return cls.BHK_2
            if normalized in {"single", "s"}:
                return cls.SINGLE
        return cls.UNKNOWN


def normalize_room_type(value: object) -> RoomType:
    return RoomType.normalize(value)


class RentStatus(enum.StrEnum):
    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"


class PaymentType(enum.StrEnum):
    RENT = "rent"
    ADVANCE = "advance"


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    room_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    floor: Mapped[str] = mapped_column(String(20), nullable=False, default=Floor.GROUND.value)
    room_type: Mapped[str] = mapped_column(String(20), nullable=False, default=RoomType.SINGLE.value)
    monthly_rent: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    @validates("floor")
    def validate_floor(self, _key: str, value: object) -> str:
        return normalize_floor(value).value

    @validates("room_type")
    def validate_room_type(self, _key: str, value: object) -> str:
        return normalize_room_type(value).value

    occupancies: Mapped[list["Occupancy"]] = relationship(
        "Occupancy", back_populates="room", cascade="all, delete-orphan"
    )
    monthly_rents: Mapped[list["MonthlyRent"]] = relationship(
        "MonthlyRent", back_populates="room", cascade="all, delete-orphan"
    )


class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    email: Mapped[str | None] = mapped_column(String(100), nullable=True)
    id_proof: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    advance_balance: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=Decimal("0.00"), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    occupancies: Mapped[list["Occupancy"]] = relationship(
        "Occupancy", back_populates="tenant", cascade="all, delete-orphan"
    )
    monthly_rents: Mapped[list["MonthlyRent"]] = relationship(
        "MonthlyRent", back_populates="tenant", cascade="all, delete-orphan"
    )
    payments: Mapped[list["Payment"]] = relationship(
        "Payment", back_populates="tenant", cascade="all, delete-orphan"
    )


class Occupancy(Base):
    """Links a tenant to a room for a period. move_out_date=null means currently occupied."""

    __tablename__ = "occupancies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False
    )
    move_in_date: Mapped[date] = mapped_column(Date, nullable=False)
    move_out_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="occupancies")
    room: Mapped["Room"] = relationship("Room", back_populates="occupancies")


class MonthlyRent(Base):
    """One rent record per tenant-room-month. Supports partial and paid status."""

    __tablename__ = "monthly_rents"
    __table_args__ = (
        UniqueConstraint("tenant_id", "room_id", "year", "month", name="uq_tenant_room_month"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False
    )
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    month: Mapped[int] = mapped_column(Integer, nullable=False)
    amount_due: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    amount_paid: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=Decimal("0.00"), nullable=False
    )
    status: Mapped[RentStatus] = mapped_column(
        Enum(RentStatus, name="rent_status_enum"),
        default=RentStatus.PENDING,
        nullable=False,
    )
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="monthly_rents")
    room: Mapped["Room"] = relationship("Room", back_populates="monthly_rents")
    payments: Mapped[list["Payment"]] = relationship("Payment", back_populates="monthly_rent")


class Payment(Base):
    """Rent payments link to monthly_rent; advance payments increase tenant.advance_balance."""

    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    monthly_rent_id: Mapped[int | None] = mapped_column(
        ForeignKey("monthly_rents.id", ondelete="SET NULL"), nullable=True
    )
    payment_type: Mapped[PaymentType] = mapped_column(
        Enum(PaymentType, name="payment_type_enum"), nullable=False
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    payment_date: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="payments")
    monthly_rent: Mapped["MonthlyRent | None"] = relationship(
        "MonthlyRent", back_populates="payments"
    )
