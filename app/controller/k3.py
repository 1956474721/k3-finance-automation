import traceback
from typing import Union, Optional

from fastapi import APIRouter, Body

from app.const.error_codes import ErrorCodes
from app.models.requests import RevenueRequest, VoucherRequest, BalanceAssetsRequest, SupplierRequest, AdjustmentRequest
from app.models.response_model import ResponseModel
from app.service.adjustment import Adjustment
from app.service.income_cost_multi_ledger import IncomeCostMultiLedger
from app.service.supplier import Supplier
from app.service.voucher import Voucher
from app.service.balance_assets import BalanceAssets

k3_router = APIRouter()


# todo 日志.更详细的异常捕获和错误码制定
# todo 日期参数合法性校验
# todo 当前调用不频繁业务场景总体不需要太多优化.后续可以优化成异步
# todo 写入starrocks是用手动拼接成csv格式写入,后续要优化成使用csv库和StringIO来处理
@k3_router.post("/revenue", response_model=ResponseModel)
def revenue(arg: RevenueRequest):
    """
    收入成本表&多账簿查询
    """
    res = ResponseModel()
    try:
        IncomeCostMultiLedger(arg.begin_date, arg.end_date).execute()
    except Exception:
        traceback.print_exc()
        res.code = ErrorCodes.HTTP_400_BAD_REQUEST.code
        res.message = ErrorCodes.HTTP_400_BAD_REQUEST.message
    return res


@k3_router.post("/voucher", response_model=ResponseModel)
def voucher(params: Optional[VoucherRequest] = None):
    """
    凭证查询
    :return:
    """
    res = ResponseModel()
    (Voucher() if params is None else Voucher(params.period, params.year)).execute()
    return res


@k3_router.post("/balance-assets", response_model=ResponseModel)
def balance_assets(params: Optional[BalanceAssetsRequest] = None):
    """
    凭证查询
    :return:
    """
    res = ResponseModel()
    ba = BalanceAssets() if params is None else BalanceAssets(params.start_period, params.end_period, params.year)
    ba.execute()
    return res


@k3_router.post("/supplier", response_model=ResponseModel)
def supplier(params: Optional[SupplierRequest] = None):
    """
    凭证查询
    :return:
    """
    res = ResponseModel()
    (Supplier() if params is None else Supplier(params.filter_str)).execute()
    return res


@k3_router.post("/adjustment", response_model=ResponseModel)
def adjustment(params: Optional[AdjustmentRequest] = None):
    """
    凭证查询
    :return:
    """
    res = ResponseModel()
    (Adjustment() if params is None else Adjustment(params.compare, params.value)).execute()
    return res
