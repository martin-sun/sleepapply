# 阶段 2 设计：职位爬虫 (Scraper) 与智能打分引擎 (Matcher)

本设计文档详细定义了系统如何自动抓取并多维度打分筛选职位的运行机制。

---

## 1. 设计目标

*   **Scraper**：支持输入特定职位链接进行单点抓取，或输入过滤关键字批量抓取 LinkedIn、Indeed 等平台的招聘信息，并在本地建立标准化数据库。
*   **Matcher**：通过 LLM 的常识和语义分析，将您的 Profile 与职位描述（JD）进行对比，生成 0-100 的匹配分数，并指出具体的优缺点与“红线警告”。

---

## 2. 职位爬虫设计 (`src/scraper.py`)

### 2.1 核心机制
*   基于 **Playwright** 进行页面抓取。
*   启用 **Stealth 隐身模式** 避免基础云盾（Cloudflare、Datadome）的频繁拦截。
*   支持单点入库：提供一键指令 `python src/scraper.py --url <job_url>`，直接解析单个职位的完整信息并存入数据库。

### 2.2 抓取的标准化职位 Schema (Job Record)
```python
from typing import Optional
from pydantic import BaseModel, Field

class JobRecord(BaseModel):
    job_id: str                          # Globally unique ID (hash of URL or board ID)
    title: str
    company: str
    location: str
    description_raw: str                 # Original unprocessed description text
    application_link: str
    salary_range: Optional[str] = None
    platform: str                        # linkedin, indeed, direct_url
    scraped_at: str                      # ISO timestamp
    status: str = "scraped"              # scraped, matched, tailored, applied, skipped
```

---

## 3. 智能打分引擎设计 (`src/matcher.py`)

### 3.1 智能匹配模型工作流
打分引擎读取 `config/profile.json` 以及抓取到的 `JobRecord`，运行深度 LLM 分析。

```mermaid
graph TD
    Profile[profile.json] & Job[JobRecord] --> LLM_Prompt[Matcher System Prompt]
    LLM_Prompt --> LLM_Process[LLM Reasoning & Keyword Parsing]
    LLM_Process --> Match_Result[MatchAnalysis Pydantic Output]
```

### 3.2 打分打点规范 (MatchAnalysis Output Schema)
```python
from typing import List
from pydantic import BaseModel, Field

class MatchAnalysis(BaseModel):
    fit_score: int = Field(description="A score between 0 and 100 representing job fit")
    pros: List[str] = Field(description="Candidate's strengths that directly match the JD")
    cons: List[str] = Field(description="Gaps, missing technologies, or lack of specific domains")
    red_flags: List[str] = Field(description="Mismatches like required on-site, low salary, or legacy tech stacks")
    is_qualified: bool = Field(description="True if score >= 75 and no severe red flags are present")
    summary: str = Field(description="A concise 2-sentence summary explaining the grade")
```

### 3.3 LLM 核心 Prompt 设计
为了确保极高的精准性，Prompt 要求大模型：
1. **严格审查年限与角色层级**：分析是否需要资深（Senior/Principal/Staff）还是初级工程师。由于您拥有 20+ 年经验，系统必须重点评估项目领导力、架构设计以及是否有管理/技术领袖诉求。
2. **技术栈重合度计算**：明确归类强重合（如 FastAPI, Python, React, Svelte）与弱重合，不因为某个小库没学过而直接扣分，注重底层计算科学架构的匹配。
3. **地理和薪酬匹配校验**：判定是否强行要求某市的 Hybrid/On-site，如果与您的偏好冲突，强制判定为严重的 `red_flag`。

---

## 4. 阶段 2 & 3 验证方法

1. **测试命令行抓取**：
   ```bash
   python src/scraper.py --url "https://www.linkedin.com/jobs/view/..."
   ```
   检查 `data/jobs/jobs.json` 中是否准确沉淀了职位的原始文本。
2. **打分准确度校验**：
   运行 `python src/matcher.py`，传入刚刚抓取的 Job 记录。观察打印的 MatchAnalysis JSON 是否符合您的客观预期（例如，投递 Python 资深全栈岗位是否获得高分，而要求传统 Java On-site 的岗位是否被判定为低分且标记了相应的 `red_flags`）。
