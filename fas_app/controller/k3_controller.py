from fastapi import APIRouter, Depends, HTTPException
from fas_app.service.k3_service import K3CloudService, K3DataService
from fas_app.schema.response import DataRequest, ServiceResponse
from typing import Generator

router = APIRouter(prefix="/k3", tags=["K3"])


def get_cloud_service() -> Generator[K3CloudService, None, None]:
    k3_service = K3CloudService()
    try:
        yield k3_service
    finally:
        pass


def get_data_service(
        cloud_service: K3CloudService = Depends(get_cloud_service, use_cache=True)
) -> K3DataService:
    return K3DataService(cloud_service=cloud_service)


@router.post("/revenue", response_model=ServiceResponse)
async def get_revenue_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_revenue_data(request)
    except HTTPException as e:
        raise {"detail": {
            "status": 500,
            "message": f"HTTPException error: {str(e)}"
        }}
    except Exception as e:
        raise {"detail": {
            "status": 500,
            "message": f"Exception error: {str(e)}"
        }}


@router.post("/voucher", response_model=ServiceResponse)
async def get_voucher_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_voucher_data(request)
    except HTTPException as e:
        raise {"detail": {
            "status": 500,
            "message": f"HTTPException error: {str(e)}"
        }}
    except Exception as e:
        raise {"detail": {
            "status": 500,
            "message": f"Exception error: {str(e)}"
        }}


@router.post("/balance-assets", response_model=ServiceResponse)
async def get_balance_assets_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_balance_assets_data(request)
    except HTTPException as e:
        raise {"detail": {
            "status": 500,
            "message": f"HTTPException error: {str(e)}"
        }}
    except Exception as e:
        raise {"detail": {
            "status": 500,
            "message": f"Exception error: {str(e)}"
        }}


@router.post("/supplier", response_model=ServiceResponse)
async def get_supplier_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_supplier_data(request)
    except HTTPException as e:
        raise {"detail": {
            "status": 500,
            "message": f"HTTPException error: {str(e)}"
        }}
    except Exception as e:
        raise {"detail": {
            "status": 500,
            "message": f"Exception error: {str(e)}"
        }}


@router.post("/adjustment", response_model=ServiceResponse)
async def get_adjustment_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_adjustment_data(request)
    except HTTPException as e:
        raise {"detail": {
            "status": 500,
            "message": f"HTTPException error: {str(e)}"
        }}
    except Exception as e:
        raise {"detail": {
            "status": 500,
            "message": f"Exception error: {str(e)}"
        }}
