from fastapi import APIRouter

from app.api.v1 import admins, monthly_rents, occupancies, payments, rooms, tenants

api_router = APIRouter()
api_router.include_router(admins.router)
api_router.include_router(rooms.router)
api_router.include_router(tenants.router)
api_router.include_router(occupancies.router)
api_router.include_router(monthly_rents.router)
api_router.include_router(payments.router)
