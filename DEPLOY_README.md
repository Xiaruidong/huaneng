# 光伏气候效应模拟系统 · 交付部署包说明

> 版本：V2.0.0 ｜ 交付日期：2026-12 ｜ 本文档面向负责部署的开发人员

---

## 一、包内容

```
pv-climate-deploy/
├── 部署说明.md / DEPLOY_README.md   ← 本文件
├── DEPLOY_CHECKLIST.md              ← 详细部署清单（逐项勾选）
├── README.md                        ← 系统功能介绍
├── .env.example                     ← 环境变量模板（复制为 .env 使用）
│
├── package.json / vite.config.js / index.html
├── src/                             ← 前端源码（Vue 3 + Vite）
│
├── backend/                         ← Python 后端
│   ├── real_api.py                  ← EBM 计算服务（FastAPI，端口 8001）
│   ├── mysql_api.py                 ← 数据服务（Flask，端口 5000）
│   ├── physical_constants.py        ← 物理模型与常数
│   └── requirements.txt             ← Python 依赖（两个后端共用）
│
└── database/
    ├── schema.sql                   ← MySQL 表结构（10 张表）
    ├── init_database.py             ← 一键建库建表脚本
    └── config.json                  ← 数据服务参考配置
```

**注意**：包内不含 `node_modules/`（需 npm install）、不含 `.env`（密钥文件，绝不外发）、
不含预构建的 `dist/`（防止密钥随产物外泄，见下方安全警告）、不含本地测试数据。

> ⚠️ **安全警告（务必阅读）**：所有 `VITE_*` 环境变量（含 DeepSeek Key）会在
> `npm run build` 时**明文嵌入**前端 JS 产物，任何能访问前端页面的人均可提取。
> 内网/演示环境可接受；若面向公网，请改为后端代理转发 DeepSeek 请求
> （在 real_api.py 加一个转发接口，前端不持有 Key），再执行构建。

---

## 二、系统架构（一句话版）

前端（Vue 3 静态站点）+ EBM 计算服务（FastAPI:8001，可选）+ 数据服务（Flask:5000，可选，需 MySQL）。
**两个后端都是可选的**——不部署时前端自动回退内置解析模型和浏览器本地存储，功能完整可用；
部署后端可获得精确数值积分计算与 MySQL 持久化。

---

## 三、快速部署（三种模式任选）

### 模式 A：最小化（仅前端，10 分钟）

1. 构建前端：`cp .env.example .env`（按需填写）→ `npm install && npm run build`，产物在 `dist/`；
2. 把 `dist/` 目录发布到任意静态服务器（Nginx / IIS / Vercel / OSS 均可）；
3. Nginx 需加 SPA 回退：`location / { try_files $uri $uri/ /index.html; }`；
4. 若部署在域名根路径，需改 `vite.config.js` 的 `base`（当前为 `/pv-climate-simulation-/`）后重新构建：
   `npm install && npm run build`。

### 模式 B：标准（前端 + 计算服务）

1. 按模式 A 部署前端；
2. 服务器安装 Python 3.9+，`pip install -r backend/requirements.txt`；
3. 启动计算服务：`cd backend && python real_api.py`（监听 0.0.0.0:8001）；
4. 验证：`curl http://<服务器>:8001/` 返回 JSON；
5. 前端 `.env` 设 `VITE_EBM_API=http://<服务器>:8001`，重新构建前端。

### 模式 C：完整（+ MySQL 持久化）

1. 按模式 B 部署；
2. 安装 MySQL 8，建库授权：
   ```sql
   CREATE DATABASE pv_climate_simulation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'pvuser'@'%' IDENTIFIED BY '<强密码>';
   GRANT ALL ON pv_climate_simulation.* TO 'pvuser'@'%';
   ```
3. 初始化表：`python database/init_database.py`（10 张表自动创建）；
4. 配置数据服务环境变量后启动：
   ```bash
   export DB_HOST=localhost DB_USER=pvuser DB_PASSWORD=<密码>
   export DB_API_CORS_ORIGINS=https://<前端域名>   # 生产必须收敛，勿用 *
   cd backend && python mysql_api.py               # 监听 0.0.0.0:5000
   ```
5. 前端 `.env` 设 `VITE_DB_API=http://<服务器>:5000`，重新构建；
6. 验证：`curl http://<服务器>:5000/api/health` 返回 success；前端历史页数据来源显示「MySQL数据库」。

### 推荐：Nginx 同域反代（免 CORS，只暴露 80/443）

```nginx
location /ebm/  { proxy_pass http://127.0.0.1:8001/; }
location /dbapi/ { proxy_pass http://127.0.0.1:5000/; }
```
对应 `.env`：`VITE_EBM_API=https://<域名>/ebm`、`VITE_DB_API=https://<域名>/dbapi`。

---

## 四、环境变量速查

| 变量 | 层 | 默认 | 说明 |
|---|---|---|---|
| `VITE_DEEPSEEK_API_KEY` | 前端(构建时) | 空 | DeepSeek Key；留空则 AI 报告走本地标准化模板兜底 |
| `VITE_EBM_API` | 前端(构建时) | http://localhost:8001 | 计算服务地址 |
| `VITE_DB_API` | 前端(构建时) | http://localhost:5000 | 数据服务地址 |
| `DB_HOST/PORT/USER/PASSWORD/NAME` | 数据服务(运行时) | localhost/root/空/pv_climate_simulation | MySQL 连接 |
| `DB_API_CORS_ORIGINS` | 数据服务(运行时) | * | 允许的前端来源，逗号分隔 |
| `DB_API_DEBUG` / `DB_API_PORT` | 数据服务(运行时) | 0 / 5000 | 调试开关（生产保持 0）/端口 |

**关键区别**：`VITE_*` 是构建时注入的，改动后必须重新 `npm run build`；`DB_*` 是运行时读取，重启 `mysql_api.py` 生效。

---

## 五、上线检查（摘自 DEPLOY_CHECKLIST.md，完整版见该文件）

- [ ] `.env` 未被提交/外发（只有 `.env.example`）
- [ ] `DB_API_CORS_ORIGINS` 已收敛为前端实际域名
- [ ] MySQL 3306 未暴露公网，使用专用账号（非 root）
- [ ] 数据服务 debug 关闭（默认已关）
- [ ] 冒烟：改参数→计算→模拟→AI报告→历史入库→导出 全流程通过
- [ ] 冒烟：停掉两个后端，页面仍可正常使用（回退逻辑）

---

## 六、常见问题

| 现象 | 处理 |
|---|---|
| 页面空白 | `base` 路径与部署路径不符，改 vite.config.js 后重建 |
| 数据来源显示「本地存储」 | 数据服务不可达或 CORS 拦截，查 5000 端口与 CORS 配置 |
| 计算来源显示「内置解析求解」 | 计算服务不可达，查 8001 端口与 VITE_EBM_API |
| AI 报告「Key 无效」 | .env 未配或前端未重新构建 |
| MySQL 认证失败 | MySQL 8 需 cryptography 包（requirements 已含），核对 DB_* 变量 |
| npm install 后图表报错 | 确认 echarts / element-plus 已在 package.json（本包已含） |

技术联系：原开发团队（En-Cn 项目组）
