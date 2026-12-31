# 部署 Checklist（光伏气候效应模拟系统 V2.0）

> 按顺序逐项执行并勾选。分「前端」「计算服务」「数据库」三部分，支持最小化部署（仅前端）与完整部署（前端 + 双后端 + MySQL）。

---

## 〇、部署模式选择

| 模式 | 组成 | 功能范围 |
|---|---|---|
| **最小化** | 仅前端静态文件 | 本地解析模型计算、localStorage 存储、本地标准化 AI 报告（无大模型） |
| **标准** | 前端 + EBM 计算服务 | 上表全部 + 后端精确计算（Euler 数值积分） |
| **完整** | 前端 + 双后端 + MySQL | 上表全部 + MySQL 持久化 + 大模型在线报告 |

前端对后端不可用有完整回退逻辑（3 秒超时快速失败），最小化部署也可正常运行。

---

## 一、前端（必须）

- [ ] 1.1 配置环境变量：`cp .env.example .env`，填写：
  - `VITE_DEEPSEEK_API_KEY`（可选，AI 报告；留空走本地模板兜底）
  - `VITE_EBM_API` / `VITE_DB_API`（生产填服务器地址，如 `https://api.example.com`）
- [ ] 1.2 检查子路径：`vite.config.js` 中 `base: '/pv-climate-simulation-/'`。
  部署在域名根路径时改为 `'/'`；部署在子路径时与服务器路径一致
- [ ] 1.3 构建：`npm install && npm run build`，产物在 `dist/`
- [ ] 1.4 部署 `dist/` 到 Web 服务器（Nginx / Vercel / GitHub Pages 均可）
- [ ] 1.5 Nginx 参考（SPA 历史路由回退）：
  ```nginx
  location / { try_files $uri $uri/ /index.html; }
  ```
- [ ] 1.6 浏览器访问验证：页面可打开、参数面板正常、点「运行计算」有结果

## 二、EBM 计算服务（标准/完整部署）

- [ ] 2.1 安装依赖：`pip install -r backend/requirements.txt`
- [ ] 2.2 启动：`cd backend && python real_api.py`（默认 0.0.0.0:8001）
- [ ] 2.3 健康检查：`curl http://<服务器>:8001/` 返回服务信息 JSON
- [ ] 2.4 防火墙放行 8001（或通过 Nginx 反代，见 4.1）
- [ ] 2.5 生产建议：用 supervisor / systemd / nssm 托管进程，勿裸跑

## 三、数据库（完整部署）

- [ ] 3.1 安装 MySQL 8.x，初始化 root 强密码
- [ ] 3.2 创建专用账号（勿用 root）：
  ```sql
  CREATE DATABASE pv_climate_simulation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
  CREATE USER 'pvuser'@'%' IDENTIFIED BY '<强密码>';
  GRANT ALL ON pv_climate_simulation.* TO 'pvuser'@'%';
  ```
- [ ] 3.3 初始化表结构：`python database/init_database.py`（或直接导入 `database/schema.sql`，10 张表）
- [ ] 3.4 配置数据服务环境变量（`.env` 或进程环境）：
  `DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME / DB_API_CORS_ORIGINS`
  —— 生产 `DB_API_CORS_ORIGINS` 务必改为前端实际域名，勿留 `*`
- [ ] 3.5 启动数据服务：`cd backend && python mysql_api.py`（默认 0.0.0.0:5000）
- [ ] 3.6 健康检查：`curl http://<服务器>:5000/api/health` 返回 `{"success": true, ...}`
- [ ] 3.7 前端历史页确认数据来源显示「MySQL数据库」（而非「本地存储」）

## 四、Nginx 反代（生产推荐）

- [ ] 4.1 把两个后端收到同一域名下，前端只需配一个 `VITE_*_API`：
  ```nginx
  location /ebm/  { proxy_pass http://127.0.0.1:8001/; }
  location /dbapi/ { proxy_pass http://127.0.0.1:5000/; }
  ```
  对应 `.env`：`VITE_EBM_API=https://example.com/ebm`、`VITE_DB_API=https://example.com/dbapi`
- [ ] 4.2 优点：前端与 API 同域，天然免 CORS；只暴露 80/443

## 五、上线前安全检查

- [ ] 5.1 `.env` 未被提交（`git status` 不应出现 `.env`）
- [ ] 5.2 `DB_API_CORS_ORIGINS` 已收敛为实际域名
- [ ] 5.3 MySQL 仅监听内网 / 未对公网暴露 3306
- [ ] 5.4 `mysql_api.py` 的 debug 已关闭（`app.run(debug=False)`，见文件末尾）
- [ ] 5.5 DeepSeek Key 仅存在于服务器 `.env`，未出现在代码或日志中

## 六、验收冒烟（上线后跑一遍）

1. 仪表板改参数 → 运行计算 → 指标面板刷新
2. 模拟页点「开始模拟」→ 进度动画 → 引擎/四线图/报告三区块展示
3. AI 报告：有 Key 时生成大模型版；无 Key 时生成本地标准化版
4. 历史页：新增记录出现、刷新不丢（MySQL 在线时）、导出 JSON/CSV 正常
5. 断开后端两个服务再跑一遍：页面仍可用（回退本地模型与本地存储）

---

## 附：常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 页面空白 | `base` 路径与部署路径不符 | 改 `vite.config.js` 的 `base` 重新构建 |
| 数据来源显示「本地存储」 | 数据服务不可达 / CORS 拦截 | 检查 5000 端口与 `DB_API_CORS_ORIGINS` |
| 计算来源显示「内置解析求解」 | 计算服务不可达 | 检查 8001 端口与 `VITE_EBM_API` |
| AI 报告提示 Key 无效 | `.env` 未配或服务未重启 | 填 Key 后重新构建部署 |
| MySQL 连接失败 | 凭据/端口/认证插件 | 核对 `DB_*` 环境变量；MySQL 8 需 `cryptography` 包 |
