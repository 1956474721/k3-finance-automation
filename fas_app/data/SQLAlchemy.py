from sqlalchemy import create_engine, Column, Integer, BigInteger, String, Float, DateTime, Date,DECIMAL
from sqlalchemy.orm import sessionmaker,declarative_base
from urllib.parse import quote_plus

# 设置数据库url
password = "mk@2024@"
encoded_password = quote_plus(password)
DATABASE_URL = f"starrocks://data_analysis:{encoded_password}@120.25.101.1:9030/data_analysis"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class RevenueCostK3(Base):
    __tablename__ = 'fin_k3_revenue_cost_report'

    f_id = Column(BigInteger, primary_key=True, autoincrement=True)
    f_bill_no = Column(String(255))
    f_sku = Column(String(255))
    f_date = Column(Date)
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
    f_ori_tax_revenue = Column(Float)
    f_ori_revenue = Column(Float)
    f_book_revenue = Column(Float)
    f_ori_tax = Column(Float)
    f_to_cny_rate = Column(Float)
    f_cny_revenue = Column(Float)
    f_cny_cost = Column(Float)
    create_time = Column(DateTime)
    update_time = Column(DateTime)

class VoucherK3(Base):
    __tablename__ = 'fin_k3_voucher'

    f_id = Column(BigInteger, primary_key=True, autoincrement=True)
    f_date = Column(String(255), nullable=False)
    f_voucher_group_no = Column(String(255), nullable=False)
    f_year = Column(Integer)
    f_period = Column(Integer)
    f_explanation = Column(String(255))
    f_account_id = Column(BigInteger)
    f_account_name = Column(String(255))
    f_currency = Column(String(255))
    f_amount = Column(Float)
    f_debit = Column(Float)
    f_credit = Column(Float)
    f_account_book = Column(String(255))
    f_bill_source = Column(String(255))
    f_from_system = Column(String(255))
    create_time = Column(DateTime)
    update_time = Column(DateTime)

# 建表
Base.metadata.create_all(bind=engine, checkfirst=True)





