import traceback
from typing import Union

from fastapi import APIRouter, Body

from app.const.error_codes import ErrorCodes
from app.models.requests import RevenueRequest, VoucherRequest
from app.models.response_model import ResponseModel
from app.service.income_cost_multi_ledger import IncomeCostMultiLedger
from app.service.voucher import Voucher

k3_router = APIRouter()


# todo 日志.更详细的异常捕获和错误码制定
@k3_router.post("/revenue", response_model=ResponseModel)
def revenue(arg: RevenueRequest):
    """
    收入成本表&多账簿查询
    """
    res = ResponseModel()
    try:
        IncomeCostMultiLedger(arg.begin_date, arg.end_date)
    except Exception as e:
        traceback.print_exc()
        res.code = ErrorCodes.HTTP_400_BAD_REQUEST.code
        res.message = ErrorCodes.HTTP_400_BAD_REQUEST.message
    return res


@k3_router.post("/voucher", response_model=ResponseModel)
def voucher(params: Union[VoucherRequest, None] = Body(default=None)):
    """
    凭证查询
    :return:
    """
    res = ResponseModel()
    Voucher() if params is None else Voucher(params.period, params.year)
    return res
