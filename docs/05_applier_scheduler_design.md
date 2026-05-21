# 阶段 4 & 5 设计：浏览器自动投递代理 (Applier) 与定时任务 (Scheduler)

本设计文档详细定义了如何利用 `browser-use` AI 代理安全自主地操作浏览器自动填表，以及定时后台执行机制的设计。

---

## 1. 设计目标

*   **Applier**：以您的“本地浏览器 Session”启动 Puppeteer/Playwright 浏览器，自动寻找输入框、选择框，正确填入您的基本信息，并用大模型解答雇主定制问题。
*   **Safety Pause**：在最终提交前进行物理暂停，提供 Streamlit 前台确认，确保 100% 正确且账号无任何异常爬虫行为特征。
*   **Scheduler**：提供后台常驻运行器，静默调度 Scraping 与 Matcher 评估任务。

---

## 2. 浏览器自动申请代理设计 (`src/applier.py`)

为了应对极具挑战性的反机器人策略和复杂交互，我们使用 `browser-use` 作为核心框架。

### 2.1 本地 Chrome 浏览器 Profile 共享机制
为了完全避免账号被异地登录触发封禁，以及省去繁琐的 LinkedIn 登录验证，`src/applier.py` 在初始化浏览器时会直接读取您 Mac 上的 Chrome profile 目录。

```python
from browser_use import Browser, BrowserConfig

# Direct browser-use to share your real Chrome user session on macOS
config = BrowserConfig(
    chrome_instance_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    # Pass your local default profile data folder to inherit cookies and active logins
    user_data_dir="/Users/woohelps/Library/Application Support/Google/Chrome",
    headless=False,  # Must be visible (headful) for security and HITL review
    disable_security=True
)

browser = Browser(config=config)
```

### 2.2 核心 Agentic 流程
1. **启动**：加载微调后的简历 PDF 以及当前职位详情。
2. **定位与分析**：
   * 引导 AI 代理前往申请表单页面（例如 LinkedIn 职位的 "Easy Apply" 或公司自建的 Greenhouse 页面）。
   * 浏览器 Agent 查看 DOM 树并获取网页可视快照，大模型推导出具体的步骤（如 *"First click the 'Upload Resume' button"*）。
3. **表单填写**：
   * 自动上传已动态定制好的 PDF 简历。
   * 填充标准信息（First Name, Last Name, Email, Phone, LinkedIn URL 等）。
4. **雇主定制筛选题解答**：
   * 如果表单检测到类似 *"What is your expected salary?"*，Agent 会读取 `settings.yaml` 中的期望薪资进行作答。
   * 如果遇到类似 *"Describe a significant system architecture you designed"*，系统会唤醒**项目扩展知识库**中的 BeanFlow 或 Woohelps 深度细节描述，自动生成一段流畅、真实且针对当前岗位的 200 字英文描述。

---

## 3. 人机协同审核设计 (Human-in-the-Loop)

为了保障绝对安全，最终投递必须包含“确认步骤”：
1. `browser-use` 代理执行完全部页面的填写，当检测到页面出现「Submit Application」或「Submit」按钮时，强制拦截后续的 click 行为。
2. 控制台向 Streamlit 仪表盘发送事件，前台仪表盘弹出醒目提示，同时 Mac 系统终端会鸣笛报警。
3. **人工审核**：您在自动弹出的 Chrome 窗口中检查所有的表单项目，并可随意进行手动修改。
4. **继续/放弃**：
   * 在 Dashboard 上点击 **【确认投递 (Confirm Submit)】**，Agent 将执行点击提交并截屏保存，同时记录为 `applied` 状态。
   * 点击 **【取消投递 (Abort)】**，Agent 优雅退出，关闭浏览器，不执行真实提交，并将职位记录为 `skipped`。

---

## 4. 定时调度任务设计 (`src/schedule_runner.py`)

为了实现全天候静默收集机会，我们规划了调度器：

### 方案 1：Streamlit 页面后台线程调度
* 在 `app.py` 启动时，开启一个后台守护线程（Daemon Thread）。
* 使用 `apscheduler.schedulers.background`，每 6 小时轮询触发一次 `src/scraper.py` 以及 `src/matcher.py`。
* 结果实时更新至本地 SQLite / JSON。

### 方案 2：macOS Native `launchd` / `cron`
* 提供一件脚本，写入本地 `.plist`。
* 好处是无需开启终端，Mac 会在您开机运行期间自动完成抓取和打分，让本地控制台的启动近乎秒级。
* **安全限定**：静默定时任务**仅被允许**执行 Scraper 和 Matcher 进行初筛，绝对**禁止**静默执行 Applier 模块，所有的自动投递申请都必须由您在控制台上物理点击触发。

---

## 5. 阶段 5 & 6 验证方法

1. **温室环境填表验证**：
   在本地运行 `python src/applier.py --test`。引导浏览器 Agent 前往一个无真实投递提交的模拟求职表单（例如我们自建的一个包含各种复杂筛选字段的 HTML 页面），验证其能否成功上传简历、填充电话、并调用 GPT 解答自定义问答。
2. **协同挂起测试**：
   确认当 Agent 填到最后一个确认页时，程序是否妥善挂起，且是否能够完美接收到前台 Streamlit 或命令行发出的 `CONFIRM` / `ABORT` 指令完成最终周期。
