from fastapi import APIRouter

from app.controller.k3 import k3_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(k3_router, tags=["k3"])

