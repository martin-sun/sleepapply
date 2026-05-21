# AI Auto Job Hunter - 项目概览与系统架构设计

本项目旨在构建一个完全自主、智能、且本地化运行的 AI 自动求职工具套件（AI Auto Job Hunter）。该套件不仅可以自动化寻找工作，还能根据不同的职位要求（JD）高度定制您的简历重点，并利用最新的 Agent 浏览器技术安全地辅助您完成投递。

---

## 1. 系统核心设计理念

与市面上盲目群发的通用自动投递机器人不同，本系统的设计遵循以下三大原则：
1. **精准微调（True Tailoring）**：在**绝对真实**的前提下，智能调整您的项目亮点与措辞顺序，最大化匹配目标 JD 的关键词和技术栈。
2. **动态表单推理（Dynamic Form Reasoning）**：通过建立本地的项目知识库，LLM 能够自主推理并生成高度针对性的开放式筛选题答案。
3. **账户绝对安全（Account-Safe Execution）**：
   * **复用本地 Chrome 浏览器 Session**：使用您本人的真实浏览器 profile，免去自动登录墙和高频验证码难题。
   * **人机协同确认机制（Human-in-the-Loop）**：在最终提交申请前必须暂停并由您手动审核，确保 100% 投递质量并完美规避平台的防机器人封号算法。

---

## 2. 系统全局架构图

系统采用管道式（Pipeline）的解耦架构设计，通过一个精致的本地 **Streamlit** 控制台进行统一的调度和可视化管理。

```mermaid
flowchart TB
    %% 输入层
    subgraph Input_Layer [1. 输入与项目知识库]
        Resume[martin-sun-resume.pdf]
        Projects[Extended Projects KB JSON]
        Configs[settings.yaml 配置项]
    end

    %% 解析层
    subgraph Parser_Module [2. 简历结构化解析]
        P_Engine[LLM PDF Parser]
        Profile_JSON[Structured profile.json]
    end

    %% 爬取与打分
    subgraph Scraper_Matcher [2. 职位爬取与智能匹配]
        S_APIs[Playwright / APIs 职位收集]
        Raw_Jobs[(SQLite 职位数据库)]
        LLM_Score[LLM 精准评分与过滤]
        Filtered_Jobs[匹配度高岗位列表]
    end

    %% 动态定制
    subgraph Tailor_Module [3. 简历 HTML-to-PDF 定制]
        Jinja_Template[Jinja2 HTML 简历模板]
        LLM_Tweak[LLM 简历 bullet 微调]
        WeasyPrint[WeasyPrint 打印 PDF]
        Tailored_PDFs[定制化 PDF 简历库]
    end

    subgraph Applier_Scheduler [4 & 5. 自动申请与定时任务]
        BU_Agent[browser-use 浏览器 Agent]
        Local_Chrome[本地 Chrome Profile]
        HITL_Pause[人机协同审核暂停界面]
        Submission[最终申请提交]
    end

    %% 业务关联
    Resume --> P_Engine --> Profile_JSON
    Projects & Configs --> Profile_JSON
    
    S_APIs --> Raw_Jobs
    Raw_Jobs & Profile_JSON --> LLM_Score --> Filtered_Jobs
    
    Filtered_Jobs & Profile_JSON & Jinja_Template --> LLM_Tweak --> WeasyPrint --> Tailored_PDFs
    
    Tailored_PDFs & Filtered_Jobs & Profile_JSON --> BU_Agent
    Local_Chrome --> BU_Agent
    BU_Agent --> HITL_Pause --> Submission
```

---

## 3. 项目开发流程阶段划分

项目规划为以下五个迭代开发阶段：
* **第一阶段：解析器与基础配置 (Parser)**：完成简历的 PDF 解析与结构化 JSON 输出，建立初始扩展项目知识库。
* **第二阶段：职位探索与打分引擎 (Scraper & Matcher)**：支持从目标 URL 或搜索条件抓取 JD，利用 LLM 进行匹配度打分（0-100%）、优劣分析和红线警示。
* **第三阶段：简历定制与 PDF 生成 (Tailor)**：设计精美的 HTML/CSS 简历打印模板，由 LLM 完成无缝的 bullet 微调，使用 WeasyPrint 静态编译为高清 PDF。
* **第四阶段：browser-use 浏览器自动申请代理 (Applier)**：配置 `browser-use` 代理，实现表单智能填写、自动简历上传和人机交互暂停。
* **第五阶段：Streamlit 综合控制台与定时调度 (UI & Scheduler)**：搭建本地 Web GUI 并集成后台定时运行器，实现全面的本地可视化闭环管理。

---

## 4. 相关文档目录索引

* 阶段 1：[02_parser_design.md](file:///Users/woohelps/expoprojects/Find-Job/docs/02_parser_design.md) - **简历结构化解析设计**
* 阶段 2：[03_scraper_matcher_design.md](file:///Users/woohelps/expoprojects/Find-Job/docs/03_scraper_matcher_design.md) - **职位探索与智能评分设计**
* 阶段 3：[04_tailor_design.md](file:///Users/woohelps/expoprojects/Find-Job/docs/04_tailor_design.md) - **简历定制与 PDF 打印编译设计**
* 阶段 4 & 5：[05_applier_scheduler_design.md](file:///Users/woohelps/expoprojects/Find-Job/docs/05_applier_scheduler_design.md) - **自动投递与定时任务设计**
* 调研报告：[06_canadian_job_platforms.md](file:///Users/woohelps/expoprojects/Find-Job/docs/06_canadian_job_platforms.md) - **加拿大与萨省求职平台调研报告**
* 全局规范：[project_guidelines.md](file:///Users/woohelps/expoprojects/Find-Job/docs/project_guidelines.md) - **项目命名、依赖、代码与双语规范**
