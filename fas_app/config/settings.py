import os

# 数据库url
DATABASES = {
    'starrocks': {
        'url': os.getenv('STARROCKS_URL'),
    },
    'clickhouse': {
        'url': os.getenv('CLICKHOUSE_URL'),
    }
}
# WRITE_TO_DATABASES = os.getenv('WRITE_TO_DATABASES', 'starrocks').split(',')
# K3登录
k3LoginReq = {
    "USERNAME": os.getenv("k3_login_USERNAME"),
    "PASSWORD": os.getenv("k3_login_PASSWORD"),
    "acctid": os.getenv("k3_login_acctid"),
    "lcid": int(os.getenv("k3_login_lcid"))
}

# K3域名
K3HOST = "https://makeblock.ik3cloud.com/"

# 登录接口API
k3LoginAPI = "/K3cloud/Kingdee.BOS.WebApi.ServicesStub.AuthService.ValidateUser.common.kdsvc"

# 收入成本表&多账簿查询API
K3GetSysReportDataAPI = "/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.GetSysReportData.common.kdsvc"

# 凭证查询&供应商列表查询API
k3BillQueryAPI = "/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.BillQuery.common.kdsvc"
