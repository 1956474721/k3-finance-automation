from datetime import datetime
from abc import ABC, abstractmethod
from typing import Any, Type, List, Set, Tuple, Dict

import logging

from sqlalchemy import text

logger = logging.getLogger(__name__)
from fas_app.dao.databases import get_db
from fas_app.model.k3_models import RevenueCostK3, SupplierK3, VoucherK3, BalanceAssetsK3, AdjustmentK3

from fas_app.utils.parse_datetime import parse_k3_date


class BaseDBInserter(ABC):
    def __init__(self, data: Any,db_name: str = 'starrocks'):
        self.data = data
        self.db_name = db_name
        self.db = next(get_db(db_name))
        self.model = self.get_model()
        self.primary_keys = self.get_primary_keys()

    @abstractmethod
    def get_model(self) -> Type:
        """获取ORM模型类"""
        pass

    @abstractmethod
    def get_primary_keys(self) -> List[str]:
        """获取主键字段列表"""
        pass

    @abstractmethod
    def convert_row(self, row: Any) -> Dict:
        """数据行转换方法"""
        pass

    def get_table_name(self) -> str:
        """动态获取ORM模型的表名"""
        if not hasattr(self.model, '__tablename__'):
            raise AttributeError(f"Model {self.model.__name__} 缺少 __tablename__ 属性")
        return self.model.__tablename__

    def execute_post_optimize(self):
        """执行ClickHouse表去重操作"""
        if self.db_name.lower() == 'clickhouse':
            table_name = self.get_table_name()
            optimize_sql = f"OPTIMIZE TABLE dev.{table_name} FINAL;"
            print(optimize_sql)
            logger.info(f"Executing ClickHouse optimize: {optimize_sql}")
            try:
                self.db.execute(text(optimize_sql))
                self.db.commit()
                logger.info(f"Table {table_name} optimized successfully")
            except Exception as e:
                logger.error(f"Optimize table failed: {str(e)}")
                self.db.rollback()
                raise RuntimeError(f"Table optimize failed: {str(e)}")

    def get_existing_keys(self) -> Set[Tuple]:
        """获取已存在的主键集合"""
        query = self.db.query(*[getattr(self.model, pk) for pk in self.primary_keys])
        return {tuple(row) for row in query.all()}

    def process_data(self, batch_size: int = 1000) -> Dict[str, int]:
        """通用数据处理流程"""
        existing_keys = self.get_existing_keys()
        to_insert, to_update = self._split_data(existing_keys)

        total_inserted = self._batch_process(
            data=to_insert,
            process_type='insert',
            batch_size=batch_size
        )

        total_updated = self._batch_process(
            data=to_update,
            process_type='update',
            batch_size=batch_size
        )

        self._validate_integrity(total_inserted)
        self.execute_post_optimize()
        return {'inserted': total_inserted, 'updated': total_updated}

    def _split_data(self, existing_keys: Set[Tuple]) -> Tuple[List, List]:
        """分离插入和更新数据"""
        to_insert = []
        to_update = []
        for row in self.data:
            converted_row = self.convert_row(row)
            key = tuple(converted_row[pk] for pk in self.primary_keys)
            if key in existing_keys:
                to_update.append(row)
            else:
                to_insert.append(row)
        return to_insert, to_update

    def _batch_process(self, data: List, process_type: str, batch_size: int) -> int:
        """批量处理数据"""
        total = 0
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            try:
                if process_type == 'insert':
                    self._process_insert_batch(batch)
                else:
                    self._process_update_batch(batch)
                total += len(batch)
            except Exception as e:
                self.db.rollback()
                raise {
                    "status_code":500,
                    "message": f"批次处理失败: {str(e)}"
                }
        return total

    def _process_insert_batch(self, batch: List) -> None:
        """处理插入批次"""
        objects = [self.model(**self.convert_row(row)) for row in batch]
        self.db.bulk_save_objects(objects)
        self.db.commit()

    def _process_update_batch(self, batch: List) -> None:
        """处理更新批次"""
        mappings = [self.convert_row(row) for row in batch]
        self.db.bulk_update_mappings(self.model, mappings)
        self.db.commit()

    def _validate_integrity(self, inserted: int) -> None:
        """数据完整性验证"""
        db_count = self.db.query(self.model).count()
        logger.info(f"数据完整性: 输入 {len(self.data)} 条，写入 {inserted} 条，总数 {db_count} 条")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.db.close()


class RevenueCostInserter(BaseDBInserter):
    def get_model(self) -> Type:
        return RevenueCostK3

    def get_primary_keys(self) -> List[str]:
        return ['f_bill_no', 'f_detail_no', 'f_sku', 'f_date']

    def convert_row(self, row: Any) -> Dict:
        # 统一数据转换逻辑
        return {'f_bill_no': row[0],
                'f_detail_no': row[1],
                'f_sku': row[2],
                'f_date': datetime.strptime(row[3], "%Y-%m-%d"),
                'f_bill_type': row[4],
                'f_period': int(row[5]) if row[5] != '' else 0,
                'f_quarter': int(row[6]) if row[6] != '' else 0,
                'f_customer_name': row[7],
                'f_currency_name': row[8],
                'f_sale_org': row[9],
                'f_salesperson': row[10],
                'f_product_name': row[11],
                'f_product_description': row[12],
                'f_price_unit': row[13],
                'f_price_quantity': int(row[14]) if row[14] != '' else 0,
                'f_sku_category': row[15],
                'f_plat_order_no': row[16],
                'f_book_currency_name': row[17],
                'f_ori_tax_revenue': float(row[18]) if row[18] != '' else 0.0,
                'f_ori_revenue': float(row[19]) if row[19] != '' else 0.0,
                'f_book_revenue': float(row[20]) if row[20] != '' else 0.0,
                'f_ori_tax': float(row[21]) if row[21] != '' else 0.0,
                'f_to_cny_rate': float(row[22]) if row[22] != '' else 0.0,
                'f_cny_revenue': float(row[23]) if row[23] != '' else 0.0,
                'f_cny_cost': float(row[24]) if row[24] != '' else 0.0,
                'create_time': datetime.now(),
                'update_time': datetime.now()
                }


class VoucherInserter(BaseDBInserter):

    def get_model(self) -> Type:
        return VoucherK3

    def get_primary_keys(self) -> List[str]:
        return ['f_id', 'f_entry_id', 'f_date']

    def convert_row(self, row: Any) -> Dict:
        # 统一数据转换逻辑
        return {"f_id": row.FVOUCHERID,
                "f_entry_id": row.FEntryID,
                "f_date": row.FDate,
                "f_voucher_group_no": row.FVOUCHERGROUPNO,
                "f_account_id": row.FACCOUNTID,
                "f_year": row.FYEAR,
                "f_period": row.FPERIOD,
                'f_explanation': row.FEXPLANATION,
                'f_account_name': row.FACCOUNTID_ffullname,
                'f_currency': row.FCURRENCYID_fname,
                'f_amount': row.FAMOUNTFOR,
                'f_debit': row.FDEBIT,
                'f_credit': row.FCREDIT,
                'f_account_book': row.FAccountBookID_fname,
                'f_bill_source': row.FSystemID_fname,
                'f_from_system': row.FSourceBillKey_fname,
                'create_time': datetime.now(),
                'update_time': datetime.now()
                }


class BalanceAssetsInserter(BaseDBInserter):
    def get_model(self) -> Type:
        return BalanceAssetsK3

    def get_primary_keys(self) -> List[str]:
        return ['f_account_book', 'f_org', 'f_period', 'f_entry_id']

    def convert_row(self, row: Any) -> Dict:
        # 统一数据转换逻辑
        return {"f_account_book": row[0],
                "f_org": row[1],
                "f_period": row[2],
                "f_entry_id": int(row[3]),
                "f_account_currency": row[4],
                "f_account_name": row[5],
                "f_account_fullname": row[6],
                "f_flex_no": int(row[7]) if row[7] != '' else 0,
                "f_flex_name": row[8],
                "f_currency": row[9],
                "f_end_balance_rmb": float(row[10]) if row[10] != '' else 0.0,
                "f_end_balance_rmb1": float(row[11]) if row[11] != '' else 0.0,
                "f_end_balance_usd": float(row[12]) if row[12] != '' else 0.0,
                "f_end_balance_usd1": float(row[13]) if row[13] != '' else 0.0,
                'create_time': datetime.now(),
                'update_time': datetime.now()
                }


class SupplierInserter(BaseDBInserter):
    def get_model(self) -> Type:
        return SupplierK3

    def get_primary_keys(self) -> List[str]:
        return ['f_id']

    def convert_row(self, row: Any) -> Dict:
        # 统一数据转换逻辑
        return {'f_id': row['FSUPPLIERID'],
                'f_number': row['FNumber'],
                'f_used_org_id': row['FUseOrgId'],
                'f_used_org_name': row['FUseOrgId.fname'],
                'f_name': row['FName'],
                'f_short_name': row['FShortName'],
                'f_first_group': row['FGroup.fname'],
                'f_second_group': str(row['F.CK.FGroup.fname']) if row['F.CK.FGroup.fname'] else None,
                'f_audit_date': parse_k3_date(row['FAuditDate']),
                'f_document_status': row['FDocumentStatus'],
                'create_time': datetime.now(),
                'update_time': datetime.now()
                }


class AdjustmentInserter(BaseDBInserter):
    def get_model(self) -> Type:
        return AdjustmentK3

    def get_primary_keys(self) -> List[str]:
        return ["f_id","f_entry_id"]

    def convert_row(self, row: Any) -> Dict:
        # 统一数据转换逻辑
        return {"f_id": row["FID"],
                "f_entry_id": row["FEntity.FEntryID"],
                "f_bill_no": row["FBillNo"],
                "f_bill_type_id": row["FBILLTYPEID"],
                "f_date": row["FDATE"],
                "f_business_type": row["FBUSINESSTYPE"],
                "f_org_id": row["FACCTORGID.FNUMBER"],
                "f_org_name": row["FACCTORGNAME"],
                "f_sku": row["FMATERIALID.FNUMBER"],
                "f_product_name": row["FMATERIALNAME"],
                "f_product_model": row["FMATERIALMODEL"],
                "f_currency_name": row["FCURRENCYID.FNAME"],
                "f_adjustment_amount": row["FADJUSTMENTAMOUNT"],
                "f_adjustment_reason": row["FADJUSTMENTREASON"],
                "f_stock_name": row["FSTOCKID.FNAME"],
                "f_lot_number": row["FLOT.FNUMBER"],
                'create_time': datetime.now(),
                'update_time': datetime.now()
                }