from pydantic import BaseModel, Field


class RevenueRequest(BaseModel):
    begin_date: str = Field(..., max_length=19, example="2025-01-05 00:00:00")
    end_date: str = Field(..., max_length=19, example="2025-01-05 00:00:00")


class VoucherRequest(BaseModel):
    year: int = Field(..., ge=0, example=2024)
    period: int = Field(..., ge=0, example=1)


class BalanceAssetsRequest(BaseModel):
    start_period: str = Field(..., max_length=2, example="1")
    end_period: str = Field(..., max_length=2, example="1")
    year: int = Field(..., ge=0, example=2024)


class SupplierRequest(BaseModel):
    filter_str: str = Field(..., example="")


class AdjustmentRequest(BaseModel):
    compare: str = Field(..., example="92")
    value: str = Field(..., example="")
