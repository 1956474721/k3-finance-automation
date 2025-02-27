from pydantic import BaseModel
from typing import List, Dict, Union

# 收入成本表请求体数据结构定义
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

# 凭证查询请求体数据结构定义
class K3VoucherConfig(BaseModel):
    FilterString : List[FilterCondition]
    FieldKeys : str

# 供应商列表
class K3SupplierConfig(BaseModel):
    FilterString: str
    FieldKeys: str

# 多账簿科目余额表（资产负债类）
class K3BalanceAssetsConfig(BaseModel):
    FieldKeys: str
    F_BHR_books: List[Dict[str, str]]
    F_BHR_Year: int
    F_BHR_EndPeriod: str
    F_BHR_Startperiod: str
    F_BHR_accounts: List[Dict[str, str]]

# 成本调整单
class K3AdjustmentConfig(BaseModel):
    FilterString: List[FilterCondition]
    FieldKeys: str