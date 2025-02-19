# 收入成本表请求体
# todo 这里成员变量没用了为什么还要声明?
# todo 成员变量类型呢
class RevenueCostReportDayReq:
    def __init__(self, field_keys_str, start_datetime, end_datetime, org_dict_list, customer_group_code):
        self.field_keys_str = field_keys_str
        self.start_datetime = start_datetime
        self.end_datetime = end_datetime
        self.org_dict_list = org_dict_list
        self.customer_group_code = customer_group_code
        self.req_body = {
            "parameters": ["BHR_RevenueCostReport",
                           {
                               "FieldKeys": f"{self.field_keys_str}",
                               "Limit": 0,
                               "Model": {
                                   "F_BHR_BEGINDATE": f"{self.start_datetime}",
                                   "F_BHR_ENDDATE": f"{self.end_datetime}",
                                   "F_BHR_OrgIds": self.org_dict_list,
                                   "F_BHR_TZQH": "2",
                                   "F_BHR_KHFZ": f"{self.customer_group_code}"
                               }
                           }
                           ]
        }


## 凭证查询请求体
class VoucherReq:
    def __init__(self, field_keys_str, filter_dict_list):
        self.field_keys_str = field_keys_str
        self.filter_dict_list = [i.model_dump() for i in filter_dict_list]
        self.req_body = {
            "data": {
                "FormId": "GL_VOUCHER",
                "FilterString": self.filter_dict_list,
                "FieldKeys": f"{self.field_keys_str}"
            }
        }


## 供应商列表请求体
class SupplierReq:
    def __init__(self, field_keys_str, filter_str):
        self.field_keys_str = field_keys_str
        self.filter_str = filter_str
        self.req_body = {
            "data": {
                "FormId": "BD_Supplier",
                "FieldKeys": f"{self.field_keys_str}",
                "Limit": 0,
                "FilterString": f"{self.filter_str}"
            }
        }


## 多账簿科目余额表(资产负债表)请求体
class BalanceAssetsReq:
    def __init__(self, field_keys_str, books_dict_list, year, end_period, start_period, accounts_dict_list):
        self.field_keys_str = field_keys_str
        self.books_dict_list = books_dict_list
        self.year = year
        self.end_period = end_period
        self.start_period = start_period
        self.accounts_dict_list = accounts_dict_list
        self.req_body = {
            "parameters": ["BHR_gl_rpt_BalanceAssets",
                           {
                               "FieldKeys": f"{self.field_keys_str}",
                               "Model": {
                                   "F_BHR_books": self.books_dict_list,
                                   "F_BHR_Year": self.year,
                                   "F_BHR_EndPeriod": f"{self.end_period}",
                                   "F_BHR_Startperiod": f"{self.start_period}",
                                   "F_BHR_accounts": self.accounts_dict_list
                               }
                           }
                           ]
        }
