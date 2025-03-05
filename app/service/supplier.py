import requests
import random
import time
from datetime import datetime

from app.k3.cookie_manager import cookie_manager
from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.service.base_k3 import BaseK3

supplier_cols_str: str = "f_id,f_entry_id,f_number,f_used_org_id,f_used_org_name,f_name,f_short_name,f_first_group,f_second_group,f_audit_date,f_document_status,insert_datetime"
k3_bill_query_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.BillQuery.common.kdsvc"
table_name = "fin_k3_supplier"


class Supplier(BaseK3):
    """
    供应商列表
    """

    def __init__(self, filter_str: str = ""):
        self.column_separator = "|"
        self.params = {
            "data": {
                "FormId": "BD_SUPPLIER",
                "FieldKeys": "FSUPPLIERID,FBaseInfo_FEntryId,FNumber,FUseOrgId,FUseOrgId.fname,FName,FShortName,FGroup.fname,F_CK_FGroup.fname,FAuditDate,FDocumentStatus",
                "FilterString": filter_str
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
        insert_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for i in json_data:
            audit_date = i["FAuditDate"]

            dt = "1900-01-01 00:00:00"
            if audit_date is not None and audit_date != "":
                datetime_part = audit_date.split(".")[0]
                dt = datetime_part.replace("T", " ")

            i["FAuditDate"] = dt

            group_name = i["F.CK.FGroup.fname"]
            i["F.CK.FGroup.fname"] = "" if group_name is None else group_name

            i["FShortName"] = i["FShortName"].strip()

        csv_format_data = "\n".join(
            [
                self.column_separator.join([str(i) for i in row.values()]) + f"{self.column_separator}{insert_datetime}"
                for row in json_data
            ]
        )
        return csv_format_data

    def _starrocks_writer(self, csv_format_data: list):
        headers = {
            'label': f"{random.randint(1, 999)}_{int(time.time())}",
            'Expect': '100-continue',
            'column_separator': self.column_separator,
            'columns': supplier_cols_str
        }

        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)
