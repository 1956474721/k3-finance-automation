from pydantic import BaseModel


class ErrorCode(BaseModel):
    code: int
    message: str


class ErrorCodes:
    # 通用错误
    HTTP_400_BAD_REQUEST = ErrorCode(code=400, message="Bad Request")
    HTTP_404_NOT_FOUND = ErrorCode(code=404, message="Not Found")
    HTTP_500_INTERNAL_ERROR = ErrorCode(code=500, message="Internal Server Error")

    # 业务错误 (10000开头)
    USER_NOT_FOUND = ErrorCode(code=10001, message="用户不存在")
    INVALID_USER_DATA = ErrorCode(code=10002, message="用户数据无效")


ERROR_CODES = ErrorCodes()
