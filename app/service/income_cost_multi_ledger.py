import requests
import random
import time
from typing import List

from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.k3_client.client import BaseK3Api

income_cost_multi_ledger_cols_str: str = "f_bill_no,f_detail_no,f_sku,f_date,f_bill_type,f_period,f_quarter,f_customer_name,f_currency_name,f_sale_org,f_salesperson,f_product_name,f_product_description,f_price_unit,f_price_quantity,f_sku_category,f_plat_order_no,f_book_currency_name,f_ori_tax_revenue,f_ori_revenue,f_book_revenue,f_ori_tax,f_to_cny_rate,f_cny_revenue,f_cny_cost"
k3_data_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.GetSysReportData.common.kdsvc"
table_name = "fin_k3_revenue_cost_report"


class IncomeCostMultiLedger(BaseK3Api):
    """
    收入成本表&多账簿查询
    """

    def __init__(self, begin_date: str, end_date: str):
        super().__init__()
        # 收入成本表&多账簿查询API

        self.params = {
            "parameters": [
                "BHR_RevenueCostReport",
                {
                    "FieldKeys": "FBILLNO,MXFSEQ,FMANUMBER,FDATE,FDJLX,FQJ,FJD,FCUSTNAME,FCURNAME,FSALORGNAME,FXSY,FMANAME,FWLSM,FJJDW,FPRICEQTY,FMALB,FPTDH,FBWBNAME,FJSHJ,FBHSJE,FBHSJEBWB,FSE,FNOWAVGHL,FCNYBHSJE,FJTZCBRMB",
                    "Model": {
                        "F_BHR_BEGINDATE": begin_date,  # "2025-01-05 00:00:00"
                        "F_BHR_ENDDATE": end_date,  # "2025-01-05 00:00:00"
                        "F_BHR_OrgIds": [
                            {"FNumber": "100"},
                            {"FNumber": "200"},
                            {"FNumber": "300"},
                            {"FNumber": "400"},
                            {"FNumber": "500"},
                            {"FNumber": "600"},
                            {"FNumber": "700"},
                            {"FNumber": "800"},
                            {"FNumber": "901"},
                            {"FNumber": "903"},
                            {"FNumber": "904"},
                            {"FNumber": "905"},
                            {"FNumber": "906"},
                            {"FNumber": "907"},
                            {"FNumber": "908"},
                            {"FNumber": "909"},
                            {"FNumber": "910"},
                            {"FNumber": "911"},
                            {"FNumber": "912"},
                            {"FNumber": "913"},
                            {"FNumber": "914"},
                            {"FNumber": "915"},
                            {"FNumber": "916"},
                            {"FNumber": "917"},
                            {"FNumber": "918"},
                            {"FNumber": "919"}
                        ],
                        "F_BHR_TZQH": "2",
                        "F_BHR_KHFZ": "2"
                    }
                }
            ]
        }

    def fetch_and_save(self):
        resp = requests.post(k3_data_url, json=self.params, cookies=self.cookie_mgr.get_cookie())

        fetch_json = resp.json()
        result: dict = fetch_json["Result"]
        # is_success: bool = result["IsSuccess"]
        # row_count: int = result["RowCount"]
        rows: List[List] = result["Rows"]

        csv_format_data = "\n".join([",".join(map(str, row)) for row in rows])

        headers = {
            'label': f"{random.randint(1, 999)}_{int(time.time())}",
            'Expect': '100-continue',
            'column_separator': ',',
            'columns': income_cost_multi_ledger_cols_str
        }

        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)


if __name__ == '__main__':
    client = IncomeCostMultiLedger("2025-01-05 00:00:00", "2025-01-05 00:00:00")
