from typing import Any

import requests
from fastapi import HTTPException

from fas_app.config.req_body import RevenueCostReportDayReq, VoucherReq, SupplierReq, BalanceAssetsReq, AdjustmentReq
from fas_app.config.settings import K3HOST
from fas_app.service.k3_login_service import K3CloudService


class K3PostService:
    def __init__(self, config: Any, cloud_service: K3CloudService):
        self.config = config
        self.cloud_service = cloud_service
        self.response = None

    def post_response(self, api: str, req_type: str):
        """

        :param api:
        :param req_type:
        :return:
        """
        post_req = None

        if req_type == 'RevenueCostReport':
            post_req = RevenueCostReportDayReq(
                self.config.FieldKeys,
                self.config.F_BHR_BEGINDATE,
                self.config.F_BHR_ENDDATE,
                self.config.F_BHR_OrgIds,
                self.config.F_BHR_KHFZ
            ).req_body
        elif req_type == 'Voucher':
            post_req = VoucherReq(
                self.config.FieldKeys,
                self.config.FilterString
            ).req_body
        elif req_type == 'Supplier':
            post_req = SupplierReq(
                self.config.FieldKeys,
                self.config.FilterString
            ).req_body
        elif req_type == 'Adjustment':
            post_req = AdjustmentReq(
                self.config.FieldKeys,
                self.config.FilterString
            ).req_body
        elif req_type == 'BalanceAssets':
            post_req = BalanceAssetsReq(
                self.config.FieldKeys,
                self.config.F_BHR_books,
                self.config.F_BHR_Year,
                self.config.F_BHR_EndPeriod,
                self.config.F_BHR_Startperiod,
                self.config.F_BHR_accounts
            ).req_body
        else:
            raise HTTPException(status_code=400,detail="请求体未收录，请再次核验请求体格式")
        try:
            self.response = requests.post(
                f"{K3HOST}{api}",
                json=post_req,
                cookies=self.cloud_service.cookies
            )
            if self.response.status_code != 200:
                raise HTTPException(status_code=self.response.status_code, detail="请求失败")
        except HTTPException as e:
            raise e
            # if "认证失败" in str(e):
            #     # 重新登录并更新 Cookies
            #     self.cloud_service.login()
            #     self.response = requests.post(
            #         f"{K3HOST}{api}",
            #         json=post_req,
            #         cookies=self.cloud_service.cookies
            #     )
        return self.response