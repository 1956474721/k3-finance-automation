import requests
from requests.auth import HTTPBasicAuth

from app.configs.config import get_starrocks_url, starrocks_info
from app.exception.exceptions import StarrocksException


class StreamLoader:

    @staticmethod
    def save_2_starrocks(table_name: str, header: dict, data: list):
        username = starrocks_info["username"]
        pwd = starrocks_info["password"]
        url = get_starrocks_url(table_name)

        response = requests.put(url, headers=header, auth=HTTPBasicAuth(username, pwd), data=data)

        print(response.status_code)
        print(response.json())
        print(response.reason)
        if response.status_code != 200 or response.json()["Status"] != "Success":
            raise StarrocksException(
                message=f"status_code: {response.status_code}\ntext: {response.json()}\nreason: {response.reason}")
