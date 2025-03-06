import random
import time
from datetime import datetime

from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.service.base_k3 import BaseK3
from app.utils.date_utils import DateUtil

k3_bill_query_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.BillQuery.common.kdsvc"


class Adjustment(BaseK3):
    """
    成本调整单
    """

    def __init__(self, compare: str = "92", value: str = ""):
        super().__init__()
        self.compare: str = compare
        self.value: str = value

    def get_params(self) -> str:
        return {
            "data": {
                "FormId": "HS_AdjustmentBill",
                "FieldKeys": "FID,FEntity_FEntryID,FBillNo,FBILLTYPEID.fname,FDATE,FBUSINESSTYPE.FCaption,FACCTORGID.FNUMBER,FACCTORGNAME,FMATERIALID.FNUMBER,FMATERIALNAME,FMATERIALMODEL,FMATERIALTYPE,FCURRENCYID.FNAME,FADJUSTMENTAMOUNT,FADJUSTMENTREASON,FSTOCKID.FNAME,FLOT.FNUMBER",
                "limit": 0,
                "FilterString": [
                    {
                        "FieldName": "FDate", "Compare": self.compare, "Value": self.value, "Left": "", "Right": "",
                        "Logic": 0
                    }
                ]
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
        adjustment_cols_str: str = "f_id,f_entry_id,f_bill_no,f_bill_type_id,f_date,f_business_type,f_org_id,f_org_name,f_sku,f_product_name,f_product_model,f_material_type,f_currency_name,f_adjustment_amount,f_adjustment_reason,f_stock_name,f_lot_number,insert_datetime"
        headers = {
            'label': f"{random.randint(1, 999)}_{int(time.time())}",
            'Expect': '100-continue',
            'column_separator': self.column_separator,
            'columns': adjustment_cols_str
        }
        table_name = "fin_k3_adjustment"
        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)
