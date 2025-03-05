from abc import ABC, abstractmethod
from app.k3.cookie_manager import cookie_manager

import requests


class BaseK3(ABC):
    def __init__(self):
        self.column_separator: str = "|_|"
        self.params: dict = None
        self.start_row: int = 1
        self.limit: int = 10000

    @abstractmethod
    def execute(self):
        pass

    def _k3_request(self, k3_url: str):
        resp = requests.post(k3_url, json=self.params, cookies=cookie_manager.get_cookie())
        fetch_json = resp.json()
        return fetch_json

    @abstractmethod
    def _data_transformer(self, json_data) -> str:
        """
        返回csv格式的字符串数据
        :param json_data:
        :return:
        """
        pass

    @abstractmethod
    def _starrocks_writer(self, csv_format_data: list):
        pass
