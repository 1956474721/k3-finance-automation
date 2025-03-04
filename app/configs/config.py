import os
import random
from dotenv import load_dotenv

load_dotenv()

# k3域名
k3_host = "https://makeblock.ik3cloud.com"

# 登录接口
k3_login_api = f"{k3_host}/K3cloud/Kingdee.BOS.WebApi.ServicesStub.AuthService.ValidateUser.common.kdsvc"

k3_login_param = {
    "USERNAME": os.getenv("k3_login_USERNAME"),
    "PASSWORD": os.getenv("k3_login_PASSWORD"),
    "acctid": os.getenv("k3_login_acctid"),
    "lcid": int(os.getenv("k3_login_lcid"))
}

sr_hosts = ['120.25.101.1', '120.25.245.197', '120.24.184.92']
sr_fe_http_port = '8040'

starrocks_info = {
    "username": os.getenv("sr_username"),
    "password": os.getenv("sr_password"),
    "db": os.getenv("sr_db_fas")
}


def get_starrocks_url(table_name: str):
    host = random.choice(sr_hosts)
    starrocks_url = f'http://{host}:{sr_fe_http_port}/api/{starrocks_info["db"]}/{table_name}/_stream_load'
    return starrocks_url
