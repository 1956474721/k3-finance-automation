import math
import random
import time

from typing import List, Union, Dict

from app.configs.config import k3_host
from app.db.startrocks_stream_load import StreamLoader
from app.service.base_k3 import BaseK3
from app.utils.date_utils import DateUtil

k3_data_url = f"{k3_host}/k3cloud/Kingdee.BOS.WebApi.ServicesStub.DynamicFormService.GetSysReportData.common.kdsvc"


class IncomeCostMultiLedger(BaseK3):
    """
    收入成本表&多账簿查询
    """

    def __init__(self, begin_date: str, end_date: str, start_index: int = 1, limit: int = 10000):
        """
        收入成本表&多账簿查询API
        :param begin_date:
        :param end_date:
        """
        super().__init__()
        self.start_index = start_index
        self.limit: int = limit
        self.begin_date: str = begin_date
        self.end_date: str = end_date

    def get_params(self):
        return {
            "parameters": [
                "BHR_RevenueCostReport",
                {
                    "FieldKeys": "FBILLNO,MXFSEQ,FMANUMBER,FDATE,FDJLX,FQJ,FJD,FCUSTNAME,FCURNAME,FSALORGNAME,FXSY,FMANAME,FWLSM,FJJDW,FPRICEQTY,FMALB,FPTDH,FBWBNAME,FJSHJ,FBHSJE,FBHSJEBWB,FSE,FNOWAVGHL,FCNYBHSJE,FJTZCBRMB",
                    "StartRow": self.start_index,
                    "Limit": self.limit,
                    "Model": {
                        "F_BHR_BEGINDATE": self.begin_date,  # "2025-01-05 00:00:00"
                        "F_BHR_ENDDATE": self.end_date,  # "2025-01-05 00:00:00"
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

    def execute(self):
        def __execute() -> (int, int):
            json_data = self._k3_request(k3_data_url)
            result: dict = json_data["Result"]
            row_count = result["RowCount"]
            rows: List[List] = result["Rows"]

            csv_format_data = self._data_transformer(rows)
            self._starrocks_writer(csv_format_data)

            data_len = len(rows)
            return data_len, row_count

        total_processed = 0
        while True:
            try:
                # 动态获取参数并请求
                write_count, total_count = __execute()

                # 无数据时退出
                if write_count == 0 or write_count == total_count:
                    break

                # 更新状态
                total_processed += write_count
                self.start_index += write_count

                # 动态终止条件
                if total_processed >= total_count:
                    break

            except Exception as e:
                break

    def _data_transformer(self, list_data: Union[List[List] | List[Dict]]):
        sep: str = self.column_separator
        time_suffix = f"{sep}{DateUtil.get_now_datetime()}"

        csv_format_data = "\n".join(
            f"{sep.join(str(x) for x in row)}{time_suffix}"
            for row in list_data
        )

        return csv_format_data

    def _starrocks_writer(self, csv_format_data: list):
        headers = {
            'label': f"{random.randint(1, 999)}_{int(time.time())}",
            'Expect': '100-continue',
            'column_separator': self.column_separator,
            'columns': "f_bill_no,f_detail_no,f_sku,f_date,f_bill_type,f_period,f_quarter,f_customer_name,f_currency_name,f_sale_org,f_salesperson,f_product_name,f_product_description,f_price_unit,f_price_quantity,f_sku_category,f_plat_order_no,f_book_currency_name,f_ori_tax_revenue,f_ori_revenue,f_book_revenue,f_ori_tax,f_to_cny_rate,f_cny_revenue,f_cny_cost,insert_datetime"
        }
        table_name: str = "fin_k3_revenue_cost_report"
        StreamLoader.save_2_starrocks(table_name, headers, csv_format_data)
