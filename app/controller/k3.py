import traceback

from fastapi import APIRouter

from app.const.error_codes import ErrorCodes
from app.models.requests import RevenueRequest
from app.models.response_model import ResponseModel
from app.service.income_cost_multi_ledger import IncomeCostMultiLedger

k3_router = APIRouter()


@k3_router.post("/revenue", response_model=ResponseModel)
def revenue(arg: RevenueRequest):
    res = ResponseModel()
    try:
        client = IncomeCostMultiLedger(arg.begin_date, arg.end_date)
        client.fetch_and_save()
    except Exception as e:
        traceback.print_exc()
        res.code = ErrorCodes.HTTP_400_BAD_REQUEST.code
        res.message = ErrorCodes.HTTP_400_BAD_REQUEST.message
    return res
