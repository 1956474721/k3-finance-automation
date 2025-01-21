import os
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import requests
import httpx
import json
from typing import Any, Dict
from fas_app.internal.k3_request import k3LoginReq
# Load environment variables from .env file

from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel
import requests
import copy
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from fas_app.internal.k3_request import k3LoginReq,k3RevenueCostReportDayReq,k3VoucherDayReq,k3SupplierDayReq,k3BalanceAssetsDayReq,K3VoucherConfig,K3RevenueCostConfig,K3BalanceAssetsConfig,K3SupplierConfig
from fas_app.internal.api_url import host,k3LoginAPI,k3RevenueCostBalanceAssetsAPI,k3VoucherSupplierAPI
from fas_app.internal.k3_response import RevenueCostApiResponse, VoucherResponse
from fas_app.logic.service import K3CloudLogin, K3DataReq, InsertToStarrocks

load_dotenv()

app = FastAPI()


class Config(BaseModel):
    app_name: str
    project_env: str
    api_version: str


def get_config() -> Config:
    return Config(
        app_name=os.getenv("APP_NAME", "finance-automation-service"),
        project_env=os.getenv("PROJECT_ENV", "dev"),
        api_version=os.getenv("API_VERSION", "dev")
    )


class Healthz(BaseModel):
    name: str
    env: str
    version: str

class DataRequest(BaseModel):
    data: Dict[str, Any]
@app.post("/K3RevenueCostReq")
def post_revenue_cost(request:DataRequest):
    """

    :param request:
    :return: 返回当前任务完成信息
    """
    # 提取请求体中的data字段
    data = request.data
    params = {
        "FieldKeys": "FBILLNO,FMANUMBER,FDATE,FDJLX,FQJ,FJD,FCUSTNAME,FCURNAME,FSALORGNAME,FXSY,FMANAME,FWLSM,FJJDW,FPRICEQTY,FMALB,FPTDH,FJSHJ,FBWBNAME,FBHSJE,FBHSJEBWB,FSE,FNOWAVGHL,FCNYBHSJE,FJTZCBRMB",
        "F_BHR_BEGINDATE": data.get("start_date"),
        "F_BHR_ENDDATE": data.get("end_date"),
        "F_BHR_OrgIds": data.get("org_code"),
        "F_BHR_KHFZ": data.get("customer_group")
    }

    step = timedelta(days=5)
    start_date = datetime.strptime(params["F_BHR_BEGINDATE"], "%Y-%m-%d %H:%M:%S")
    end_date = datetime.strptime(params["F_BHR_ENDDATE"], "%Y-%m-%d %H:%M:%S")
    count_steps = (end_date - start_date) // step
    if (end_date - start_date) % step > timedelta(days=0):
        count_steps += 1
    request_bodies = []
    for i in range(count_steps):
        # 当前时间窗口的开始日期
        current_start_date = start_date + i * step

        # 当前时间窗口的结束日期
        current_end_date = min(current_start_date + step, end_date)

        # 深拷贝初始请求体
        request_body = copy.deepcopy(params)
        request_body["F_BHR_BEGINDATE"] = current_start_date
        request_body["F_BHR_ENDDATE"] = current_end_date

        request_bodies.append(request_body)
    try:
        k3_login = K3CloudLogin(host)
        k3_login.login()

        for request_body in request_bodies:
            # 请求数据
            config = K3BalanceAssetsConfig.model_validate(request_body)
            K3BalanceAssetsReq = K3DataReq(host=host,config=config,cookies=k3_login.cookies)
            K3BalanceAssetsReq.post_response(k3RevenueCostBalanceAssetsAPI, k3BalanceAssetsDayReq)
            # 数据写入数仓
            response = RevenueCostApiResponse(**K3BalanceAssetsReq.response.json())
            revenue_cost = InsertToStarrocks(response.Result.Rows)
            return revenue_cost.revenue_cost_service()
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"External API request failed: {str(e)}")

@app.post("/K3VoucherReq")
def post_voucher(request:DataRequest):
    # 提取请求体中的data字段
    data = request.data
    params = {
        "FieldKeys": "FDate,FVOUCHERGROUPNO,FYEAR,FPERIOD,FEXPLANATION,FACCOUNTID,FACCOUNTID.ffullname,FCURRENCYID.fname,FAMOUNTFOR,FDEBIT,FCREDIT,FAccountBookID.fname,FSystemID.fname,FSourceBillKey.fname",
        "FilterString":data.get("filter_string"),
        "OrderString":data.get("order_string"),
    }
    try:
        k3_login = K3CloudLogin(host)
        k3_login.login()
        config = K3VoucherConfig.model_validate(params)
        K3Voucher = K3DataReq(host, config, k3_login.cookies)
        K3Voucher.post_response(k3VoucherSupplierAPI, k3VoucherDayReq)
        response = VoucherResponse(data=K3Voucher.response.json())
        voucher = InsertToStarrocks(response)
        return voucher.voucher_service()
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"External API request failed: {str(e)}")

@app.post("/K3SupplierReq")
def post_supplier(request:DataRequest):
    # 提取请求体中的data字段
    data = request.data
    params = {
        "FieldKeys": "",
        "FilterString":data.get("filter")
    }
    try:
        pass
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"External API request failed: {str(e)}")
    return

@app.post("/K3BalanceAssetsReq")
def post_balance_assets(request:DataRequest):
    # 提取请求体中的data字段
    data = request.data
    params = {
        "FieldKeys": "",
        "F_BHR_Startperiod":data.get("start_period"),
        "F_BHR_EndPeriod":data.get("end_period"),
        "F_BHR_Year":data.get("year"),
        "F_BHR_books":data.get("books"),
        "F_BHR_accounts": data.get("accounts")
    }
    try:
        pass
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"External API request failed: {str(e)}")
    return


@app.get("/healthz")
def handle_healthz() -> Healthz:
    config = get_config()
    return Healthz(
        name=config.app_name,
        env=config.project_env,
        version=config.api_version
    )


if __name__ == '__main__':
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)
