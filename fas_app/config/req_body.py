## 收入成本表请求体
k3RevenueCostReportDayReq = '''
{{
  "parameters": ["BHR_RevenueCostReport",
  {{
    "FieldKeys": "{field_keys_str}",
    "Limit": 0,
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
        "Limit":0,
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