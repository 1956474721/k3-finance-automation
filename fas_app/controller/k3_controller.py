from fastapi import APIRouter, Depends, HTTPException
from fas_app.service.k3_service import K3CloudService, K3DataService
from fas_app.schema.response import DataRequest,ServiceResponse
from typing import Dict,Generator

router = APIRouter(prefix="/k3", tags=["K3"])


# todo get_data_service这个方法会导致每个请求都登录一次,因为你在init中登录了.这里应该改成单例模式避免每个请求登录一次
def get_cloud_service() -> Generator[K3CloudService, None, None]:
    k3_serice = K3CloudService()
    try:
        yield k3_serice
    finally:
        pass

def get_data_service(
    cloud_service: K3CloudService = Depends(get_cloud_service, use_cache=True)
) -> K3DataService:
    return K3DataService(cloud_service=cloud_service)

# todo 响应模型要非常明确的定义,不能为None
@router.post("/revenue", response_model=ServiceResponse)
async def get_revenue_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_revenue_data(request)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


# todo 接口中对于service层的异常没有捕获做出对应的相应
@router.post("/voucher", response_model=ServiceResponse)
async def get_voucher_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_voucher_data(request)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


# todo url应该用/balance-assets
# todo 方法名要和路由有一定的对应,改成get_balance_assets_data
@router.post("/balance-assets", response_model=ServiceResponse)
async def get_balance_assets_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_balance_assets_data(request)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/supplier", response_model=ServiceResponse)
async def get_supplier_data(
        request: DataRequest,
        data_service: K3DataService = Depends(get_data_service)
):
    try:
        return data_service.fetch_supplier_data(request)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")