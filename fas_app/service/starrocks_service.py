from datetime import datetime
from typing import Any

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
import logging

logger = logging.getLogger(__name__)
from fas_app.dao.databases import SessionLocal
from fas_app.model.k3_models import *


class InsertToStarrocks:
    def __init__(self, data: Any):
        self.data = data
        self.db = SessionLocal()
    def revenue_cost_service(self):
        """
        用于将收入成本表的数据写入到数据库中
        :return:回传是否成功写入数据，若未成功则回滚事务并抛出异常
        """
        try:
            ## 获取当前数据库中存在的联合主键
            existing_records = self.db.query(
                RevenueCostK3.f_bill_no,
                RevenueCostK3.f_detail_no,
                RevenueCostK3.f_sku,
                RevenueCostK3.f_date
            ).all()
            existing_keys = {(r.f_bill_no,r.f_detail_no, r.f_sku, r.f_date) for r in existing_records}

            # 分离插入和更新数据
            to_insert = []
            to_update = []
            for row in self.data:
                key = (row[0], row[1],row[2], datetime.strptime(row[3], "%Y-%m-%d"))
                if key in existing_keys:
                    to_update.append(row)
                else:
                    to_insert.append(row)
            # 3. 批量插入（分批次）
            print(f'to_insert数据量: {len(to_insert)}, to_update数据量: {len(to_update)}')
            BATCH_SIZE = 1000
            total_inserted = 0
            for i in range(0, len(to_insert), BATCH_SIZE):
                batch = to_insert[i:i + BATCH_SIZE]
                insert_objects = []
                for row in batch:
                    try:
                        obj = RevenueCostK3(f_bill_no=row[0],
                                      f_detail_no=row[1],
                                      f_sku=row[2],
                                      f_date=datetime.strptime(row[3], "%Y-%m-%d"),
                                      f_bill_type=row[4],
                                      f_period=int(row[5]) if row[5] != '' else 0,
                                      f_quarter=int(row[6]) if row[6] != '' else 0,
                                      f_customer_name=row[7],
                                      f_currency_name=row[8],
                                      f_sale_org=row[9],
                                      f_salesperson=row[10],
                                      f_product_name=row[11],
                                      f_product_description=row[12],
                                      f_price_unit=row[13],
                                      f_price_quantity=int(row[14]) if row[14] != '' else 0,
                                      f_sku_category=row[15],
                                      f_plat_order_no=row[16],
                                      f_book_currency_name=row[17],
                                      f_ori_tax_revenue=float(row[18]) if row[18] != '' else 0.0,
                                      f_ori_revenue=float(row[19]) if row[19] != '' else 0.0,
                                      f_book_revenue=float(row[20]) if row[20] != '' else 0.0,
                                      f_ori_tax=float(row[21]) if row[21] != '' else 0.0,
                                      f_to_cny_rate=float(row[22]) if row[22] != '' else 0.0,
                                      f_cny_revenue=float(row[23]) if row[23] != '' else 0.0,
                                      f_cny_cost=float(row[24]) if row[24] != '' else 0.0,
                                      create_time=datetime.now(),
                                      update_time=datetime.now()
                            )
                        insert_objects.append(obj)
                    except Exception as e:
                        print(f"数据转换失败: {row}，错误: {str(e)}")
                    continue
                update_data = []
                if to_update:
                    update_data = [{
                        "f_bill_no": row[0],
                        "f_sku": row[1],
                        "f_date": datetime.strptime(row[2], "%Y-%m-%d"),
                        "f_bill_type": row[3],
                        "f_period": int(row[4]) if row[4] != '' else 0,
                        "f_quarter": int(row[5]) if row[5] != '' else 0,
                        "f_customer_name": row[6],
                        "f_currency_name": row[7],
                        "f_sale_org": row[8],
                        "f_salesperson": row[9],
                        "f_product_name": row[10],
                        "f_product_description": row[11],
                        "f_price_unit": row[12],
                        "f_price_quantity": int(row[13]) if row[13] != '' else 0,
                        "f_sku_category": row[14],
                        "f_plat_order_no": row[15],
                        "f_book_currency_name": row[16],
                        "f_ori_tax_revenue": float(row[17]) if row[17] != '' else 0.0,
                        "f_ori_revenue": float(row[18]) if row[18] != '' else 0.0,
                        "f_book_revenue": float(row[19]) if row[19] != '' else 0.0,
                        "f_ori_tax": float(row[20]) if row[20] != '' else 0.0,
                        "f_to_cny_rate": float(row[21]) if row[21] != '' else 0.0,
                        "f_cny_revenue": float(row[22]) if row[22] != '' else 0.0,
                        "f_cny_cost": float(row[23]) if row[23] != '' else 0.0,
                        "create_time": datetime.now(),
                        "update_time": datetime.now()
                    } for row in to_update]


                try:
                    self.db.bulk_save_objects(insert_objects)
                    self.db.bulk_update_mappings(RevenueCostK3, update_data)
                    self.db.commit()
                    total_inserted += len(insert_objects)
                    print(f"批次 {i // BATCH_SIZE + 1} 插入成功，数量: {len(insert_objects)}")
                except IntegrityError as e:
                    self.db.rollback()
                    print(f"重复数据冲突: {str(e)}")
                except Exception as e:
                    self.db.rollback()
                    print(f"插入失败: {str(e)}")
                    raise
            # 4. 验证数据完整性
            db_count = self.db.query(RevenueCostK3).count()
            logger.info(f"数据完整性报告: 输入 {len(self.data)} 条，写入 {total_inserted} 条，数据库总数 {db_count} 条")
        except Exception as e:
            self.db.rollback()
            logger.error(f"全局异常: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            self.db.close()




    def voucher_service(self):
        """
        用于将凭证查询表的数据写入到数据库中
        :return:回传是否成功写入数据，若未成功则回滚事务并抛出异常
        """
        try:
            ## 获取当前数据库中存在的联合主键
            existing_records = self.db.query(
                VoucherK3.f_id,
                VoucherK3.f_entry_id,
                VoucherK3.f_date
            ).all()
            existing_keys = {(r.f_id,r.f_entry_id, r.f_date) for r in existing_records}

            # 分离插入和更新数据
            to_insert = []
            to_update = []
            for row in self.data:
                key = (row.FVOUCHERID,row.FEntryID, row.FDate)
                if key in existing_keys:
                    to_update.append(row)
                else:
                    to_insert.append(row)

            # 3. 批量插入（分批次）
            print(f'to_insert数据量: {len(to_insert)}, to_update数据量: {len(to_update)}')
            BATCH_SIZE = 1000
            total_inserted = 0
            for i in range(0, len(to_insert), BATCH_SIZE):
                batch = to_insert[i:i + BATCH_SIZE]
                insert_objects = []
                for row in batch:
                    try:
                        obj = VoucherK3(f_id = row.FVOUCHERID,
                                f_entry_id=row.FEntryID,
                                f_date = row.FDate,
                                f_voucher_group_no=row.FVOUCHERGROUPNO,
                                f_account_id=row.FACCOUNTID,
                                f_year = row.FYEAR,
                                f_period = row.FPERIOD,
                                f_explanation = row.FEXPLANATION,
                                f_account_name = row.FACCOUNTID_ffullname,
                                f_currency = row.FCURRENCYID_fname,
                                f_amount = row.FAMOUNTFOR,
                                f_debit = row.FDEBIT,
                                f_credit = row.FCREDIT,
                                f_account_book = row.FAccountBookID_fname,
                                f_bill_source = row.FSystemID_fname,
                                f_from_system = row.FSourceBillKey_fname,
                                create_time=datetime.now(),
                                update_time=datetime.now()
                              )
                        insert_objects.append(obj)
                    except Exception as e:
                        print(f"数据转换失败: {row}，错误: {str(e)}")
                    continue

                # update_data = []
                # if to_update:
                #     update_data = [VoucherK3(f_id = row.FVOUCHERID,
                #                     f_entry_id = row.FEntryID,
                #                     f_date = row.FDate,
                #                     f_voucher_group_no=row.FVOUCHERGROUPNO,
                #                     f_account_id=row.FACCOUNTID,
                #                     f_year = row.FYEAR,
                #                     f_period = row.FPERIOD,
                #                     f_explanation = row.FEXPLANATION,
                #                     f_account_name = row.FACCOUNTID_ffullname,
                #                     f_currency = row.FCURRENCYID_fname,
                #                     f_amount = row.FAMOUNTFOR,
                #                     f_debit = row.FDEBIT,
                #                     f_credit = row.FCREDIT,
                #                     f_account_book = row.FAccountBookID_fname,
                #                     f_bill_source = row.FSystemID_fname,
                #                     f_from_system = row.FSourceBillKey_fname,
                #                     update_time=datetime.now()
                #                   ) for row in to_update]

                try:
                    self.db.bulk_save_objects(insert_objects)
                    # self.db.bulk_save_objects(update_data)
                    self.db.commit()
                    total_inserted += len(insert_objects)
                    print(f"批次 {i // BATCH_SIZE + 1} 插入成功，数量: {len(insert_objects)}")
                except IntegrityError as e:
                    self.db.rollback()
                    print(f"重复数据冲突: {str(e)}")
                except Exception as e:
                    self.db.rollback()
                    print(f"插入失败: {str(e)}")
                    raise
            # 4. 验证数据完整性
            db_count = self.db.query(VoucherK3).count()
            print(f"数据完整性报告: 输入 {len(self.data)} 条，写入 {total_inserted} 条，数据库总数 {db_count} 条")
        except Exception as e:
            self.db.rollback()
            logger.error(f"全局异常: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            self.db.close()

    def balance_assets_service(self):
        """

        :return:
        """
        try:
            ## 获取当前数据库中存在的联合主键
            existing_records = self.db.query(
                BalanceAssetsK3.f_account_book,
                BalanceAssetsK3.f_org,
                BalanceAssetsK3.f_period,
                BalanceAssetsK3.f_entry_id
            ).all()
            existing_keys = {(r.f_account_book, r.f_org, r.f_period, r.f_entry_id) for r in existing_records}

            # 分离插入和更新数据
            to_insert = []
            to_update = []
            for row in self.data:
                key = (row[0], row[1], row[2], int(row[3]))
                if key in existing_keys:
                    to_update.append(row)
                else:
                    to_insert.append(row)
            # 3. 批量插入（分批次）
            print(f'to_insert数据量: {len(to_insert)}, to_update数据量: {len(to_update)}')
            BATCH_SIZE = 1000
            total_inserted = 0
            for i in range(0, len(to_insert), BATCH_SIZE):
                batch = to_insert[i:i + BATCH_SIZE]
                insert_objects = []
                for row in batch:
                    try:
                        obj = BalanceAssetsK3(f_account_book = row[0],
                                            f_org = row[1],
                                            f_period = row[2],
                                            f_entry_id = int(row[3]),
                                            f_account_currency = row[4],
                                            f_account_name = row[5],
                                            f_account_fullname = row[6],
                                            f_flex_no = int(row[7]) if row[7] != '' else 0,
                                            f_flex_name = row[8],
                                            f_currency = row[9],
                                            f_end_balance_rmb = float(row[10]) if row[10] != '' else 0.0,
                                            f_end_balance_rmb1 = float(row[11]) if row[11] != '' else 0.0,
                                            f_end_balance_usd = float(row[12]) if row[12] != '' else 0.0,
                                            f_end_balance_usd1 = float(row[13]) if row[13] != '' else 0.0,
                                            create_time=datetime.now(),
                                            update_time=datetime.now()
                                            )
                        insert_objects.append(obj)
                    except Exception as e:
                        print(f"数据转换失败: {row}，错误: {str(e)}")
                    continue
                update_data = []
                if to_update:
                    update_data = [BalanceAssetsK3(f_account_book = row[0],
                                            f_org = row[1],
                                            f_period = row[2],
                                            f_entry_id = int(row[3]),
                                            f_account_currency = row[4],
                                            f_account_name = row[5],
                                            f_account_fullname = row[6],
                                            f_flex_no = int(row[7]) if row[7] != '' else 0,
                                            f_flex_name = row[8],
                                            f_currency = row[9],
                                            f_end_balance_rmb = float(row[10]) if row[10] != '' else 0.0,
                                            f_end_balance_rmb1 = float(row[11]) if row[11] != '' else 0.0,
                                            f_end_balance_usd = float(row[12]) if row[12] != '' else 0.0,
                                            f_end_balance_usd1 = float(row[13]) if row[13] != '' else 0.0,
                                            create_time=datetime.now(),
                                            update_time=datetime.now()
                                            ) for row in to_update]

                try:
                    self.db.bulk_save_objects(insert_objects)
                    self.db.bulk_save_objects(update_data)
                    self.db.commit()
                    total_inserted += len(insert_objects)
                    print(f"批次 {i // BATCH_SIZE + 1} 插入成功，数量: {len(insert_objects)}")
                except IntegrityError as e:
                    self.db.rollback()
                    print(f"重复数据冲突: {str(e)}")
                except Exception as e:
                    self.db.rollback()
                    print(f"插入失败: {str(e)}")
                    raise
            # 4. 验证数据完整性
            db_count = self.db.query(BalanceAssetsK3).count()
            logger.info(f"数据完整性报告: 输入 {len(self.data)} 条，写入 {total_inserted} 条，数据库总数 {db_count} 条")
        except Exception as e:
            self.db.rollback()
            logger.error(f"全局异常: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            self.db.close()

    def supplier_service(self):
        """

        :return:
        """
        try:
            ## 获取当前数据库中存在的联合主键
            existing_records = self.db.query(
                SupplierK3.f_id
            ).all()
            existing_keys = {r.f_id for r in existing_records}

            # 分离插入和更新数据
            to_insert = []
            to_update = []
            for row in self.data:
                key = row.FSUPPLIERID
                if key in existing_keys:
                    to_update.append(row)
                else:
                    to_insert.append(row)

            # 3. 批量插入（分批次）
            print(f'to_insert数据量: {len(to_insert)}, to_update数据量: {len(to_update)}')
            BATCH_SIZE = 1000
            total_inserted = 0
            for i in range(0, len(to_insert), BATCH_SIZE):
                batch = to_insert[i:i + BATCH_SIZE]
                insert_objects = []
                for row in batch:
                    try:
                        obj = SupplierK3(f_id=row.FSUPPLIERID,
                                        f_number=row.FNumber,
                                        f_used_org_id = row.FUSEORGID,
                                        f_used_org_name = row.FUseOrgIdName,
                                        f_name = row.FName,
                                        f_short_name = row.FShortName,
                                        f_first_group = row.FGroupName,
                                        f_second_group = row.FCKFGroupName,
                                        f_audit_date = row.FAuditDate,
                                        f_documnet_status = row.FDocumentStatus,
                                        create_time=datetime.now(),
                                        update_time=datetime.now()
                                        )
                        insert_objects.append(obj)
                    except Exception as e:
                        print(f"数据转换失败: {row}，错误: {str(e)}")
                    continue

                update_data = []
                if to_update:
                    update_data = [SupplierK3(f_id=row.FSUPPLIERID,
                                        f_number=row.FNumber,
                                        f_used_org_id = row.FUSEORGID,
                                        f_used_org_name = row.FUseOrgIdName,
                                        f_name = row.FName,
                                        f_short_name = row.FShortName,
                                        f_first_group = row.FGroupName,
                                        f_second_group = row.FCKFGroupName,
                                        f_audit_date = row.FAuditDate,
                                        f_documnet_status = row.FDocumentStatus,
                                        update_time=datetime.now()
                                  ) for row in to_update]

                try:
                    self.db.bulk_save_objects(insert_objects)
                    self.db.bulk_save_objects(update_data)
                    self.db.commit()
                    total_inserted += len(insert_objects)
                    print(f"批次 {i // BATCH_SIZE + 1} 插入成功，数量: {len(insert_objects)}")
                except IntegrityError as e:
                    self.db.rollback()
                    print(f"重复数据冲突: {str(e)}")
                except Exception as e:
                    self.db.rollback()
                    print(f"插入失败: {str(e)}")
                    raise
            # 4. 验证数据完整性
            db_count = self.db.query(SupplierK3).count()
            print(f"数据完整性报告: 输入 {len(self.data)} 条，写入 {total_inserted} 条，数据库总数 {db_count} 条")
        except Exception as e:
            self.db.rollback()
            logger.error(f"全局异常: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            self.db.close()