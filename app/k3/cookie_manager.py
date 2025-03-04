import httpx
import asyncio
from typing import Optional
import os
import requests
from app.configs.config import k3_login_api, k3_login_param

SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", 1800))


# todo 需要锁和会话复用以及日志还有其他参数
class CookieManager:
    def __init__(self):
        self.cookie = None

    def login(self):
        resp = requests.post(k3_login_api, k3_login_param)
        self.cookie = resp.cookies

    def get_cookie(self):
        if not self.cookie:
            self.login()
        return self.cookie


class CookieManagerAsync:
    def __init__(self):
        self._cookie: Optional[httpx.Cookies] = None
        self._client: Optional[httpx.AsyncClient] = None
        self._lock = asyncio.Lock()  # 异步锁防止并发重复登录

    async def __aenter__(self):
        self._client = httpx.AsyncClient()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self._client.aclose()

    async def login(self) -> None:
        """异步登录并缓存cookies"""
        async with self._lock:  # 加锁防止并发重复登录
            if self._cookie is None:
                try:
                    response = await self._client.post(
                        k3_login_api,
                        json=k3_login_param,
                        timeout=10.0
                    )
                    response.raise_for_status()
                    self._cookie = response.cookies
                except httpx.HTTPStatusError as e:
                    raise Exception(f"登录失败，状态码：{e.response.status_code}")
                except httpx.RequestError as e:
                    raise Exception(f"网络连接异常：{str(e)}")

    async def get_cookie(self) -> httpx.Cookies:
        """安全获取cookies（自动登录机制）"""
        if not self._cookie:
            await self.login()
        return self._cookie

    async def refresh_login(self) -> None:
        """强制刷新登录凭证"""
        self._cookie = None
        await self.login()


cookie_manager: CookieManager = CookieManager()
