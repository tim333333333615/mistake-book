# 错题本 · 后端（FastAPI）

「轻全栈」错题本项目的后端部分：提供注册、登录、错题增删改查接口。
数据库默认用 SQLite，零配置即可运行；后续可一键切换到 PostgreSQL。

## 技术栈

- Python 3.11+
- FastAPI + Uvicorn
- SQLAlchemy 2.x（ORM）
- Pydantic v2（请求/响应校验）
- SQLite（默认）/ PostgreSQL（可选）
- JWT 登录（python-jose）

## 目录结构

```
backend/
├── main.py           # 应用入口：创建 app、CORS、注册路由、自动建表
├── config.py         # 读取 .env 配置
├── database.py       # 数据库连接与会话
├── models.py         # 数据表：users、mistakes
├── schemas.py        # 请求 / 响应模型
├── security.py       # 密码哈希、JWT 签发与校验
├── deps.py           # 依赖：从 token 取当前用户
├── routers/
│   ├── auth.py       # /api/auth/register、/login、/me
│   └── mistakes.py   # /api/mistakes 增删改查
├── requirements.txt
├── .env.example      # 环境变量模板
└── mistakes.db       # 运行后自动生成（不提交 Git）
```

## 快速开始（Windows）

在 `backend` 目录下打开终端（PyCharm 底部 Terminal 即可），直接使用系统 Python：

```bash
python --version            # 需要 3.11 及以上
pip install -r requirements.txt

copy .env.example .env
# 编辑 .env，把 SECRET_KEY 改成随机字符串

uvicorn main:app --reload --port 8000
```

> 本项目依赖直接装在系统 Python 里，不使用虚拟环境；如果以后想隔离，再改用 venv 即可。

启动后：

- 健康检查：<http://localhost:8000/api/health> → `{"status":"ok"}`
- 接口文档：<http://localhost:8000/docs>

## 接口一览

| 方法 | 路径 | 说明 | 需要登录 |
| --- | --- | --- | --- |
| POST | `/api/auth/register` | 注册（JSON：email、password） | 否 |
| POST | `/api/auth/login` | 登录（表单：username=邮箱、password） | 否 |
| GET | `/api/auth/me` | 当前用户信息 | 是 |
| GET | `/api/mistakes` | 错题列表，支持 `?subject=&keyword=&weekday=&day=&start=&end=` | 是 |
| POST | `/api/mistakes` | 新增错题 | 是 |
| GET | `/api/mistakes/{id}` | 单条错题 | 是 |
| PUT | `/api/mistakes/{id}` | 修改（只传要改的字段） | 是 |
| DELETE | `/api/mistakes/{id}` | 删除 | 是 |

在 `/docs` 里可以完成全部操作：先 `POST /api/auth/register` 注册，
再点右上角 Authorize 输入邮箱密码（登录接口自动换 token），然后测试错题接口。

## 和前端联调

前端（Vue）默认跑在 `http://localhost:5173`。前端在 `.env.local` 里配置：

```
VITE_API_BASE_URL=http://localhost:8000
```

后端已经允许该地址跨域（见 `.env` 的 `CORS_ORIGINS`）。
部署上线后，把线上前端域名加入 `CORS_ORIGINS`。

登录后保存 token（例如 `localStorage`），之后每个请求带上：

```
Authorization: Bearer <token>
```

## 换成 PostgreSQL

1. 安装驱动：`pip install "psycopg[binary]"`
2. 在 `.env` 中设置：

```
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/mistakes
```

表结构会在启动时自动创建（学习阶段够用；正式项目建议用 Alembic 管理迁移）。

## 常见问题

- **端口被占用**：改用 `--port 8001`，同时修改前端 `VITE_API_BASE_URL`。
- **前端请求被 CORS 拦截**：检查 `.env` 里的 `CORS_ORIGINS` 是否包含前端地址，改完重启服务。
- **token 失效**：默认有效期 1 天，重新登录即可；前端收到 401 时应跳回登录页。
- **想清空数据**：停掉服务，删除 `mistakes.db`，重启后自动重建空表。
