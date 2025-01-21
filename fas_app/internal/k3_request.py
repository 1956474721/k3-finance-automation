"""
请求体预定义
请求体数据结构预定义
"""

from pydantic import BaseModel
from typing import Any, List, Dict, Union

## k3登录接口请求体
k3LoginReq = '''
{
    "USERNAME": "积加",
    "PASSWORD": "mk123456!",
    "acctid": "20161117205807",
    "lcid": 2052
}
'''
## 收入成本表请求体
k3RevenueCostReportDayReq = '''
{{
  "parameters": ["BHR_RevenueCostReport",
  {{
    "FieldKeys": "{field_keys_str}",
    "Model": {{
        "F_BHR_BEGINDATE": "{start_datetime}",
        "F_BHR_ENDDATE": "{end_datetime}",
        "F_BHR_OrgIds": {org_dict_list},
        "F_BHR_TZQH": "2",
        "F_BHR_KHFZ": "{customer_group_code}"
        }}
  }} 
  ]
}}
'''
## 凭证查询请求体
k3VoucherDayReq = '''
{{
    "data": {{
        "FormId": "GL_VOUCHER",
        "FilterString":{filter_dict_list},
        "FieldKeys": "{field_keys_str}"
    }}
}}
'''
## 供应商列表请求体
k3SupplierDayReq = '''
{{
    "data":{{
        "FormId": "BD_Supplier",
        "FieldKeys": "{field_keys_str}",
        "FilterString": "{filter_str}"
    }}
}}
'''
## 多账簿科目余额表(资产负债表)请求体
k3BalanceAssetsDayReq = '''
{{
  "parameters": ["BHR_gl_rpt_BalanceAssets",
  {{
    "FieldKeys": "{field_keys_str}",
    "Model": {{
        "F_BHR_books": {books_dict_list},
        "F_BHR_Year": {year},
        "F_BHR_EndPeriod": "{end_period}",
        "F_BHR_Startperiod": "{start_period}",
        "F_BHR_accounts": {accounts_dict_list}
        }}
    }} 
  ]
}}
'''

class K3RevenueCostConfig(BaseModel):
    FieldKeys: str
    F_BHR_BEGINDATE: str
    F_BHR_ENDDATE: str
    F_BHR_OrgIds:List[Dict[str, str]]
    F_BHR_KHFZ:str

class FilterCondition(BaseModel):
    FieldName: str
    Compare: str
    Value: Union[str, int]
    # value: str|int
    Left: str
    Right: str
    Logic: int

class K3VoucherConfig(BaseModel):
    FilterString : List[FilterCondition]
    FieldKeys : str

class K3SupplierConfig(BaseModel):
    FilterString: str
    FieldKeys: str

class K3BalanceAssetsConfig(BaseModel):
    FieldKeys: str
    F_BHR_books: List[Dict[str, str]]
    F_BHR_Year: int
    F_BHR_EndPeriod: str
    F_BHR_Startperiod: str
    F_BHR_accounts: List[Dict[str, str]]