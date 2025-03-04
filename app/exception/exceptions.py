from fastapi import HTTPException, Request, FastAPI
from fastapi.responses import JSONResponse
from app.const.error_codes import ERROR_CODES, ErrorCode


class BusinessException(HTTPException):
    def __init__(self, error_code: ErrorCode, status_code: int = 400):
        super().__init__(status_code=status_code, detail=error_code.dict())


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.detail.get("code") or exc.status_code,
                "message": exc.detail.get("message") or exc.detail,
                "data": []
            }
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "code": ERROR_CODES.HTTP_500_INTERNAL_ERROR.code,
                "message": ERROR_CODES.HTTP_500_INTERNAL_ERROR.message,
                "data": []
            }
        )


class StarrocksException(Exception):
    """数据库操作基类异常"""

    def __init__(self, code: str = 500, message: str = "sr write error", ):
        self.code: int = code
        self.message: str = message
