import requests
from fas_app.config.settings import K3HOST, k3LoginReq, k3LoginAPI, k3BillQueryAPI, K3GetSysReportDataAPI

# 登录

k3req = requests.post(f"{K3HOST}{k3LoginAPI}", k3LoginReq)

RevenueCostReport = {
    "parameters": [
        "BHR_RevenueCostReport",
        {
            "FieldKeys": "FDJLX,FBILLNO,FDATE,FSALORGNAME,FQJ,FJD,FCUSTNAME,FCURNAME,FSALORGNAME,FXSY,FMANUMBER,FMANAME,FWLSM,FJJDW,FPRICEQTY,FMALB,FPTDH,FBWBNAME,FJSHJ,FBHSJE,FBHSJEBWB,FSE,FNOWAVGHL,FCNYBHSJE,FJTZCBRMB",
            "Model": {
                "F_BHR_BEGINDATE": "2025-01-05 00:00:00",
                "F_BHR_ENDDATE": "2025-01-05 00:00:00",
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
# 收入成本表发送请求
RevenueCostResponse = requests.post(
    f"{K3HOST}{K3GetSysReportDataAPI}",
    json=RevenueCostReport,
    cookies=k3req.cookies
)

# 收入成本表返回数据
# {
#     "Result": {
#         "IsSuccess": true,
#         "RowCount": 754,
#         "Rows": [
#             [
#                 "标准应收单",
#                 "AR02319145",
#                 "2025-01-05",
#                 "深圳市创客工场科技有限公司",
#                 "1",
#                 "1",
#                 "XTOOL天猫旗舰店",
#                 "人民币",
#                 "深圳市创客工场科技有限公司",
#                 "钟志豪",
#                 "P5010341",
#                 "xTool F1 Ultra 激光雕刻机-美标",
#                 "xTool F1 Ultra 激光雕刻机-美标",
#                 "Pcs",
#                 "1",
#                 "产成品",
#                 "",
#                 "人民币",
#                 "25890.07",
#                 "22911.57",
#                 "22911.57",
#                 "2978.5",
#                 "1",
#                 "22911.57",
#                 ""
#             ],
#             [
#                 "标准应收单",
#                 "AR02319146",
#                 "2025-01-05",
#                 "创客工场香港有限公司",
#                 "1",
#                 "1",
#                 "XTOOL独立站-欧洲站",
#                 "欧元",
#                 "创客工场香港有限公司",
#                 "温正柔",
#                 "P5010279",
#                 "旋转附件二代-升级版-D/S/P/F",
#                 "旋转附件二代-升级版-D/S/P/F",
#                 "Pcs",
#                 "-1",
#                 "产成品",
#                 "EU-20026",
#                 "香港元",
#                 "-240.16",
#                 "-198.48",
#                 "-1607.549144",
#                 "-41.68",
#                 "0.9227500000",
#                 "-1483.365972626",
#                 ""
#             ]
#     }
# }

# Voucher = {
#     "data": {
#         "FormId": "GL_VOUCHER",
#         "FilterString": [
#             {
#                 "FieldName": "FPERIOD",
#                 "Compare": "=",
#                 "Value": 1,
#                 "Left": "",
#                 "Right": "",
#                 "Logic": 0
#             },
#             {
#                 "FieldName": "FYEAR",
#                 "Compare": "=",
#                 "Value": 2025,
#                 "Left": "",
#                 "Right": "",
#                 "Logic": 0
#             },
#             {
#                 "FieldName": "FSystemID.fname",
#                 "Compare": "=",
#                 "Value": "总账",
#                 "Left": "",
#                 "Right": "",
#                 "Logic": 0
#             },
#             {
#                 "FieldName": "FACCOUNTID.FNumber",
#                 "Compare": "=",
#                 "Value": "6403",
#                 "Left": "",
#                 "Right": "",
#                 "Logic": 0
#             }
#         ],
#         "limit": 0,
#         "FieldKeys": "FVOUCHERID,FDate,FYEAR,FPERIOD,FVOUCHERGROUPNO,FEXPLANATION,FACCOUNTID,FACCOUNTID.FNumber,FACCOUNTID.FName,FACCOUNTID.ffullname,FCURRENCYID.fname,FAMOUNTFOR,FDEBIT,FCREDIT,FAccountBookID.fname,FSystemID.fname,FSourceBillKey.fname"
#     }
# }
# # 凭证查询表发送请求
VoucherResponse = requests.post(f"{K3HOST}{k3BillQueryAPI}",
                                json=Voucher,
                                cookies=k3req.cookies)
# 凭证查询表返回体
# [
#     {
#         "FVOUCHERID": 637626,
#         "FDate": "2025-01-31T00:00:00",
#         "FYEAR": 2025,
#         "FPERIOD": 1,
#         "FVOUCHERGROUPNO": "544",
#         "FEXPLANATION": "运输费转营业成本",
#         "FACCOUNTID": 3758038,
#         "FACCOUNTID.FNumber": "6403",
#         "FACCOUNTID.FName": "主营业务成本-运输费",
#         "FACCOUNTID.ffullname": "主营业务成本-运输费",
#         "FCURRENCYID.fname": "香港元",
#         "FAMOUNTFOR": 47863.6900000000,
#         "FDEBIT": 47863.6900000000,
#         "FCREDIT": 0.0,
#         "FAccountBookID.fname": "创客工场香港有限公司港币账簿",
#         "FSystemID.fname": "总账",
#         "FSourceBillKey.fname": "自动转账"
#     },
#     {
#         "FVOUCHERID": 637626,
#         "FDate": "2025-01-31T00:00:00",
#         "FYEAR": 2025,
#         "FPERIOD": 1,
#         "FVOUCHERGROUPNO": "544",
#         "FEXPLANATION": "运输费转营业成本",
#         "FACCOUNTID": 3758038,
#         "FACCOUNTID.FNumber": "6403",
#         "FACCOUNTID.FName": "主营业务成本-运输费",
#         "FACCOUNTID.ffullname": "主营业务成本-运输费",
#         "FCURRENCYID.fname": "香港元",
#         "FAMOUNTFOR": 2118.4900000000,
#         "FDEBIT": 2118.4900000000,
#         "FCREDIT": 0.0,
#         "FAccountBookID.fname": "创客工场香港有限公司港币账簿",
#         "FSystemID.fname": "总账",
#         "FSourceBillKey.fname": "自动转账"
#     }
# ]

# Supplier = {
#     "data": {
#         "FormId": "BD_SUPPLIER",
#         "FieldKeys": "FSUPPLIERID,FNumber,FUseOrgId,FUseOrgId.fname,FName,FShortName,FGroup.fname,F_CK_FGroup.fname,FAuditDate,FDocumentStatus",
#         "FilterString": ""
#     }
# }
# # 供应商列表发送请求
# SupplierResponse = requests.post(f"{K3HOST}{k3BillQueryAPI}",
#                                  json=Supplier,
#                                  cookies=k3req.cookies)
# 供应商列表返回数据
# [
#     {
#         "FSUPPLIERID": 122771,
#         "FNumber": "Z0320",
#         "FUseOrgId": 1,
#         "FUseOrgId.fname": "深圳市创客工场科技有限公司",
#         "FName": "深圳市玲珑印刷有限公司",
#         "FShortName": "玲珑",
#         "FGroup.fname": "待定/禁用厂商",
#         "F.CK.FGroup.fname": null,
#         "FAuditDate": "2025-02-28T07:18:10.193",
#         "FDocumentStatus": "C"
#     },
#     {
#         "FSUPPLIERID": 122779,
#         "FNumber": "Z0321",
#         "FUseOrgId": 1,
#         "FUseOrgId.fname": "深圳市创客工场科技有限公司",
#         "FName": "深圳市粤昌彩盒纸品有限公司",
#         "FShortName": "粤昌",
#         "FGroup.fname": "待定/禁用厂商",
#         "F.CK.FGroup.fname": null,
#         "FAuditDate": "2025-02-28T07:18:10.193",
#         "FDocumentStatus": "C"
#     }
# ]

# Adjustment = {
#     "data": {
#         "FormId": "HS_AdjustmentBill",
#         "FieldKeys": "FID,FEntity_FEntryID,FBillNo,FBILLTYPEID,FDATE,FBUSINESSTYPE.FCaption,FACCTORGID.FNUMBER,FACCTORGNAME,FMATERIALID.FNUMBER,FMATERIALNAME,FMATERIALMODEL,FCURRENCYID.FNAME,FADJUSTMENTAMOUNT,FADJUSTMENTREASON,FSTOCKID.FNAME,FLOT.FNUMBER",
#         "limit": 0,
#         "FilterString": [{"FieldName": "FDate", "Compare": "92", "Value": "", "Left": "", "Right": "", "Logic": 0}]
#     }
# }
# # 成本调整单列表发送请求
# AdjustmentResponse = requests.post(f"{K3HOST}{k3BillQueryAPI}",
#                                    json=Adjustment,
#                                    cookies=k3req.cookies)
# 成本调整单返回数据
# [
#     {
#         "FID": 223414,
#         "FEntity.FEntryID": 550115,
#         "FBillNo": "CBTZD10058669",
#         "FBILLTYPEID": "4d20243e32b14834aae8a96525354bcd",
#         "FDATE": "2025-02-01T00:00:00",
#         "FBUSINESSTYPE.FCaption": "期初入库调整",
#         "FACCTORGID.FNUMBER": "500",
#         "FACCTORGNAME": "深圳市酷奇优品贸易有限公司",
#         "FMATERIALID.FNUMBER": "P5020162",
#         "FMATERIALNAME": "耗材库_亚克力体验包_V1.0",
#         "FMATERIALMODEL": "Material_Acrylic Trial Kit_V1.0",
#         "FCURRENCYID.FNAME": "人民币",
#         "FADJUSTMENTAMOUNT": 0.0100000000,
#         "FADJUSTMENTREASON": "采购入库期初调差",
#         "FSTOCKID.FNAME": "酷奇-惠州耗材仓",
#         "FLOT.FNUMBER": null
#     },
#     {
#         "FID": 223415,
#         "FEntity.FEntryID": 550116,
#         "FBillNo": "CBTZD10058670",
#         "FBILLTYPEID": "4d20243e32b14834aae8a96525354bcd",
#         "FDATE": "2025-02-01T00:00:00",
#         "FBUSINESSTYPE.FCaption": "期初入库调整",
#         "FACCTORGID.FNUMBER": "500",
#         "FACCTORGNAME": "深圳市酷奇优品贸易有限公司",
#         "FMATERIALID.FNUMBER": "P5020163",
#         "FMATERIALNAME": "耗材库_胶合板体验包_V1.0（含木）",
#         "FMATERIALMODEL": "Material_Plywood Trial Kit_V1.0",
#         "FCURRENCYID.FNAME": "人民币",
#         "FADJUSTMENTAMOUNT": -0.0100000000,
#         "FADJUSTMENTREASON": "采购入库期初调差",
#         "FSTOCKID.FNAME": "酷奇-惠州耗材仓",
#         "FLOT.FNUMBER": null
#     }
# ]

# BalanceAssets = {
#     "parameters": ["BHR_gl_rpt_BalanceAssets",
#                    {
#                        "FieldKeys": "F_BHR_ACCOUNTBOOK,F_BHR_ORG,F_BHR_PERIOD,FIDENTITYID,F_BHR_ACCOUNTCURRENCY,F_BHR_AccountName,F_BHR_FULLNAME,F_BHR_FLEXNO,F_BHR_flexname,F_BHR_currency,F_BHR_FENDBALANCERMB,F_BHR_FENDBALANCERMB1,F_BHR_FENDBALANCEUSD,F_BHR_FENDBALANCEUSD1",
#                        "Model": {
#                            "F_BHR_books": [
#                                {"FNumber": "002"},
#                                {"FNumber": "003"},
#                                {"FNumber": "004"},
#                                {"FNumber": "005"},
#                                {"FNumber": "006"},
#                                {"FNumber": "007"},
#                                {"FNumber": "008"},
#                                {"FNumber": "009"},
#                                {"FNumber": "010"},
#                                {"FNumber": "011"},
#                                {"FNumber": "012"},
#                                {"FNumber": "013"},
#                                {"FNumber": "014"},
#                                {"FNumber": "015"},
#                                {"FNumber": "016"},
#                                {"FNumber": "017"},
#                                {"FNumber": "018"},
#                                {"FNumber": "019"},
#                                {"FNumber": "020"},
#                                {"FNumber": "021"},
#                                {"FNumber": "022"},
#                                {"FNumber": "023"},
#                                {"FNumber": "024"},
#                                {"FNumber": "025"},
#                                {"FNumber": "026"},
#                                {"FNumber": "027"},
#                                {"FNumber": "028"},
#                                {"FNumber": "029"},
#                                {"FNumber": "030"},
#                                {"FNumber": "031"},
#                                {"FNumber": "032"},
#                                {"FNumber": "033"},
#                                {"FNumber": "034"},
#                                {"FNumber": "035"},
#                                {"FNumber": "036"},
#                                {"FNumber": "920"},
#                                {"FNumber": "921"},
#                                {"FNumber": "922"}
#                            ],
#                            "F_BHR_Year": 2025,
#                            "F_BHR_EndPeriod": "1",
#                            "F_BHR_Startperiod": "1",
#                            "F_BHR_accounts": [
#                                {
#                                    "FNumber": "1123"
#                                }
#                            ]
#                        }
#                    }]
# }
# # 多账簿发送请求
# BalanceAssetsResponse = requests.post(f"{K3HOST}{K3GetSysReportDataAPI}",
#                                       json=BalanceAssets,
#                                       cookies=k3req.cookies)

# 多账簿返回数据
# {
#     "Result": {
#         "IsSuccess": true,
#         "RowCount": 250,
#         "Rows": [
#             [
#                 "深圳创客工场账簿",
#                 "深圳市创客工场科技有限公司",
#                 "202501",
#                 "1",
#                 "人民币",
#                 "预付账款",
#                 "预付账款",
#                 "A0327",
#                 "东莞市伟创动力科技有限公司",
#                 "人民币",
#                 "58400",
#                 "",
#                 "8146.8",
#                 ""
#             ],
#             [
#                 "深圳创客工场账簿",
#                 "深圳市创客工场科技有限公司",
#                 "202501",
#                 "2",
#                 "人民币",
#                 "预付账款",
#                 "预付账款",
#                 "Z0110",
#                 "佛山市禅城区舜隆塑料模具厂",
#                 "人民币",
#                 "28520",
#                 "",
#                 "3978.54",
#                 ""
#             ]
#     }
# }


# 登录
k3req = requests.post(f"{K3HOST}{k3LoginAPI}", k3LoginReq)
RevenueCostReport = {"parameters": [1, 2, 3]}
# 请求数据接口获得数据
RevenueCostResponse = requests.post(f"{K3HOST}{K3GetSysReportDataAPI}", json=RevenueCostReport, cookies=k3req.cookies)

# 请求数据接口获得数据
Voucher = {"FNumber": "914"}
VoucherResponse = requests.post(f"{K3HOST}{k3BillQueryAPI}", json=Voucher, cookies=k3req.cookies)

['标准应收单', 'AR02319145', '2025-01-05', '深圳市创客工场科技有限公司', '1', '1', 'XTOOL天猫旗舰店', '人民币', '深圳市创客工场科技有限公司', '钟志豪', 'P5010341', 'xTool F1 Ultra 激光雕刻机-美标', 'xTool F1 Ultra 激光雕刻机-美标', 'Pcs', '1', '产成品', '', '人民币', '25890.07', '22911.57', '22911.57', '2978.5', '1', '22911.57', '']