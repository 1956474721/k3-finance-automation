from typing import Generic, TypeVar, List
from pydantic import Field
from pydantic.generics import GenericModel

T = TypeVar('T')


class ResponseModel(GenericModel, Generic[T]):
    code: int = Field(200, description="状态码")
    message: str = Field("ok", description="提示信息")
    data: List = Field([], description="响应数据")

    class Config:
        schema_extra = {
            "example": {
                "code": 200,
                "message": "ok",
                "data": {}
            }
        }
