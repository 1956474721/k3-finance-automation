import requests
import random
import time
from datetime import datetime
from typing import List

from app.k3.cookie_manager import cookie_manager
from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.service.BaseCls import BaseK3

supplier_cols_str: str = "f_id,f_entry_id,f_number,f_used_org_id,f_used_org_name,f_name,f_short_name,f_first_group,f_second_group,f_audit_date,f_document_status,create_time,update_time"
k3_bill_query_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.BillQuery.common.kdsvc"
table_name = "fin_k3_supplier"

class Supplier(BaseK3):
    """
    供应商列表
    """
    def __init__(self, filter_str:str = ""):
        self.params = {
            "data": {
                "FormId": "BD_SUPPLIER",
                "FieldKeys": "FSUPPLIERID,FBaseInfo_FEntryId,FNumber,FUseOrgId,FUseOrgId.fname,FName,FShortName,FGroup.fname,F_CK_FGroup.fname,FAuditDate,FDocumentStatus",
                "FilterString": filter_str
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
            'columns': supplier_cols_str
        }

        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)