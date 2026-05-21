# AI Auto Job Hunter - Project Guidelines & Standards

This document defines the development workflow, coding standards, and project rules of engagement for the **AI Auto Job Hunter** project.

---

## 1. Environment & Dependency Management
*   **Virtual Environment**: All Python executions must run within a `.venv` virtual environment.
*   **Package Manager**: We use **`uv`** as the exclusive package manager.
*   **Commands**:
    *   Creating the environment: `uv venv`
    *   Installing dependencies: `uv pip install -r requirements.txt`
    *   Adding new dependencies: Add directly to `requirements.txt` and run `uv pip install -r requirements.txt`.

---

## 2. Language Conventions
*   **Documents & Communication**: All project documentation (PRDs, manuals, logs) and conversations between the LLM and User must be in **Chinese** (中文).
*   **Code & Metadata**: All source code, API keys, schemas, logs inside Python files, docstrings, and in-line comments must be in **English** (英文).

---

## 3. Python Coding Standards

To ensure the codebase remains clean, maintainable, and robust for LLM context parsing, we follow these coding standards:

### 3.1 Style & Formatting
*   Follow **PEP 8** style guidelines.
*   **Naming Conventions**:
    *   Variables / Functions / Modules: `snake_case` (e.g., `parse_resume_pdf`)
    *   Classes: `PascalCase` (e.g., `ResumeCustomizer`)
    *   Constants: `UPPER_CASE` (e.g., `DEFAULT_MATCH_THRESHOLD`)
*   **Type Hinting**: All function signatures **must** use explicit Python type annotations for arguments and return types.
    ```python
    from typing import Dict, Any, List

    def evaluate_fit(profile: Dict[str, Any], jd: str) -> float:
        """
        Calculates the fit score of a candidate profile against a job description.
        """
        ...
    ```

### 3.2 Documentation & Comments (English Only)
*   **Docstrings**: Follow **PEP 257** Google/NumPy-style docstring format. Must explain arguments, return values, and raised exceptions.
*   **In-line Comments**: Keep comments concise. Explain *why* something is done, not just *what* the code does.

---

## 4. Development Workflow & Documentation Control

*   **Plan-First Development**:
    *   No feature development, major architectural adjustments, or code writing may begin without an approved `implementation_plan.md`.
    *   The plan must define clear components, target files, and verification steps.
*   **Living Task Tracking (`task.md`)**:
    *   The `task.md` file tracks actual progress checklist items in real-time.
    *   Items are marked:
        *   `[ ]` Unstarted
        *   `[/]` In Progress
        *   `[x]` Completed
    *   The checklist must be updated immediately upon completing a task, aligned with the actual code state in the repository.
*   **No Overhead / Estimations**:
    *   Since this is a solo-developer project automated via AI, no team management headers, estimates, or hours logging are required. Focus entirely on execution clarity.

---

## 5. Logging Standards (English Only)
*   **Module**: Always use the native Python `logging` module. Do not use `print()` for system logging.
*   **Configuration**: Log configurations (level, output file) are governed by `config/settings.yaml`.
*   **Output Channels**:
    *   Console: High-level progress tracking at `INFO` level.
    *   File: Detailed runtime records at `DEBUG` or `INFO` level written to `data/logs/job_hunter.log`.
*   **Format**: Log messages must follow a standard format: `%(asctime)s [%(levelname)s] %(name)s - %(message)s`.

---

## 6. Testing Strategy
*   **Unit Testing**: Use `pytest` for unit testing validation logic, schema parsers, and custom mathematical/formatting operations.
*   **LLM Snapshot Testing**: For LLM output validations (e.g., in Parser or Matcher), mock LLM API responses using recorded snapshot JSON files to save token costs and prevent flakiness in CI.
*   **Browser-use Verification**: For browser agents, use a local self-built testing server hosting `/spike/test_form.html` to execute end-to-end form fillings, verifying DOM matching logic and human-in-the-loop triggers before testing on real live platforms.

---

## 7. Error Recovery & Resiliency
*   **Idempotency**: All pipeline operations (Scraping, Matching, Tailoring, Application Queueing) must be idempotent. Re-running a stage with the same inputs must not lead to duplicated applications or corrupted files.
*   **Interrupted State Recovery**:
    *   Scraper: If the crawler gets blocked or fails mid-way, keep successfully scraped job entries in the database rather than rolling back completely.
    *   Applier: When an application fails, mark its status in SQLite as `failed` with error details, allowing the queue scheduler to retry or flag for manual review.
    *   HITL Pause: If the user aborts an application at the HITL step, mark the job state as `skipped` to avoid re-triggering automation on the same job link in future runs.

