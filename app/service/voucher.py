import requests
import random
import time

from datetime import datetime

from app.k3.cookie_manager import cookie_manager
from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.service.base_k3 import BaseK3

k3_bill_query_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.BillQuery.common.kdsvc"
voucher_col_str = "f_id,f_entry_id,f_date,f_voucher_group_no,f_account_id,f_year,f_period,f_explanation,f_account_name,f_currency,f_amount,f_debit,f_credit,f_account_book,f_bill_source,f_from_system,insert_datetime"
table_name: str = "fin_k3_voucher"


class Voucher(BaseK3):
    """
    凭证查询
    """

    def __init__(self, period: int = 1, year: int = datetime.now().year):
        self.column_separator = ","
        self.params = {
            "data": {
                "FormId": "GL_VOUCHER",
                "FilterString": [
                    {
                        "FieldName": "FPERIOD",
                        "Compare": "=",
                        "Value": period,
                        "Left": "",
                        "Right": "",
                        "Logic": 0
                    },
                    {
                        "FieldName": "FYEAR",
                        "Compare": "=",
                        "Value": year,
                        "Left": "",
                        "Right": "",
                        "Logic": 0
                    },
                    {
                        "FieldName": "FSystemID.fname",
                        "Compare": "=",
                        "Value": "总账",
                        "Left": "",
                        "Right": "",
                        "Logic": 0
                    },
                    {
                        "FieldName": "FACCOUNTID.FNumber",
                        "Compare": "=",
                        "Value": "6403",
                        "Left": "",
                        "Right": "",
                        "Logic": 0
                    }
                ],
                "limit": 0,
                "FieldKeys": "FVOUCHERID,FEntity_FEntryID,FDate,FVOUCHERGROUPNO,FACCOUNTID.FNumber,FYEAR,FPERIOD,FEXPLANATION,FACCOUNTID.ffullname,FCURRENCYID.fname,FAMOUNTFOR,FDEBIT,FCREDIT,FAccountBookID.fname,FSystemID.fname,FSourceBillKey.fname"
            }
        }

    def execute(self):
        json_data = self._k3_request()
        csv_format_data = self._data_transformer(json_data)
        self._starrocks_writer(csv_format_data)

    def _k3_request(self):
        resp = requests.post(k3_bill_query_url, json=self.params, cookies=cookie_manager.get_cookie())
        fetch_json = resp.json()
        return fetch_json

    def _data_transformer(self, json_data):
        time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        csv_generator = (
            self.column_separator.join(str(v) for v in item.values()) + f"{self.column_separator}{time_str}"
            for item in json_data
        )

        csv_format_data = "\n".join(csv_generator)
        return csv_format_data

    def _starrocks_writer(self, csv_format_data: list):
        headers = {
            'label': f"{random.randint(1, 999)}_{int(time.time())}",
            'Expect': '100-continue',
            'column_separator': self.column_separator,
            'columns': voucher_col_str
        }

        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)
