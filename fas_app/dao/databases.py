from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.ext.declarative import DeclarativeMeta
from fas_app.config.settings import DATABASES

engines = {}
session_factories = {}

for db_name, config in DATABASES.items():
    print(config['url'])
    engine = create_engine(config['url'])
    engines[db_name] = engine
    session_factories[db_name] = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base: DeclarativeMeta = declarative_base()


def get_db(db_name: str):
    SessionLocal = session_factories.get(db_name)
    if not SessionLocal:
        raise ValueError(f"{db_name} 数据库未配置")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
