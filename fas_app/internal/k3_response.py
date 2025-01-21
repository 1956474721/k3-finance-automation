from pydantic import BaseModel,Field
from typing import List,Dict, Optional
from decimal import Decimal

# 收入成本表的Response数据结构定义
class RevenueCostResult(BaseModel):
    IsSuccess: bool
    RowCount: int
    Rows: List[List[str]]

class RevenueCostApiResponse(BaseModel):
    Result: RevenueCostResult

# 凭证查询表的Response数据结构定义
class VoucherItem(BaseModel):
    FDate: str
    FVOUCHERGROUPNO: str
    FYEAR: int
    FPERIOD: int
    FEXPLANATION: str
    FACCOUNTID: int
    FACCOUNTID_ffullname: str = Field(None, alias="FACCOUNTID.ffullname")
    FCURRENCYID_fname: str = Field(None, alias="FCURRENCYID.fname")
    FAMOUNTFOR: float
    FDEBIT: float
    FCREDIT: float
    FAccountBookID_fname: str = Field(None, alias="FAccountBookID.fname")
    FSystemID_fname: str = Field(None, alias="FSystemID.fname")
    FSourceBillKey_fname: str = Field(None, alias="FSourceBillKey.fname")

class VoucherResponse(BaseModel):
    data: List[VoucherItem]
# 供应商列表的Response数据结构定义

# 多账簿表的Response数据结构定义
