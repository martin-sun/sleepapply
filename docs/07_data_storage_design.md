# 阶段 2 追加设计：SQLite 数据库持久化方案

为了支持长期、稳定的职位追踪以及自动申请任务的生命周期管理，本设计明确了将原定于 JSON 文件的持久化方式升级为本地 **SQLite** 数据库方案，并详细规定了表结构与 Python 数据库层实现规范。

---

## 1. 数据库技术选型
*   **引擎**：SQLite 3。本地单文件数据库，无需安装任何独立服务，极高稳定性。
*   **ORM**：**SQLModel** (基于 Pydantic & SQLAlchemy)。SQLModel 能完美衔接我们在 `scraper` 和 `matcher` 中已定义的 Pydantic Schema，避免在数据模型与数据库模型之间做繁琐的转换。

---

## 2. 核心表结构设计 (Database Schema)

系统规划了三张核心数据表：`jobs`（职位表）、`match_results`（匹配分析表）、`applications`（申请记录表）。

```mermaid
erDiagram
    jobs ||--o| match_results : "1对1匹配分析"
    jobs ||--o| applications : "1对1投递结果"
    
    jobs {
        string id PK "URL的哈希值或平台原ID"
        string title "职位标题"
        string company "公司名称"
        string location "工作地点/远程"
        string description_raw "原始招聘描述全文"
        string application_link "申请/跳转链接"
        string salary_range "薪水范围(可选)"
        string platform "来源平台 (linkedin, indeed, saskjobs)"
        datetime scraped_at "爬取时间"
        string status "状态 (scraped, matched, tailored, applied, skipped, failed)"
    }
    
    match_results {
        int id PK "自增主键"
        string job_id FK "关联职位"
        int fit_score "匹配分数 (0-100)"
        string pros "匹配亮点 (JSON 字符串)"
        string cons "能力缺口 (JSON 字符串)"
        string red_flags "红线警示 (JSON 字符串)"
        boolean is_qualified "是否符合投递阈值"
        string summary "简短总结"
        datetime analyzed_at "分析时间"
    }
    
    applications {
        int id PK "自增主键"
        string job_id FK "关联职位"
        string tailored_resume_path "定制化PDF简历的本地路径"
        datetime applied_at "投递时间"
        string status "状态 (applied, skipped, failed)"
        string error_message "投递失败原因描述"
        string notes "备注信息"
    }
```

---

## 3. SQLModel 实体类声明示例 (`src/database/models.py`)

在实际代码编写中，我们将使用以下 Python 代码声明这些实体：

```python
from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class Job(SQLModel, table=True):
    __tablename__ = "jobs"
    
    id: str = Field(primary_key=True)
    title: str
    company: str
    location: str
    description_raw: str
    application_link: str
    salary_range: Optional[str] = Field(default=None)
    platform: str
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field(default="scraped")  # scraped, matched, tailored, applied, skipped, failed
    
    # 关系定义
    match_result: Optional["MatchResult"] = Relationship(back_populates="job", sa_relationship_kwargs={"uselist": False})
    application: Optional["Application"] = Relationship(back_populates="job", sa_relationship_kwargs={"uselist": False})


class MatchResult(SQLModel, table=True):
    __tablename__ = "match_results"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: str = Field(foreign_key="jobs.id", unique=True)
    fit_score: int
    pros: str  # JSON String storing List[str]
    cons: str  # JSON String storing List[str]
    red_flags: str  # JSON String storing List[str]
    is_qualified: bool
    summary: str
    analyzed_at: datetime = Field(default_factory=datetime.utcnow)
    
    job: Job = Relationship(back_populates="match_result")


class Application(SQLModel, table=True):
    __tablename__ = "applications"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: str = Field(foreign_key="jobs.id", unique=True)
    tailored_resume_path: Optional[str] = Field(default=None)
    applied_at: datetime = Field(default_factory=datetime.utcnow)
    status: str  # applied, skipped, failed
    error_message: Optional[str] = Field(default=None)
    notes: Optional[str] = Field(default=None)
    
    job: Job = Relationship(back_populates="application")
```

---

## 4. 职位状态生命周期流转图

通过 SQLite 的状态标记，职位可以在整个工作流中幂等、安全地流转：

```mermaid
stateDiagram-v2
    [*] --> scraped : 爬虫发现职位入库
    scraped --> matched : Matcher 完成匹配评分
    
    matched --> skipped : 评分过低 (<75%) 或人工 Abort
    matched --> tailored : 评分达标且 LLM 完成简历微调
    
    tailored --> applied : Applier 自动填表 + 人工物理提交完成
    tailored --> failed : 填表失败/报错
    
    failed --> tailored : 重试填表
    skipped --> [*]
    applied --> [*]
```

---

## 5. 迁移与初始化路径
1. **新建初始化脚本** `src/database/init_db.py`。首次运行时读取 `settings.yaml` 中 `data_storage.sqlite_path`，自动运行 `SQLModel.metadata.create_all(engine)` 完成建表。
2. **兼容性保障**：在 `settings.yaml` 中保留 `data_storage.type` 参数。如果配置为 `json`，则系统可以退化为纯本地 JSON 文件读取，保证轻量调试与开发环境的极低启动成本。
