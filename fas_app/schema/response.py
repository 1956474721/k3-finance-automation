from pydantic import BaseModel, Field
from typing import Any, List, Dict, Optional
from decimal import Decimal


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
    FACCOUNTID: int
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


# class SupplierItem(BaseModel):
#     FSUPPLIERID: int
#     FNumber: str
#     FUSEORGID: int
#     FUseOrgIdName: str = Field(None, alias="FUseOrgId.fname")
#     FName: str
#     FShortName: str
#     FGroupName: str = Field(None, alias="FGroup.fname")
#     FCKFGroupName: Optional[str] = None
#     FAuditDate: str
#     FDocumentStatus: str

# 供应商列表的Response数据结构定义
class SupplierResponse(BaseModel):
    data: list[Dict[str, Any]]


class ResponseMessage(BaseModel):
    message: str


# 请求体数据结构定义
class DataRequest(BaseModel):
    data: Dict[str, Any]
