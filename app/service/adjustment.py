import requests
import random
import time
from datetime import datetime
from typing import List

from app.k3.cookie_manager import cookie_manager
from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.service.BaseCls import BaseK3

adjustment_cols_str: str = "f_id,f_entry_id,f_bill_no,f_bill_type_id,f_date,f_business_type,f_org_id,f_org_name,f_sku,f_product_name,f_product_model,f_material_type,f_currency_name,f_adjustment_amount,f_adjustment_reason,f_stock_name,f_lot_number,create_time,update_time"
k3_bill_query_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.BillQuery.common.kdsvc"
table_name = "fin_k3_adjustment"

class Adjustment(BaseK3):
    """
    成本调整单
    """
    def __init__(self, compare:str = "92", value:str = ""):
        self.params = {
            "data":{
                "FormId": "HS_AdjustmentBill",
                "FieldKeys": "FID,FEntity_FEntryID,FBillNo,FBILLTYPEID.fname,FDATE,FBUSINESSTYPE.FCaption,FACCTORGID.FNUMBER,FACCTORGNAME,FMATERIALID.FNUMBER,FMATERIALNAME,FMATERIALMODEL,FMATERIALTYPE,FCURRENCYID.FNAME,FADJUSTMENTAMOUNT,FADJUSTMENTREASON,FSTOCKID.FNAME,FLOT.FNUMBER",
                "limit":0,
                "FilterString":[{"FieldName":"FDate","Compare":compare,"Value":value,"Left":"","Right":"","Logic":0}]
            }
        }
        self._main()

    def _main(self):
        json_data = self._k3_request()
        csv_format_data = self._data_transformer(json_data)
        self._starrocks_writer(csv_format_data)

    def _k3_request(self):
        resp = requests.post(k3_bill_query_url, json=self.params, cookies=cookie_manager.get_cookie())
        fetch_json = resp.json()
        return fetch_json

    def _data_transformer(self, json_data):
        create_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        insert_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        csv_generator = (
            ",".join(str(v) for v in item.values()) + f",{create_datetime},{insert_datetime}"
            for item in json_data
        )

        csv_format_data = "\n".join(csv_generator)
        return csv_format_data

    def _starrocks_writer(self, csv_format_data: list):
        headers = {
            'label': f"{random.randint(1, 999)}_{int(time.time())}",
            'Expect': '100-continue',
            'column_separator': ',',
            'columns': adjustment_cols_str
        }

        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)