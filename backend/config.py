"""集中管理配置：从 .env 读取，读不到就用默认值。"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# 如果存在 backend/.env 就加载它（.env 不提交到 Git）
load_dotenv(BASE_DIR / ".env")

_raw_database_url = os.getenv("DATABASE_URL", "").strip()
if not _raw_database_url:
    _raw_database_url = f"sqlite:///{BASE_DIR / 'mistakes.db'}"
elif _raw_database_url.startswith("postgres://"):
    # Neon / Render 给的是 postgres://，SQLAlchemy + psycopg3 需要这个前缀
    _raw_database_url = "postgresql+psycopg://" + _raw_database_url[len("postgres://"):]
elif _raw_database_url.startswith("postgresql://"):
    _raw_database_url = "postgresql+psycopg://" + _raw_database_url[len("postgresql://"):]

DATABASE_URL = _raw_database_url

# 生产环境必须换成随机字符串；学习阶段有默认值也能跑
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me-before-deploy")

# 登录 token 有效期（分钟），默认 1 天
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

# 允许跨域访问的前端地址（Vite 默认 5173 端口）
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]
