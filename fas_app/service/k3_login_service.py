import threading

import requests
from fastapi import HTTPException

from fas_app.config.settings import K3HOST, k3LoginAPI, k3LoginReq


class K3CloudService:
    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        pass

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance.host = K3HOST
                cls._instance.cookies = None
                cls._instance.login()
        return cls._instance

    def login(self):
        response = requests.post(
            f"{self.host}{k3LoginAPI}",
            json=k3LoginReq
        )
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="登录失败")
        self.cookies = response.cookies