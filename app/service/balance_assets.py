import requests
import random
import time
from datetime import datetime
from typing import List

from app.k3.cookie_manager import cookie_manager
from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.service.base_k3 import BaseK3

balance_assets_cols_str: str = "f_account_book,f_org,f_period,f_entry_id,f_account_currency,f_account_name,f_account_fullname,f_flex_no,f_flex_name,f_currency,f_end_balance_rmb,f_end_balance_rmb1,f_end_balance_usd,f_end_balance_usd1,insert_datetime"
k3_data_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.GetSysReportData.common.kdsvc"
table_name = "fin_k3_balance_assets"


class BalanceAssets(BaseK3):
    """
    多账簿
    """

    def __init__(self, start_period: str = "1", end_period: str = "1", year: int = datetime.now().year):
        self.column_separator: str = "_="
        self.params = {
            "parameters": [
                "BHR_gl_rpt_BalanceAssets",
                {
                    "FieldKeys": "F_BHR_ACCOUNTBOOK,F_BHR_ORG,F_BHR_PERIOD,FIDENTITYID,F_BHR_ACCOUNTCURRENCY,F_BHR_AccountName,F_BHR_FULLNAME,F_BHR_FLEXNO,F_BHR_flexname,F_BHR_currency,F_BHR_FENDBALANCERMB,F_BHR_FENDBALANCERMB1,F_BHR_FENDBALANCEUSD,F_BHR_FENDBALANCEUSD1",
                    "Model": {
                        "F_BHR_books": [
                            {"FNumber": "002"},
                            {"FNumber": "003"},
                            {"FNumber": "004"},
                            {"FNumber": "005"},
                            {"FNumber": "006"},
                            {"FNumber": "007"},
                            {"FNumber": "008"},
                            {"FNumber": "009"},
                            {"FNumber": "010"},
                            {"FNumber": "011"},
                            {"FNumber": "012"},
                            {"FNumber": "013"},
                            {"FNumber": "014"},
                            {"FNumber": "015"},
                            {"FNumber": "016"},
                            {"FNumber": "017"},
                            {"FNumber": "018"},
                            {"FNumber": "019"},
                            {"FNumber": "020"},
                            {"FNumber": "021"},
                            {"FNumber": "022"},
                            {"FNumber": "023"},
                            {"FNumber": "024"},
                            {"FNumber": "025"},
                            {"FNumber": "026"},
                            {"FNumber": "027"},
                            {"FNumber": "028"},
                            {"FNumber": "029"},
                            {"FNumber": "030"},
                            {"FNumber": "031"},
                            {"FNumber": "032"},
                            {"FNumber": "033"},
                            {"FNumber": "034"},
                            {"FNumber": "035"},
                            {"FNumber": "036"},
                            {"FNumber": "920"},
                            {"FNumber": "921"},
                            {"FNumber": "922"}
                        ],
                        "F_BHR_Year": year,
                        "F_BHR_EndPeriod": start_period,
                        "F_BHR_Startperiod": end_period,
                        "F_BHR_accounts": [
                            {
                                "FNumber": "1123"
                            }
                        ]
                    }
                }
            ]
        }

    def execute(self):
        json_data = self._k3_request()
        csv_format_data = self._data_transformer(json_data)
        self._starrocks_writer(csv_format_data)

    def _k3_request(self):
        resp = requests.post(k3_data_url, json=self.params, cookies=cookie_manager.get_cookie())
        fetch_json = resp.json()
        return fetch_json

    def _data_transformer(self, json_data):
        result: dict = json_data["Result"]
        rows: List[List] = result["Rows"]

        insert_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 最后三个字段在数据库是float类型,但是请求的k3数据有空字符串,因此要额外处理
        # 这里不能用逗号分割,因为文本里面本身会存在逗号
        data = []
        for row in rows:
            length = len(row) - 3
            for i in range(3):
                index = length + i
                item = row[index]
                row[index] = str(0 if item == "" else float(item))
            data.append(self.column_separator.join(row) + f"{self.column_separator}{insert_datetime}")

        csv_format_data = "\n".join(data)
        return csv_format_data

    def _starrocks_writer(self, csv_format_data: list):
        headers = {
            'label': f"{random.randint(1, 999)}_{int(time.time())}",
            'Expect': '100-continue',
            'column_separator': self.column_separator,
            'columns': balance_assets_cols_str
        }

        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)
