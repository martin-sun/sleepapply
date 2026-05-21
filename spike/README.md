# LinkedIn & Indeed 投递与抓取可行性探究项目 (Spike)

本目录为独立、可执行的探究性项目（PoC），旨在测试与验证加拿大/远程主流求职平台（LinkedIn, Indeed）的数据抓取连通性、API 聚合方案，以及基于 `browser-use` 框架的自动化表单填写可行性。

---

## 1. 探究脚本概览

| 脚本文件 | 验证目的 | 主要技术/核心端点 |
|---|---|---|
| `spike/02_adzuna_api.py` | 验证通过免费合规的 Adzuna API 获取加拿大本地/远程职位，评估 Indeed 聚合数据质量。 | `httpx` 调用 Adzuna Jobs API |
| `spike/03_jooble_api.py` | 验证通过 Jooble 免费 API 抓取加拿大技术职位的覆盖度与时效性。 | `httpx` 调用 Jooble REST API |
| `spike/05_browser_use_linkedin_easy_apply.py` | 验证 `browser-use` 能否成功驾驭真实 LinkedIn Easy Apply，且测试人机协同（HITL）是否能物理拦截 Submit 按钮。 | `browser-use` + 真实 LinkedIn 页面 |

---

## 2. 免费 API 注册指南

若要运行 API 验证脚本（`02_adzuna_api.py` 和 `03_jooble_api.py`），您需要先注册并获取免费的 API 凭证：

### A. Adzuna Canada API 注册
1. 访问注册地址：[Adzuna Developer Portal](https://developer.adzuna.com/)
2. 创建免费开发者账户。
3. 进入 Dashboard 创建新 App，获取 `App ID` 与 `App Key`。
4. 将它们写入您的本地 `.env` 文件：
   ```bash
   ADZUNA_APP_ID="your_app_id"
   ADZUNA_APP_KEY="your_app_key"
   ```

### B. Jooble API 注册
1. 访问注册地址：[Jooble API About](https://jooble.org/api/about)
2. 申请免费 API Key（或根据提示发送邮件申请）。
3. 获得 Key 后将其写入您的本地 `.env` 文件：
   ```bash
   JOOBLE_API_KEY="your_api_key"
   ```

---

## 3. 运行前重要避坑指南 (必看)

> [!CAUTION]
> **本地 Chrome 浏览器冲突锁定问题**：
> - 运行 `04` 和 `05` 脚本时，`browser-use` 会强行连接并加载您的本地 Chrome Profile 目录（`/Users/woohelps/Library/Application Support/Google/Chrome`）。
> - **在启动脚本之前，您必须完全关闭 Mac 上的所有 Google Chrome 窗口**。
> - 如果 Chrome 实例仍在运行，它将对 Profile 文件加锁，导致 Python 脚本抛出 `sqlite3.OperationalError: database is locked` 或 Playwright 初始化超时崩溃。
