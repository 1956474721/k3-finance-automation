import copy
from typing import Any, List

from fastapi import HTTPException
from pydantic import ValidationError
from datetime import timedelta, datetime
from collections import defaultdict

from fas_app.config.settings import K3GetSysReportDataAPI, k3BillQueryAPI
from fas_app.schema.request import K3RevenueCostConfig, K3VoucherConfig, K3SupplierConfig, K3BalanceAssetsConfig, \
    K3AdjustmentConfig
from fas_app.schema.response import RevenueCostApiResponse, VoucherResponse, AdjustmentResponse, SupplierResponse, \
    BalanceAssetsApiResponse, DataRequest
from fas_app.service.database_service import RevenueCostInserter, SupplierInserter, VoucherInserter, \
    BalanceAssetsInserter, AdjustmentInserter
from fas_app.utils.data_validation import validate_date, validate_date_range, validate_period, validate_period_range, \
    validate_year, validate_filter
from fas_app.service.k3_login_service import K3CloudService
from fas_app.service.k3_post_service import K3PostService

INSERTER_MAPPING = {
    'RevenueCostReport': RevenueCostInserter,
    'Supplier': SupplierInserter,
    'Voucher': VoucherInserter,
    'BalanceAssets': BalanceAssetsInserter,
    'Adjustment': AdjustmentInserter
}


def generate_date_slices(start_date: datetime, end_date: datetime, params: dict, start_date_field: str,
                         end_date_field: str, step: timedelta = timedelta(days=1)) -> List[dict]:
    """
    生成分片日期请求体的通用方法
    :param start_date: 开始日期
    :param end_date: 结束日期
    :param params: 基础请求参数模板
    :param start_date_field: 开始日期参数字段名
    :param end_date_field: 结束日期参数字段名
    :param step: 时间分片步长（默认1天）
    :return: 分片后的请求体列表
    """
    # 计算总步数
    total_days = (end_date - start_date).days + 1
    count_steps = total_days // step.days
    remainder = total_days % step.days
    if remainder > 0:
        count_steps += 1

    request_bodies = []
    for i in range(count_steps):
        current_start = start_date + i * step
        current_end = min(current_start + step - timedelta(days=1), end_date)

        # 深拷贝参数模板
        request_body = copy.deepcopy(params)
        request_body[start_date_field] = current_start.strftime("%Y-%m-%d %H:%M:%S")
        request_body[end_date_field] = current_end.strftime("%Y-%m-%d %H:%M:%S")

        request_bodies.append(request_body)

    return request_bodies


class K3DataService:
    def __init__(self, cloud_service: K3CloudService):
        self.cloud_service = cloud_service
        self.response = None

    def _call_k3_service(self, params: dict, config_class: Any, api_endpoint, report_type, response_model, data_path,
                         db_names: list):
        """
        通用K3服务调用方法
        :param params:
        :param config_class:
        :param api_endpoint:
        :param report_type:
        :param response_model:
        :param data_path:
        """
        try:
            # 参数验证和配置创建
            config = config_class.model_validate(params)
            k3_post = K3PostService(config, self.cloud_service)
            # 发送请求
            self.response = k3_post.post_response(api_endpoint, report_type)
            # 处理响应数据
            response_data = self.response.json()
            # 处理列表类型的响应数据
            if isinstance(response_data, list):
                response_data = {"data": response_data}
            # 解析响应模型
            response = response_model(**response_data)
            # 通过数据路径获取目标数据
            data = response
            for key in data_path:
                data = getattr(data, key)

            # 获取对应的数据写入器
            inserter_class = INSERTER_MAPPING.get(report_type)
            if not inserter_class:
                raise ValueError(f"未配置{report_type}类型的数据写入处理器")
            # 写入数据到Starrocks
            total = 0
            detail = {}
            for db_name in db_names:
                try:
                    with inserter_class(data, db_name) as inserter:
                        result = inserter.process_data()
                        total += result['inserted'] + result['updated']
                        detail[db_name] = total
                except Exception as e:
                    raise Exception(f"写入 {db_name} 失败: {str(e)}")
            return detail

        except ValidationError as e:
            raise HTTPException(status_code=500, detail=f"配置验证失败: {str(e)}")
        except HTTPException as e:
            raise HTTPException(status_code=500, detail={
                "status": 500,
                "message": f"Internal server error: {str(e)}"})

    # todo 这里可以考虑用异步,但是考虑到如果调用的频率不高,可以暂时不使用异步
    def fetch_revenue_data(self, request: DataRequest):
        """
        收入成本表数据拉取到数仓业务实现逻辑
        :param request:
        :return:
        """
        # 实现数据获取逻辑
        try:
            data = request.data
            params = {
                "FieldKeys": "FBILLNO,MXFSEQ,FMANUMBER,FDATE,FDJLX,FQJ,FJD,FCUSTNAME,FCURNAME,FSALORGNAME,FXSY,FMANAME,FWLSM,FJJDW,FPRICEQTY,FMALB,FPTDH,FBWBNAME,FJSHJ,FBHSJE,FBHSJEBWB,FSE,FNOWAVGHL,FCNYBHSJE,FJTZCBRMB",
                "F_BHR_BEGINDATE": data.get("start_date"),
                "F_BHR_ENDDATE": data.get("end_date"),
                "F_BHR_OrgIds": data.get("org_code"),
                "F_BHR_KHFZ": data.get("customer_group")
            }
            # 数据合法性校验过程
            start_date, end_date = validate_date_range(validate_date(params["F_BHR_BEGINDATE"]),
                                                       validate_date(params["F_BHR_ENDDATE"]))
            # 生成时间切片后的请求体列表
            request_bodies = generate_date_slices(start_date, end_date, params, "F_BHR_BEGINDATE", "F_BHR_ENDDATE",
                                                  timedelta(days=1))
            results = []
            for request_body in request_bodies:
                # 请求数据
                try:
                    detail = self._call_k3_service(
                        params=request_body,
                        config_class=K3RevenueCostConfig,
                        api_endpoint=K3GetSysReportDataAPI,
                        report_type='RevenueCostReport',
                        response_model=RevenueCostApiResponse,
                        data_path=('Result', 'Rows'),  # 对应response.Result.Rows
                        db_names=data.get("db_names")
                    )
                    results.append(detail)
                except Exception as e:
                    raise HTTPException(status_code=500, detail={
                        "status": 500,
                        "message": f"Internal server error: {str(e)}"})
            result = defaultdict(int)
            [(result.update({k: result[k] + v})) for d in results for k, v in d.items()]
            results = dict(result)
            messages = []
            for key, total in results.items():
                messages.append(f"插入'{key}':{total}条到数据库中")
        except Exception as e:
            raise HTTPException(status_code=500, detail={
                "status": 500,
                "message": f"Internal server error: {str(e)}"})
        detail = {
            "status": 200,
            "message": f"执行收入成本表数据拉取任务成功,{','.join(messages)}",
            "databases": f"{[key for key in results.keys()]}"
        }
        return {
            "detail": detail
        }

    def fetch_voucher_data(self, request: DataRequest):
        """
        凭证查询
        :param request:
        :return:
        """
        try:
            data = request.data
            # 数据合法性校验过程
            data['filter'] = validate_filter(data.get("filter"))
            params = {
                "FieldKeys": "FVOUCHERID,FEntity_FEntryID,FDate,FVOUCHERGROUPNO,FACCOUNTID.FNumber,FYEAR,FPERIOD,FEXPLANATION,FACCOUNTID.ffullname,FCURRENCYID.fname,FAMOUNTFOR,FDEBIT,FCREDIT,FAccountBookID.fname,FSystemID.fname,FSourceBillKey.fname",
                "FilterString": data.get("filter")
            }
            details = self._call_k3_service(
                params=params,
                config_class=K3VoucherConfig,
                api_endpoint=k3BillQueryAPI,
                report_type='Voucher',
                response_model=VoucherResponse,
                data_path=('data',),
                db_names=data.get("db_names")
            )
            messages = []
            for key, total in details.items():
                messages.append(f"插入'{key}':{total}条数据数据库中")
        except HTTPException as e:
            raise HTTPException(status_code=500, detail={
                "status": 500,
                "message": f"Internal server error: {str(e)}"})
        detail = {
            "status": 200,
            "message": f"执行凭证查询表数据拉取成功，{','.join(messages)}"
            # "databases":f"{[key for key in details.keys()]}"
        }
        return {
            "detail": detail
        }

    def fetch_balance_assets_data(self, request: DataRequest):
        """

        :param request:
        :return:
        """
        try:
            data = request.data
            # 数据合法性校验
            data["start_period"], data["end_period"] = validate_period_range(validate_period(data.get("start_period")),
                                                                             validate_period(data.get("end_period")))
            data["year"] = validate_year(data["year"])
            params = {
                "FieldKeys": "F_BHR_ACCOUNTBOOK,F_BHR_ORG,F_BHR_PERIOD,FIDENTITYID,F_BHR_ACCOUNTCURRENCY,F_BHR_AccountName,F_BHR_FULLNAME,F_BHR_FLEXNO,F_BHR_flexname,F_BHR_currency,F_BHR_FENDBALANCERMB,F_BHR_FENDBALANCERMB1,F_BHR_FENDBALANCEUSD,F_BHR_FENDBALANCEUSD1",
                "F_BHR_books": data.get("books"),
                "F_BHR_Year": data.get("year"),
                "F_BHR_EndPeriod": data.get("end_period"),
                "F_BHR_Startperiod": data.get("start_period"),
                "F_BHR_accounts": data.get("accounts")
            }
            details = self._call_k3_service(
                params=params,
                config_class=K3BalanceAssetsConfig,
                api_endpoint=K3GetSysReportDataAPI,
                report_type='BalanceAssets',
                response_model=BalanceAssetsApiResponse,
                data_path=('Result', 'Rows'),
                db_names=data.get("db_names")
            )
            messages = []
            for key, total in details.items():
                messages.append(f"插入'{key}':{total}条数据数据库中")
        except HTTPException as e:
            raise HTTPException(status_code=500, detail={
                "status": 500,
                "message": f"Internal server error: {str(e)}"})
        detail = {
            "status": 200,
            "message": f"执行多账簿科目余额表（资产负债类）数据拉取成功，{','.join(messages)}"
            # "databases": f"{[key for key in details.keys()]}"
        }
        return {
            "detail": detail
        }

    def fetch_supplier_data(self, request: DataRequest):
        """

        :param request:
        :return:
        """
        try:
            data = request.data
            params = {
                "FieldKeys": "FSUPPLIERID,FNumber,FUseOrgId,FUseOrgId.fname,FName,FShortName,FGroup.fname,F_CK_FGroup.fname,FAuditDate,FDocumentStatus",
                "FilterString": data.get("filter")
            }
            details = self._call_k3_service(
                params=params,
                config_class=K3SupplierConfig,
                api_endpoint=k3BillQueryAPI,
                report_type='Supplier',
                response_model=SupplierResponse,
                data_path=('data',),
                db_names=data.get("db_names")
            )
            messages = []
            for key, total in details.items():
                messages.append(f"插入'{key}':{total}条数据数据库中")
        except HTTPException as e:
            raise HTTPException(status_code=500, detail={
                "status": 500,
                "message": f"Internal server error: {str(e)}"})
        detail = {
            "status": 200,
            "message": f"执行供应商列表数据拉取成功，{','.join(messages)}"
            # "databases": f"{[key for key in details.keys()]}"
        }
        return {
            "detail": detail
        }

    def fetch_adjustment_data(self, request: DataRequest):
        """

        :param request:
        :return:
        """
        try:
            data = request.data
            # 数据合法性校验过程
            data['filter'] = validate_filter(data.get("filter"))
            params = {
                "FieldKeys": "FID,FEntity_FEntryID,FBillNo,FBILLTYPEID,FDATE,FBUSINESSTYPE.FCaption,FACCTORGID.FNUMBER,FACCTORGNAME,FMATERIALID.FNUMBER,FMATERIALNAME,FMATERIALMODEL,FCURRENCYID.FNAME,FADJUSTMENTAMOUNT,FADJUSTMENTREASON,FSTOCKID.FNAME,FLOT.FNUMBER",
                "FilterString": data.get("filter")
            }
            details = self._call_k3_service(
                params=params,
                config_class=K3AdjustmentConfig,
                api_endpoint=k3BillQueryAPI,
                report_type='Adjustment',
                response_model=AdjustmentResponse,
                data_path=('data',),
                db_names=data.get("db_names")
            )
            messages = []
            for key, total in details.items():
                messages.append(f"插入'{key}':{total}条数据数据库中")
        except HTTPException as e:
            raise HTTPException(status_code=500, detail={
                "status": 500,
                "message": f"Internal server error: {str(e)}"})
        detail = {
            "status": 200,
            "message": f"执行成本调整单列表数据拉取成功，{','.join(messages)}"
            # "databases": f"{[key for key in details.keys()]}"
        }
        return {
            "detail": detail
        }
