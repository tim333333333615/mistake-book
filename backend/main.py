"""FastAPI 应用入口。

启动方式（在 backend 目录下）：
    uvicorn main:app --reload --port 8000
打开 http://localhost:8000/docs 可以看到自动生成的接口文档。
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

import models  # noqa: F401  导入以确保建表前模型都已注册
from config import CORS_ORIGINS
from database import Base, engine
from routers import auth, mistakes

# 如果打包了前端（backend/static），就由后端直接提供页面
STATIC_DIR = Path(__file__).resolve().parent / "static"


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

# 压缩 JSON 和前端静态资源，减少跨国传输体积
app.add_middleware(GZipMiddleware, minimum_size=500)


@app.middleware("http")
async def static_cache_headers(request: Request, call_next):
    response = await call_next(request)
    # 构建产物文件名带哈希，可以长期缓存
    if request.url.path.startswith("/assets/"):
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    return response

app.include_router(auth.router)
app.include_router(mistakes.router)


@app.get("/api/health", tags=["健康检查"])
def health():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root():
    if STATIC_DIR.is_dir():
        return FileResponse(STATIC_DIR / "index.html")
    return RedirectResponse(url="/docs")


if STATIC_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        candidate = (STATIC_DIR / full_path).resolve()
        if candidate.is_file() and STATIC_DIR.resolve() in candidate.parents:
            return FileResponse(candidate)
        # 其余路径一律回退到 index.html，交给 Vue Router 处理
        return FileResponse(STATIC_DIR / "index.html")

