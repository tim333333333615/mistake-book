# 错题本（Mistake Book）

面向大学生的轻量错题记录 Web 应用：记录题目、错误答案、正确答案、知识点和标签，支持搜索、筛选和复习。

- 在线演示：<https://mistake-book-production.up.railway.app>
- 代码仓库：<https://github.com/tim333333333615/mistake-book>

## 功能

- 邮箱注册 / 登录（JWT，密码 PBKDF2 哈希）
- 错题增删改查（数据按用户隔离）
- 关键词搜索：科目、题目、知识点、标签
- 筛选：科目、星期几、日期范围，快捷「今天 / 昨天 / 最近 7 天」
- 移动端适配
- 响应式界面，深色适配由系统决定

## 技术栈

| 层 | 技术 |
| --- | --- |
| 前端 | Vue 3 + Vite + Vue Router |
| 后端 | FastAPI + SQLAlchemy 2 + Pydantic v2 |
| 数据库 | PostgreSQL（线上 Neon）／ SQLite（本地默认） |
| 部署 | Railway 单服务，后端同时托管前端静态文件 |
| 版本管理 | Git + GitHub |

## 截图

![错题列表](docs/screenshots/desktop-list.png)

![登录页](docs/screenshots/login.png)

## 目录结构

```
mistake-book/
├── backend/                 # FastAPI 后端
│   ├── main.py              # 入口：CORS、路由、SPA 托管
│   ├── config.py            # 环境变量读取
│   ├── database.py          # 数据库连接
│   ├── models.py            # users / mistakes 表
│   ├── schemas.py           # 请求响应模型
│   ├── security.py          # 密码哈希 + JWT
│   ├── deps.py              # 当前登录用户依赖
│   ├── routers/             # auth、mistakes 路由
│   ├── static/              # 前端构建产物（由构建脚本生成）
│   └── requirements.txt
├── frontend/                # Vue 3 前端
│   ├── src/
│   │   ├── lib/api.js       # 请求封装
│   │   ├── services/        # 接口层
│   │   ├── composables/     # 登录态、列表状态
│   │   ├── views/           # 登录、列表、表单
│   │   └── router/
│   └── vercel.json
├── build-frontend.ps1       # 一键打包前端并放到 backend/static
└── 任务清单.md               # 开发过程记录
```

## 本地开发

**后端**（在 `backend` 目录）：

```bash
pip install -r requirements.txt
copy .env.example .env      # 修改 SECRET_KEY
uvicorn main:app --reload --port 8000
```

**前端**（在 `frontend` 目录）：

```bash
npm install
npm run dev
```

前端默认请求 `http://localhost:8000`，在 `frontend/.env.local` 中配置：

```env
VITE_API_BASE_URL=http://localhost:8000
```

## 修改前端后重新发布

线上前端由后端托管，所以改完前端需要重新打包：

```powershell
.\build-frontend.ps1
git add .
git commit -m "feat: xxx"
git push
```

脚本会自动构建 `dist` 并复制到 `backend/static`，Railway 检测到 push 后自动重新部署。

## 部署

1. **数据库**：Neon 创建 PostgreSQL 项目，复制直连连接串（`postgresql://...?sslmode=require`）。
2. **后端**：Railway 从 GitHub 仓库部署，Root Directory 设为 `backend`，Start Command 设为：
   ```
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```
3. **环境变量**（Railway Variables）：
   - `SECRET_KEY`：随机字符串
   - `DATABASE_URL`：Neon 连接串
   - `CORS_ORIGINS`：需要跨域时填写（同源部署可留空）
4. 启动后访问 `https://<服务名>.up.railway.app/api/health` 验证。

## API 一览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/register` | 注册 |
| POST | `/api/auth/login` | 登录（表单格式） |
| GET | `/api/auth/me` | 当前用户 |
| GET | `/api/mistakes` | 列表，支持 `subject`、`keyword`、`weekday`、`day`、`start`、`end` |
| POST | `/api/mistakes` | 新增 |
| GET/PUT/DELETE | `/api/mistakes/{id}` | 单条 / 修改 / 删除 |

完整文档见部署地址的 `/docs`。

## 已知限制

- 登录接口没有限流，仅适合学习/演示；
- 线上为单服务部署，前端改动需要重新打包；
- Railway 免费实例冷启动时首次访问较慢；
- 日期筛选按北京时间（UTC+8）计算。
