import copy
import json
import time

import requests
from fastapi import HTTPException

from fas_app.config.settings import *
from fas_app.config.req_body import *
from typing import Any
from fas_app.schema.request import *
from fas_app.schema.response import *
from fas_app.service.starrocks_service import InsertToStarrocks
from datetime import datetime, timedelta
# from fas_app.schema.request import


class K3CloudService:
    def __init__(self):
        self.host = K3HOST
        # self.cookies = None
        self.session = requests.Session()
        self.login()

    def login(self):
        response = self.session.post(
            f"{self.host}{k3LoginAPI}",
            json=k3LoginReq
        )
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="登录失败")
        # self.cookies = response.cookies


class K3PostService:
    def __init__(self,config:Any,cloud_service: K3CloudService):
        self.config = config
        self.cloud_service = cloud_service

    def post_response(self, api: str, req: Any):
        post_req = req
        if post_req == k3RevenueCostReportDayReq:
            org_list = json.dumps(self.config.F_BHR_OrgIds)
            post_req = post_req.format(
                field_keys_str=self.config.FieldKeys,
                start_datetime=self.config.F_BHR_BEGINDATE,
                end_datetime=self.config.F_BHR_ENDDATE,
                org_dict_list=org_list,
                customer_group_code=self.config.F_BHR_KHFZ
            ).replace("\'", '\"')
        elif post_req == k3VoucherDayReq:
            org_list = [item.model_dump() for item in self.config.FilterString]
            post_req = post_req.format(
                filter_dict_list=org_list,
                field_keys_str=self.config.FieldKeys
            ).replace("\'", '\"')
        elif post_req == k3SupplierDayReq:
            post_req = post_req.format(
                field_keys_str=self.config.FieldKeys,
                filter_str=self.config.FilterString
            )
        elif post_req == k3BalanceAssetsDayReq:
            book_list = json.dumps(self.config.F_BHR_books)
            accounts_list = json.dumps(self.config.F_BHR_accounts)
            post_req = post_req.format(
                field_keys_str=self.config.FieldKeys,
                books_dict_list=book_list,
                year=self.config.F_BHR_Year,
                end_period=self.config.F_BHR_EndPeriod,
                start_period=self.config.F_BHR_Startperiod,
                accounts_dict_list=accounts_list
            ).replace("\'", '\"')
        else:
            return print(f"请求体未收录，请再次核验请求体格式")
        try:
            post_req = json.loads(post_req)
        except json.JSONDecodeError as e:
            raise HTTPException(status_code=400, detail=f"格式化请求参数失败: {e}")
        response = self.cloud_service.session.post(
            f"{K3HOST}{api}",
            json=post_req
        )
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="请求失败")
        return response

class K3DataService:
    def __init__(self, cloud_service: K3CloudService):
        self.cloud_service = cloud_service
        self.response = None

    def fetch_revenue_data(self, request: DataRequest):
        """
        收入成本表数据拉取到数仓业务实现逻辑
        :param request:
        :return:
        """
        # 实现数据获取逻辑
        try:
            data = request.data
            params = {
                "FieldKeys": "FBILLNO,MXFSEQ,FMANUMBER,FDATE,FDJLX,FQJ,FJD,FCUSTNAME,FCURNAME,FSALORGNAME,FXSY,FMANAME,FWLSM,FJJDW,FPRICEQTY,FMALB,FPTDH,FBWBNAME,FJSHJ,FBHSJE,FBHSJEBWB,FSE,FNOWAVGHL,FCNYBHSJE,FJTZCBRMB",
                "F_BHR_BEGINDATE": data.get("start_date"),
                "F_BHR_ENDDATE": data.get("end_date"),
                "F_BHR_OrgIds": data.get("org_code"),
                "F_BHR_KHFZ": data.get("customer_group")
            }
            step = timedelta(days=1)
            start_date = datetime.strptime(params["F_BHR_BEGINDATE"], "%Y-%m-%d %H:%M:%S")
            end_date = datetime.strptime(params["F_BHR_ENDDATE"], "%Y-%m-%d %H:%M:%S")
            count_steps = (end_date - start_date + timedelta(days=1)) // step
            if (end_date - start_date + timedelta(days=1)) % step > timedelta(days=0):
                count_steps += 1
            request_bodies = []
            for i in range(count_steps):
                # 当前时间窗口的开始日期

                current_start_date = start_date + i * step


                # 当前时间窗口的结束日期
                current_end_date = min(current_start_date + step - timedelta(days=1), end_date)

                # 深拷贝初始请求体
                request_body = copy.deepcopy(params)
                request_body["F_BHR_BEGINDATE"] = current_start_date.strftime("%Y-%m-%d %H:%M:%S")
                request_body["F_BHR_ENDDATE"] = current_end_date.strftime("%Y-%m-%d %H:%M:%S")

                request_bodies.append(request_body)

            for request_body in request_bodies:
                # 请求数据
                try:
                    config = K3RevenueCostConfig.model_validate(request_body)
                    K3Post = K3PostService(config,self.cloud_service)
                    self.response = K3Post.post_response(K3GetSysReportDataAPI,k3RevenueCostReportDayReq)
                    response = RevenueCostApiResponse(**self.response.json())
                    row_count = len(response.Result.Rows)
                    print(f"返回数据的行数: {row_count}")
                    revenue_cost = InsertToStarrocks(response.Result.Rows)
                    revenue_cost.revenue_cost_service()
                except HTTPException as e:
                    raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
        message = {
            "message": "执行数据拉取任务成功"
        }
        return message

    def fetch_voucher_data(self,request: DataRequest):
        """
        凭证查询
        :param request:
        :return:
        """
        try:
            data = request.data
            params = {
                "FieldKeys": "FVOUCHERID,FEntity_FEntryID,FDate,FVOUCHERGROUPNO,FACCOUNTID,FYEAR,FPERIOD,FEXPLANATION,FACCOUNTID.ffullname,FCURRENCYID.fname,FAMOUNTFOR,FDEBIT,FCREDIT,FAccountBookID.fname,FSystemID.fname,FSourceBillKey.fname",
                "FilterString": data.get("filter")
            }
            config = K3VoucherConfig.model_validate(params)
            K3Post = K3PostService(config,self.cloud_service)
            self.response = K3Post.post_response(k3BillQueryAPI,k3VoucherDayReq)
            response_data = self.response.json()
            if isinstance(response_data, list):
                # 将列表包装成字典
                response_data = {"data": response_data}
            response = VoucherResponse(**response_data)
            row_count = len(response.data)
            print(f"返回数据的行数: {row_count}")
            voucher = InsertToStarrocks(response.data)
            voucher.voucher_service()
        except HTTPException as e:
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
        message = {
            "message": "执行数据拉取任务成功"
        }
        return message

    def fetch_balance_assets_data(self, request: DataRequest):
        """

        :param request:
        :return:
        """
        try:
            data = request.data
            params = {
                "FieldKeys":"F_BHR_ACCOUNTBOOK,F_BHR_ORG,F_BHR_PERIOD,FIDENTITYID,F_BHR_ACCOUNTCURRENCY,F_BHR_AccountName,F_BHR_FULLNAME,F_BHR_FLEXNO,F_BHR_flexname,F_BHR_currency,F_BHR_FENDBALANCERMB,F_BHR_FENDBALANCERMB1,F_BHR_FENDBALANCEUSD,F_BHR_FENDBALANCEUSD1",
                "F_BHR_books": data.get("books"),
                "F_BHR_Year": data.get("year"),
                "F_BHR_EndPeriod": data.get("end_period"),
                "F_BHR_Startperiod": data.get("start_period"),
                "F_BHR_accounts": data.get("accounts")
            }
            config = K3BalanceAssetsConfig.model_validate(params)
            K3Post = K3PostService(config,self.cloud_service)
            self.response = K3Post.post_response(K3GetSysReportDataAPI,k3BalanceAssetsDayReq)
            print(self.response.json())
            response = BalanceAssetsApiResponse(**self.response.json())
            row_count = len(response.Result.Rows)
            print(f"返回数据的行数: {row_count}")
            balance_assets = InsertToStarrocks(response.Result.Rows)
            balance_assets.balance_assets_service()
        except HTTPException as e:
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
        message = {
            "message": "执行数据拉取任务成功"
        }
        return message

    def fetch_supplier_data(self, request: DataRequest):
        """

        :param request:
        :return:
        """
        try:
            data = request.data
            params = {
                "FieldKeys":"FSUPPLIERID,FNumber,FUseOrgId,FUseOrgId.fname,FName,FShortName,FGroup.fname,F_CK_FGroup.fname,FAuditDate,FDocumentStatus",
                "FilterString": data.get("filter")
            }
            config = K3SupplierConfig.model_validate(params)
            K3Post = K3PostService(config,self.cloud_service)
            self.response = K3Post.post_response(k3BillQueryAPI,k3SupplierDayReq)
            response_data = self.response.json()
            if isinstance(response_data, list):
                # 将列表包装成字典
                response_data = {"data": response_data}
            print(self.response.json())
            response = SupplierResponse(**response_data)
            row_count = len(response.data)
            print(f"返回数据的行数: {row_count}")
            balance_assets = InsertToStarrocks(response.data)
            balance_assets.supplier_service()
        except HTTPException as e:
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
        message = {
            "message": "执行数据拉取任务成功"
        }
        return message