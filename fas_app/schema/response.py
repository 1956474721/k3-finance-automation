from pydantic import BaseModel, Field
from typing import Any, List, Dict


# 收入成本表和多账簿的Response数据结构定义
class RevenueCostResult(BaseModel):
    IsSuccess: bool
    RowCount: int
    Rows: List[List[str]]


# 收入成本表的Response数据结构定义
class RevenueCostApiResponse(BaseModel):
    Result: RevenueCostResult


# 多账簿科目余额表(资产负债)的Response数据结构定义
class BalanceAssetsApiResponse(BaseModel):
    Result: RevenueCostResult


class VoucherItem(BaseModel):
    FVOUCHERID: int
    FEntryID: int = Field(not None, alias="FEntity.FEntryID")
    FDate: str
    FVOUCHERGROUPNO: str
    FYEAR: int
    FPERIOD: int
    FEXPLANATION: str
    FACCOUNTID: str = Field(None, alias="FACCOUNTID.FNumber")
    FACCOUNTID_ffullname: str = Field(None, alias="FACCOUNTID.ffullname")
    FCURRENCYID_fname: str = Field(None, alias="FCURRENCYID.fname")
    FAMOUNTFOR: float
    FDEBIT: float
    FCREDIT: float
    FAccountBookID_fname: str = Field(None, alias="FAccountBookID.fname")
    FSystemID_fname: str = Field(None, alias="FSystemID.fname")
    FSourceBillKey_fname: str = Field(None, alias="FSourceBillKey.fname")


# 凭证查询表的Response数据结构定义
class VoucherResponse(BaseModel):
    data: List[VoucherItem]



# 供应商列表的Response数据结构定义
class SupplierResponse(BaseModel):
    data: list[Dict[str, Any]]

# 成本调整单列表的Response数据结构定义
class AdjustmentResponse(BaseModel):
    data: List[Dict[str, Any]]


class ServiceResponse(BaseModel):
    detail: Dict[str, Any]


# 请求体数据结构定义
class DataRequest(BaseModel):
    data: Dict[str, Any]
