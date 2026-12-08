"""数据库连接与会话管理。

默认使用 SQLite（backend/mistakes.db），零配置即可运行。
想换成 PostgreSQL 时，只要把 .env 里的 DATABASE_URL 改成
postgresql+psycopg://user:password@localhost:5432/mistakes 即可。
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config import DATABASE_URL

# SQLite 在多线程下需要关闭 check_same_thread
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI 依赖：每个请求拿一个数据库会话，用完关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
