import random
import time

from datetime import datetime

from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.service.base_k3 import BaseK3
from app.utils.date_utils import DateUtil

k3_bill_query_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.BillQuery.common.kdsvc"


class Voucher(BaseK3):
    """
    凭证查询
    """

    def __init__(self, period: int = 1, year: int = datetime.now().year):
        super().__init__()
        self.period: int = period
        self.year = year

    def get_params(self) -> str:
        return {
            "data": {
                "FormId": "GL_VOUCHER",
                "FilterString": [
                    {
                        "FieldName": "FPERIOD",
                        "Compare": "=",
                        "Value": self.period,
                        "Left": "",
                        "Right": "",
                        "Logic": 0
                    },
                    {
                        "FieldName": "FYEAR",
                        "Compare": "=",
                        "Value": self.year,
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
        json_data = self._k3_request(k3_bill_query_url)
        csv_format_data = self._data_transformer(json_data)
        self._starrocks_writer(csv_format_data)

    def _data_transformer(self, json_data):
        sep: str = self.column_separator
        time_suffix = f"{sep}{DateUtil.get_now_datetime()}"

        csv_generator = (
            sep.join(str(v) for v in item.values()) + time_suffix
            for item in json_data
        )

        csv_format_data = "\n".join(csv_generator)
        return csv_format_data

    def _starrocks_writer(self, csv_format_data: list):
        voucher_col_str = "f_id,f_entry_id,f_date,f_voucher_group_no,f_account_id,f_year,f_period,f_explanation,f_account_name,f_currency,f_amount,f_debit,f_credit,f_account_book,f_bill_source,f_from_system,insert_datetime"
        headers = {
            'label': f"{random.randint(1, 999)}_{int(time.time())}",
            'Expect': '100-continue',
            'column_separator': self.column_separator,
            'columns': voucher_col_str
        }
        table_name: str = "fin_k3_voucher"
        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)
