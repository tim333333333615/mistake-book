"""FastAPI 应用入口。

启动方式（在 backend 目录下）：
    uvicorn main:app --reload --port 8000
打开 http://localhost:8000/docs 可以看到自动生成的接口文档。
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

import models  # noqa: F401  导入以确保建表前模型都已注册
from config import CORS_ORIGINS
from database import Base, engine
from routers import auth, mistakes


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时自动建表；表已存在则跳过
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="错题本 API",
    description="轻全栈「错题本」项目的后端接口",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(mistakes.router)


@app.get("/api/health", tags=["健康检查"])
def health():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")
