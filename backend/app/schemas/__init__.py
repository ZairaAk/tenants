from app.schemas.admin import AdminCreate, AdminResponse, AdminUpdate
from app.schemas.monthly_rent import MonthlyRentCreate, MonthlyRentResponse, MonthlyRentUpdate
from app.schemas.occupancy import OccupancyCreate, OccupancyResponse, OccupancyUpdate
from app.schemas.payment import PaymentCreate, PaymentResponse, PaymentUpdate
from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate
from app.schemas.tenant import TenantCreate, TenantResponse, TenantUpdate

__all__ = [
    "AdminCreate",
    "AdminResponse",
    "AdminUpdate",
    "MonthlyRentCreate",
    "MonthlyRentResponse",
    "MonthlyRentUpdate",
    "OccupancyCreate",
    "OccupancyResponse",
    "OccupancyUpdate",
    "PaymentCreate",
    "PaymentResponse",
    "PaymentUpdate",
    "RoomCreate",
    "RoomResponse",
    "RoomUpdate",
    "TenantCreate",
    "TenantResponse",
    "TenantUpdate",
]
