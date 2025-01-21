from datetime import datetime
from urllib.parse import quote_plus

from fastapi import HTTPException,Depends
from fas_app.data.SQLAlchemy import RevenueCostK3, VoucherK3, SessionLocal
from sqlalchemy.orm import Session,sessionmaker
from sqlalchemy import create_engine
import requests
import json
from typing import Any, List

from fas_app.internal.k3_request import k3LoginReq,k3RevenueCostReportDayReq,k3VoucherDayReq,k3SupplierDayReq,k3BalanceAssetsDayReq,K3VoucherConfig,K3RevenueCostConfig,K3BalanceAssetsConfig,K3SupplierConfig
from fas_app.internal.api_url import host,k3LoginAPI,k3RevenueCostBalanceAssetsAPI,k3VoucherSupplierAPI
from fas_app.internal.k3_response import RevenueCostApiResponse,VoucherResponse

# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


class K3CloudLogin:
    """
    模拟K3登录
    """
    def __init__(self, host: str):
        self.host = host
        self.cookies = None
        self.response = None

    def post_json(self, api: str, req: Any):
        '''
        :param api: 请求体API的url
        :param req: 请求体模版
        :return: 返回response返回体
        '''
        url = f"{self.host}{api}"
        response = requests.post(
            url,
            json=req,
            cookies=self.cookies,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="请求失败")
        return response

    def login(self):
        '''
        :return: 回刷更新response和cookies的值
        '''
        # 格式化登录请求参数
        login_req = k3LoginReq
        try:
            login_req = json.loads(login_req)
        except json.JSONDecodeError as e:
            raise HTTPException(status_code=400, detail=f"格式化请求参数失败: {e}")
        response = self.post_json(k3LoginAPI, login_req)
        self.response = response.text
        self.cookies = response.cookies





class K3DataReq:
    """
    K3 数据请求类定义
    """
    def __init__(self, host: str, config: Any, cookies: requests.cookies.RequestsCookieJar):
        self.host = host
        self.config = config
        self.cookies = cookies
        self.response = None

    def post_json(self, api: str, req: Any):
        """
        :param api: 请求体API的url
        :param req: 请求体模版
        :return: 返回response返回体
        """
        url = f"{self.host}{api}"
        response = requests.post(
            url,
            json=req,
            cookies=self.cookies,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="请求失败")
        return response

    def post_response(self,api:str,req:Any):
        """
        :param api: 请求体API的url
        :param req: 请求体
        :return: 回刷response的值
        """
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
                filter_dict_list = org_list,
                field_keys_str = self.config.FieldKeys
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
                field_keys_str = self.config.FieldKeys,
                books_dict_list=book_list,
                year = self.config.F_BHR_Year,
                end_period = self.config.F_BHR_EndPeriod,
                start_period = self.config.F_BHR_Startperiod,
                accounts_dict_list=accounts_list
            ).replace("\'", '\"')
        else:
            print(f"请求体未收录，请再次核验请求体格式")
            self.response = None
            return
        try:
            post_req = json.loads(post_req)
        except json.JSONDecodeError as e:
            raise HTTPException(status_code=400, detail=f"格式化请求参数失败: {e}")
        response = self.post_json(api, post_req)
        self.response = response

class InsertToStarrocks:
    def __init__(self, data: Any):
        self.data = data
        self.db = SessionLocal()
    def revenue_cost_service(self):
        """
        用于将收入成本表的数据写入到数据库中
        :return:回传是否成功写入数据，若未成功则回滚事务并抛出异常
        """
        try:
            objects = [
                RevenueCostK3(f_bill_no = row[0],
                f_sku=row[1],
                f_date=datetime.strptime(row[2], "%Y-%m-%d"),
                f_bill_type = row[3],
                f_period = int(row[4]),
                f_quarter = int(row[5]),
                f_customer_name = row[6],
                f_currency_name = row[7],
                f_sale_org = row[8],
                f_salesperson = row[9],
                f_product_name = row[10],
                f_product_description = row[11],
                f_price_unit = row[12],
                f_price_quantity = int(row[13]),
                f_sku_category = row[14],
                f_plat_order_no = row[15],
                f_book_currency_name = row[16],
                f_ori_tax_revenue = float(row[17]) if row[17]!='' else 0.0,
                f_ori_revenue = float(row[18]) if row[18]!='' else 0.0,
                f_book_revenue = float(row[19]) if row[19]!='' else 0.0,
                f_ori_tax = float(row[20]) if row[20]!='' else 0.0,
                f_to_cny_rate = float(row[21]) if row[21]!='' else 0.0,
                f_cny_revenue = float(row[22]) if row[22]!='' else 0.0,
                f_cny_cost = float(row[23]) if row[23]!='' else 0.0,
                create_time = datetime.now(),
                update_time = datetime.now()
                              ) for row in self.data]
            new_data_obj = []
            for obj in objects:
                existing_obj = self.db.query(RevenueCostK3).filter_by( f_bill_no=obj.f_bill_no,f_sku=obj.f_sku,f_date=obj.f_date).first()
                if existing_obj:
                    existing_obj.f_bill_type = obj.f_bill_type
                    existing_obj.f_period = obj.f_period
                    existing_obj.f_quarter = obj.f_quarter
                    existing_obj.f_customer_name = obj.f_customer_name
                    existing_obj.f_currency_name = obj.f_currency_name
                    existing_obj.f_sale_org = obj.f_sale_org
                    existing_obj.f_salesperson = obj.f_salesperson
                    existing_obj.f_sku = obj.f_sku
                    existing_obj.f_product_name = obj.f_product_name
                    existing_obj.f_product_description = obj.f_product_description
                    existing_obj.f_price_unit = obj.f_price_unit
                    existing_obj.f_price_quantity = obj.f_price_quantity
                    existing_obj.f_sku_category = obj.f_sku_category
                    existing_obj.f_plat_order_no = obj.f_plat_order_no
                    existing_obj.f_book_currency_name = obj.f_book_currency_name
                    existing_obj.f_ori_tax_revenue = obj.f_ori_tax_revenue
                    existing_obj.f_ori_revenue = obj.f_ori_revenue
                    existing_obj.f_book_revenue = obj.f_book_revenue
                    existing_obj.f_ori_tax = obj.f_ori_tax
                    existing_obj.f_to_cny_rate = obj.f_to_cny_rate
                    existing_obj.f_cny_revenue = obj.f_cny_revenue
                    existing_obj.f_cny_cost = obj.f_cny_cost
                    existing_obj.update_time = datetime.now()
                else:
                    # 插入新记录
                    new_data_obj.append(obj)
            self.db.bulk_save_objects(new_data_obj)
            self.db.commit()
            return {
                "message":f"成功写入k3收入成本表{len(new_data_obj)}条数据到数仓中"
            }
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=f"Failed to insert revenue_cost: {str(e)}")
        finally:
            self.db.close()


    def voucher_service(self):
        """
        用于将凭证查询表的数据写入到数据库中
        :return:回传是否成功写入数据，若未成功则回滚事务并抛出异常
        """
        try:
            objects = [VoucherK3(f_date = row.FDate,
                f_voucher_group_no=row.FVOUCHERGROUPNO,
                f_year = row.FYEAR,
                f_period = row.FPERIOD,
                f_explanation = row.FEXPLANATION,
                f_account_id = row.FACCOUNTID,
                f_account_name = row.FACCOUNTID_ffullname,
                f_currency = row.FCURRENCYID_fname,
                f_amount = row.FAMOUNTFOR,
                f_debit = row.FDEBIT,
                f_credit = row.FCREDIT,
                f_account_book = row.FAccountBookID_fname,
                f_bill_source = row.FSystemID_fname,
                f_from_system = row.FSourceBillKey_fname,
                create_time=datetime.now(),
                update_time=datetime.now()
                              ) for row in self.data.data]
            new_data_obj = []
            for obj in objects:
                existing_obj = self.db.query(VoucherK3).filter_by(f_date=obj.f_date, f_voucher_group_no=obj.f_voucher_group_no).first()
                if existing_obj:
                    existing_obj.f_year = obj.f_year
                    existing_obj.f_period = obj.f_period
                    existing_obj.f_explanation = obj.f_explanation
                    existing_obj.f_account_id = obj.f_account_id
                    existing_obj.f_account_name = obj.f_account_name
                    existing_obj.f_currency = obj.f_currency
                    existing_obj.f_amount = obj.f_amount
                    existing_obj.f_debit = obj.f_debit
                    existing_obj.f_credit = obj.f_credit
                    existing_obj.f_account_book = obj.f_account_book
                    existing_obj.f_bill_source = obj.f_bill_source
                    existing_obj.f_from_system = obj.f_from_system
                    existing_obj.update_time = datetime.now()
                else:
                    # 插入新记录
                    new_data_obj.append(obj)
            self.db.bulk_save_objects(new_data_obj)
            self.db.commit()
            return {
                "message": f"成功写入凭证查询表{len(new_data_obj)}条数据到数仓中"
            }
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=f"Failed to insert voucher: {str(e)}")
        finally:
            self.db.close()



# k3_login = K3CloudLogin(host)
# k3_login.login()
# print(k3_login.response)

# 收入成本表测试输入
# json_data = {
#     "FieldKeys": "FBILLNO,FMANUMBER,FDATE,FDJLX,FQJ,FJD,FCUSTNAME,FCURNAME,FSALORGNAME,FXSY,FMANAME,FWLSM,FJJDW,FPRICEQTY,FMALB,FPTDH,FBWBNAME,FJSHJ,FBHSJE,FBHSJEBWB,FSE,FNOWAVGHL,FCNYBHSJE,FJTZCBRMB",
#     "F_BHR_BEGINDATE": "2024-10-10 00:00:00",
#     "F_BHR_ENDDATE": "2024-10-11 00:00:00",
#     "F_BHR_OrgIds": [
#         {
#             "FNumber": "100"
#         },
#         {
#             "FNumber": "200"
#         }
#     ],
#     "F_BHR_KHFZ": "2"
# }
# config = K3RevenueCostConfig.model_validate(json_data)
# K3Revenue = K3DataReq(host,config,k3_login.cookies)
# K3Revenue.post_response(k3RevenueCostBalanceAssetsAPI,k3RevenueCostReportDayReq)
# response_1 = RevenueCostApiResponse(**K3Revenue.response.json())
# print(response_1.Result.Rows)
#
# revenue_cost = InsertToStarrocks(response_1.Result.Rows)
# revenue_cost.revenue_cost_service()


# 凭证查询表测试输入
# json_data ={
#     "FilterString":[{
#             "FieldName": "FAccountBookID.fnumber",
#             "Compare": "=",
#             "Value": "002",
#             "Left": "",
#             "Right": "",
#             "Logic": 0
#         },
#         {
#             "FieldName": "FYEAR",
#             "Compare": "=",
#             "Value": 2024,
#             "Left": "",
#             "Right": "",
#             "Logic": 0
#         },
#         {
#             "FieldName": "FPERIOD",
#             "Compare": "=",
#             "Value": 12,
#             "Left": "",
#             "Right": "",
#             "Logic": 0
#         }
#     ],
#     "FieldKeys": "FDate,FVOUCHERGROUPNO,FYEAR,FPERIOD,FEXPLANATION,FACCOUNTID,FACCOUNTID.ffullname,FCURRENCYID.fname,FAMOUNTFOR,FDEBIT,FCREDIT,FAccountBookID.fname,FSystemID.fname,FSourceBillKey.fname"
# }
#
# config = K3VoucherConfig.model_validate(json_data)
# K3Voucher = K3DataReq(host,config,k3_login.cookies)
# K3Voucher.post_response(k3VoucherSupplierAPI,k3VoucherDayReq)
# response_1 = VoucherResponse(data=K3Voucher.response.json())
# print(response_1)
# voucher = InsertToStarrocks(response_1)
# voucher.voucher_service()