from sqlalchemy import Column, Integer, String, DateTime, BigInteger, Date,DECIMAL
from fas_app.dao.databases import Base

class RevenueCostK3(Base):
    __tablename__ = 'fin_k3_revenue_cost_report'

    f_bill_no = Column(String(255), primary_key=True)
    f_detail_no = Column(String(255), primary_key=True)
    f_sku = Column(String(255), primary_key=True)
    f_date = Column(Date, primary_key=True)
    f_bill_type = Column(String(255))
    f_period = Column(Integer)
    f_quarter = Column(Integer)
    f_customer_name = Column(String(255))
    f_currency_name = Column(String(255))
    f_sale_org = Column(String(255))
    f_salesperson = Column(String(255))
    f_product_name = Column(String(255))
    f_product_description = Column(String(255))
    f_price_unit = Column(String(255))
    f_price_quantity = Column(Integer)
    f_sku_category = Column(String(255))
    f_plat_order_no = Column(String(255))
    f_book_currency_name = Column(String(255))
    f_ori_tax_revenue = Column(DECIMAL(20, 8))
    f_ori_revenue = Column(DECIMAL(20, 8))
    f_book_revenue = Column(DECIMAL(20, 8))
    f_ori_tax = Column(DECIMAL(20, 8))
    f_to_cny_rate = Column(DECIMAL(20, 8))
    f_cny_revenue = Column(DECIMAL(20, 8))
    f_cny_cost = Column(DECIMAL(20, 8))
    create_time = Column(DateTime)
    update_time = Column(DateTime)

class VoucherK3(Base):
    __tablename__ = 'fin_k3_voucher'

    f_id = Column(BigInteger, primary_key=True)
    f_entry_id = Column(BigInteger, primary_key=True)
    f_date = Column(String(255),primary_key=True, nullable=False)
    f_voucher_group_no = Column(String(255), nullable=False)
    f_year = Column(Integer)
    f_period = Column(Integer)
    f_explanation = Column(String(255))
    f_account_id = Column(BigInteger)
    f_account_name = Column(String(255))
    f_currency = Column(String(255))
    f_amount = Column(DECIMAL(20, 8))
    f_debit = Column(DECIMAL(20, 8))
    f_credit = Column(DECIMAL(20, 8))
    f_account_book = Column(String(255))
    f_bill_source = Column(String(255))
    f_from_system = Column(String(255))
    create_time = Column(DateTime)
    update_time = Column(DateTime)

class BalanceAssetsK3(Base):
    __tablename__ = 'fin_k3_balance_assets'

    f_account_book = Column(String(255), primary_key=True)
    f_org = Column(String(255), primary_key=True)
    f_period = Column(String(255), primary_key=True, nullable=False)
    f_entry_id = Column(Integer, primary_key=True, nullable=False)
    f_account_currency = Column(String(255))
    f_account_name = Column(String(255))
    f_account_fullname = Column(String(255))
    f_flex_no = Column(BigInteger)
    f_flex_name = Column(String(255))
    f_currency = Column(String(255))
    f_end_balance_rmb = Column(DECIMAL(20, 8))
    f_end_balance_rmb1 = Column(DECIMAL(20, 8))
    f_end_balance_usd = Column(DECIMAL(20, 8))
    f_end_balance_usd1 = Column(DECIMAL(20, 8))
    create_time = Column(DateTime)
    update_time = Column(DateTime)

class SupplierK3(Base):
    __tablename__ = 'fin_k3_supplier'

    f_id = Column(BigInteger, primary_key=True)
    f_number = Column(String(255))
    f_used_org_id = Column(BigInteger)
    f_used_org_name = Column(String(255))
    f_name = Column(String(255))
    f_short_name = Column(String(255))
    f_first_group = Column(String(255))
    f_second_group = Column(String(255))
    f_audit_date = Column(DateTime)
    f_document_status = Column(String(255))
    create_time = Column(DateTime)
    update_time = Column(DateTime)

class AdjustmentK3(Base):
    __tablename__ = 'fin_k3_adjustment'

    f_id = Column(BigInteger, primary_key=True)
    f_entry_id = Column(BigInteger, primary_key=True)
    f_bill_no = Column(String(255))
    f_bill_type_id = Column(String(255))
    f_date = Column(String(255))
    f_business_type = Column(String(255))
    f_org_id = Column(String(255))
    f_org_name = Column(String(255))
    f_sku = Column(String(255))
    f_product_name = Column(String(255))
    f_product_model = Column(String(255))
    f_currency_name = Column(String(255))
    f_adjustment_amount = Column(DECIMAL(20, 8))
    f_adjustment_reason = Column(String(255))
    f_stock_name = Column(String(255))
    f_lot_number = Column(String(255))
    create_time = Column(DateTime)
    update_time = Column(DateTime)