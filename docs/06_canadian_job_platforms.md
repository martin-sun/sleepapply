# 加拿大与萨斯喀彻温省求职平台调研报告

本报告系统梳理了适用于加拿大（全国远程）及萨斯卡通（本地）高级技术岗位求职的核心平台，分析了各平台的特点、技术栈偏向，以及通过 AI 自动投递代理（Applier）进行自动化对接的难易程度，为本项目的 **Scraper（爬虫）** 和 **Applier（自动申请）** 模块提供定位依据。

---

## 1. 全国及远程技术岗位平台（主力战场）

作为拥有 20+ 年经验的高级 Full Stack / Backend / AI-Native 工程师，**远程工作（Remote Canada）** 是获取优质技术岗位、匹配高水准薪资的首选渠道。

### 1.1 LinkedIn Jobs (领英加拿大) - ★★★★★ (首选推荐)
*   **平台定位**：全球最大的职场社交与招聘平台，加拿大中高端技术岗位的绝对核心。
*   **适用岗位**：Senior / Principal / Staff Full Stack, Backend Developer, AI Architect 等高阶岗位。
*   **AI 投递友好度**：**极高**。
    *   **Easy Apply（快捷申请）**：LinkedIn 提供的标准化内部表单。只需上传简历、填写极少数（通常 3-5 个）常见筛选题（如工作许可、工作年限）即可一键提交。这是我们 `browser-use` 代理的黄金试验场。
    *   **External Apply（外部申请）**：跳转到 Greenhouse、Lever 或 Workday 等页面。

### 1.2 Indeed Canada - ★★★★☆
*   **平台定位**：加拿大覆盖面最广、岗位数量最多的综合招聘引擎。
*   **适用岗位**：从初级到资深的各类技术与全栈岗位，支持极其强大的 "Remote" 筛选器。
*   **AI 投递友好度**：**高**。
    *   支持类似 Easy Apply 的 **Indeed Apply**。
    *   防爬虫拦截较多，抓取（Scraper）需要配合 Playwright 的 Stealth 插件。

### 1.3 Wellfound (AngelList Tech) - ★★★★☆
*   **平台定位**：专注于初创企业与科技公司的求职网站，加拿大本地及北美远程 Startup 的大本营。
*   **适用岗位**：高度偏向现代技术栈（如 FastAPI, SvelteKit, React, Node.js, LLMs）。极其适合匹配您在 **BeanFlow**（AI 金融平台）等自主创业和敏捷开发方面的核心背景。
*   **AI 投递友好度**：**中等**。其前端页面交互非常现代化，表单设计偏向非结构化，适合由 LLM 进行视觉定位交互。

### 1.4 We Work Remotely (WWR) & Remote OK - ★★★☆☆
*   **平台定位**：全球最大的一流远程工作垂直招聘站。
*   **适用岗位**：Remote-First 科技公司的核心高级开发岗位。
*   **AI 投递友好度**：**中等**。此类网站通常不设内置投递系统，而是直接作为一个职位看板，点击后 100% 跳转到企业官网或 Greenhouse/Lever 等招聘系统。

---

## 2. 萨斯喀彻温省及萨斯卡通本地求职平台（本地战场）

如果您考虑在萨斯卡通（Saskatoon）本地或者萨省内部寻找混合办公（Hybrid）/ 线下办公（On-site）的机会，以下是不可忽视的本地核心平台。

### 2.1 SaskJobs.ca (萨省官方求职网) - ★★★★★ (本地首选)
*   **平台定位**：由萨斯喀彻温省政府运行的官方招聘平台，是萨省本地企业发布岗位的最大集散地。
*   **适用岗位**：
    *   萨省本地的民营 IT 科技与外包公司岗位。
    *   萨省大型公共部门、皇冠企业（如 SaskTel 萨省电信, SaskPower 萨省电力, SaskEnergy 萨省燃气）以及萨斯喀彻温健康局（SHA）等机构的各类 IT / 软件系统工程师岗位。
*   **AI 投递友好度**：**高**。其页面布局非常传统，结构相对单一稳定，且防爬风控极弱，非常容易编写爬虫进行结构化检索。

### 2.2 企业官网直接抓取 (Greenhouse / Ashby / Workday / Lever)
*   **平台定位**：很多加拿大知名中大型企业（如 Shopify, Wealthsimple 等）直接使用三方 ATS 系统托管其求职表单。
*   **AI 投递友好度**：**极高**。由于 Greenhouse 和 Lever 的表单格式在全球高度标准化，我们只需为这几大主流 ATS 编写一次 `browser-use` 交互逻辑，就能自动匹配成百上千家企业的网申流程。

---

## 3. Scraper & Applier 第一阶段对接策略

结合调研结论与开发效率，我们制定以下抓取与投递对接路线：

```mermaid
flowchart TD
    %% 爬取策略
    subgraph Scrape_Strategy [1. Scraper 职位收集源]
        L_Scrape[LinkedIn Search API / Playwright]
        Sask_Scrape[SaskJobs.ca 结构化解析]
        Direct_Scrape[手动粘贴的单个 JD URL]
    end

    %% 标准化
    Scrape_Strategy --> DB[(标准化 JobRecord DB)]

    %% 投递策略
    DB --> LLM_Match{匹配度是否 >= 75% ?}
    LLM_Match -- 是 --> Applier_Strategy[2. Applier 投递阶段]

    subgraph Applier_Strategy [2. Applier 自动投递适配器]
        Easy_Apply_Adapter[适配器 A: LinkedIn Easy Apply - 极简高频]
        ATS_Adapter[适配器 B: Greenhouse / Lever 表单 - 标准稳定]
        Manual_Fallback[适配器 C: 复杂系统 - 调出浏览器人工填写辅助]
    end
```

### 3.1 爬虫模块优先集成：
1. **LinkedIn 爬虫**：优先支持抓取 LinkedIn 职位搜索结果中“Canada + Remote”和“Saskatoon”的岗位文本。
2. **SaskJobs 爬虫**：作为一个轻量级的 Saskatchewan 本地特色通道，爬取分类为 "Information Technology" 的所有本地岗位。

### 3.2 投递模块优先集成：
1. **LinkedIn Easy Apply 适配器**：利用 `browser-use` 实现 LinkedIn 快捷申请表单的完全闭环（免登 + 极速填表）。
2. **Greenhouse / Lever 适配器**：应对 80% 远程科技公司的网申表单。
