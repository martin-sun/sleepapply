# 阶段 1 设计：简历解析器 (Parser) 与结构化 Profile

本设计文档详细定义了第一开发阶段的目标、数据模型规范、LLM 解析提示词以及扩展项目知识库的格式。

---

## 1. 设计目标

*   解析输入的原始 `martin-sun-resume.pdf`，提取文本内容。
*   通过 LLM 将杂乱的文本解析为结构完全固定、易于被后续程序读取的 **Candidate Profile (JSON)**。
*   构建可配置的 **Extended Projects KB (项目扩展知识库)**，存储关于您核心项目的深度细节描述，供后续自动表单答题提取使用。

---

## 2. 核心数据结构设计 (Candidate Profile Schema)

我们使用 Pydantic 定义结构化模型，以确保数据完整性。在 Python 代码中，该模型将使用英文定义。

```python
from typing import List, Dict, Optional
from pydantic import BaseModel, EmailStr

class PersonalInfo(BaseModel):
    name: str
    title: str
    email: EmailStr
    phone: str
    location: str
    github: Optional[str] = None
    linkedin: Optional[str] = None

class JobExperience(BaseModel):
    company: str
    role: str
    period: str
    location: Optional[str] = None
    technologies: List[str]
    highlights: List[str]  # Detailed achievements (e.g. built a 2,600+ test case validation...)

class ProjectDetail(BaseModel):
    name: str
    role: str
    description: str
    technologies: List[str]
    live_url: Optional[str] = None

class SkillSet(BaseModel):
    backend: List[str]
    frontend: List[str]
    data_storage: List[str]
    devops_cloud: List[str]
    ai_workflows: List[str]
    integrations: List[str]

class CandidateProfile(BaseModel):
    personal_info: PersonalInfo
    summary: str
    skills: SkillSet
    experience: List[JobExperience]
    projects: List[ProjectDetail]
    languages: Dict[str, str]
```

---

## 3. LLM 解析器提示词设计 (`src/parser.py`)

在 `src/parser.py` 中，使用 LLM 结构化输出能力（Structured Outputs）。提示词示例如下（使用英文提示词以获得最高准确率）：

```text
You are an expert ATS (Applicant Tracking System) parser.
Your task is to analyze the raw text extracted from the candidate's PDF resume and format it perfectly into the provided JSON schema.

Strict Rules:
1. Do not hallucinate or omit any information.
2. Group all bullet points in their exact respective job experiences under the "highlights" array.
3. Classify technical skills precisely into their technical domains (backend, frontend, data_storage, devops_cloud, ai_workflows, integrations).
4. Keep the output fully factual and identical to the input text.
```

---

## 4. 扩展项目知识库设计 (`config/projects_kb.json`)

为了应对申请表单中可能出现的复杂开放式问答（如 *"Describe a time you built a complex architecture"* 或 *"How do you handle scaling bottlenecks"*），我们将单独维护一个细化到项目维度的知识库。该知识库采用结构化 JSON：

```json
{
  "projects": {
    "BeanFlow": {
      "architecture_summary": "AI-driven financial platform featuring a multi-service backend with Python/FastAPI, Supabase, and Cloudflare workers...",
      "technical_challenges": [
        {
          "challenge": "Ensuring extreme payroll math accuracy across 13 Canadian provinces.",
          "solution": "Built a comprehensive 2,600+ CRA (Canada Revenue Agency) test case validation pipeline that validates calculations down to +/- $1.",
          "impact": "Eliminated manual computation errors and achieved perfect regulatory compliance."
        }
      ],
      "ai_integration": "TaxGPT featuring bilingual AI tax Q&A with RAG over 180+ CRA reference documents."
    },
    "Woohelps": {
      "architecture_summary": "A large-scale community platform for overseas Chinese in 10+ Canadian cities...",
      "technical_challenges": [
        {
          "challenge": "Scaling live listings and online merchants across multiple geographic areas.",
          "solution": "Implemented a modular backend leveraging Django REST Framework, Vue portal, and Celery tasks backed by MySQL/Redis layers.",
          "impact": "Maintained uninterrupted community and merchant service operation for 9+ years."
        }
      ]
    }
  }
}
```

---

## 5. 阶段 1 验证方法 (Verification)

1. **结构合法性校验**：运行 `python src/parser.py`，程序在解析 `martin-sun-resume.pdf` 后会触发 Pydantic 模型实例化，如果能顺利通过无任何 validation error，说明数据类型完全一致。
2. **完整性校验**：生成的 `config/profile.json` 应包含简历中所有的 7+ 项目描述与工作经历节点，无字段丢失。
