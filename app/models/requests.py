from pydantic import BaseModel, Field


class RevenueRequest(BaseModel):
    begin_date: str = Field(..., max_length=19, example="2025-01-05 00:00:00")
    end_date: str = Field(..., max_length=19, example="2025-01-05 00:00:00")
