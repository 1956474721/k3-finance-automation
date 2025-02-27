# 收入成本表请求体
class RevenueCostReportDayReq:
    def __init__(self, field_keys_str:str, start_datetime:str, end_datetime:str, org_dict_list:list, customer_group_code:str):
        self.req_body = {
            "parameters": ["BHR_RevenueCostReport",
                           {
                               "FieldKeys": f"{field_keys_str}",
                               "Model": {
                                   "Limit": 0,
                                   "F_BHR_BEGINDATE": f"{start_datetime}",
                                   "F_BHR_ENDDATE": f"{end_datetime}",
                                   "F_BHR_OrgIds": org_dict_list,
                                   "F_BHR_TZQH": "2",
                                   "F_BHR_KHFZ": f"{customer_group_code}"
                               }
                           }
                           ]
        }


## 凭证查询请求体
class VoucherReq:
    def __init__(self, field_keys_str:str , filter_dict_list:list):
        self.filter_dict_list = [i.model_dump() for i in filter_dict_list]
        self.req_body = {
            "data": {
                "FormId": "GL_VOUCHER",
                "FilterString": self.filter_dict_list,
                "limit":0,
                "FieldKeys": f"{field_keys_str}"
            }
        }


## 供应商列表请求体
class SupplierReq:
    def __init__(self, field_keys_str:str, filter_str:str):
        self.req_body = {
            "data": {
                "FormId": "BD_Supplier",
                "FieldKeys": f"{field_keys_str}",
                "Limit": 0,
                "FilterString": f"{filter_str}"
            }
        }


## 多账簿科目余额表(资产负债表)请求体
class BalanceAssetsReq:
    def __init__(self, field_keys_str:str, books_dict_list:list, year:int, end_period:str, start_period:str, accounts_dict_list:list):
        self.req_body = {
            "parameters": ["BHR_gl_rpt_BalanceAssets",
                           {
                               "FieldKeys": f"{field_keys_str}",
                               "Model": {
                                   "F_BHR_books": books_dict_list,
                                   "F_BHR_Year": year,
                                   "F_BHR_EndPeriod": f"{end_period}",
                                   "F_BHR_Startperiod": f"{start_period}",
                                   "F_BHR_accounts": accounts_dict_list
                               }
                           }
                           ]
        }

## 成本调整单列表请求体
class AdjustmentReq:
    def __init__(self, field_keys_str:str, adjustment_dict_list:list):
        self.filter_dict_list = [i.model_dump() for i in adjustment_dict_list]
        self.req_body = {
            "data": {
                "FormId": "HS_AdjustmentBill",
                "FieldKeys": f"{field_keys_str}",
                "Limit": 0,
                "FilterString": self.filter_dict_list
            }
        }