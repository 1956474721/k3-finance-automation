from fastapi import APIRouter, Depends
from fas_app.service.k3_service import K3CloudService, K3DataService
from fas_app.schema.response import *

router = APIRouter(prefix="/k3", tags=["K3"])

def get_data_service(
    cloud_service: K3CloudService = Depends()
)->K3DataService:
    return K3DataService(cloud_service=cloud_service)
@router.post("/revenue",response_model=None)
async def get_revenue_data(
    request: DataRequest,
    data_service: K3DataService = Depends(get_data_service)
):
    return data_service.fetch_revenue_data(request)

@router.post("/voucher",response_model=None)
async def get_voucher_data(
    request: DataRequest,
    data_service: K3DataService = Depends(get_data_service)
):
    return data_service.fetch_voucher_data(request)

@router.post("/BalanceAssets",response_model=None)
async def get_voucher_data(
    request: DataRequest,
    data_service: K3DataService = Depends(get_data_service)
):
    return data_service.fetch_balance_assets_data(request)

@router.post("/supplier",response_model=None)
async def get_voucher_data(
    request: DataRequest,
    data_service: K3DataService = Depends(get_data_service)
):
    return data_service.fetch_supplier_data(request)