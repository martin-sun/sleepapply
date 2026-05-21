# 阶段 3 设计：简历定制生成器 (Tailor)

本设计文档详细定义了系统如何基于目标职位 JD 精准定制简历的文字表达，并编译输出为高质量、像素级完美的 PDF 文件。

---

## 1. 设计目标

*   **智能文本微调**：根据特定的 JD，使用 LLM 重写简历的项目重点、关键成就和摘要，突出与岗位要求最贴切的技术经验。
*   **真实性红线**：禁止编造工作经历、项目或技术栈。微调的核心是**改变表述的侧重点和顺序**，而不是无中生有。
*   **静态 PDF 编译**：设计一个高水准的 HTML5/CSS3 打印格式简历模板，利用 `WeasyPrint` 命令行工具秒级将 HTML 动态生成高保真的单页/双页 PDF。

---

## 2. 简历微调引擎工作流 (`src/tailor.py`)

微调引擎主要通过以下两个步骤运行：

### 2.1 步骤 1：LLM 重写与优化
通过高精度的 Prompt，将 `profile.json` 中的各段工作经历（Highlights）和自我评价进行重写。

```
输入：原始 Profile JSON + 目标职位 JD 文本
LLM 重载规则：
  1. 保持时间线、公司名、个人基础信息绝对不动。
  2. 分析 JD 的关键词。如果岗位强调「RAG & 大模型应用」，则自动在首段总结和 BeanFlow/OwlChess 的项目经历中，将 AI 探索、LlamaIndex/LangChain 或大模型微调的成就提至最前，并精简无关的其他表述。
  3. 如果岗位是「资深全栈工程师（React/FastAPI）」，则重组 MDCanada 或 Woohelps 的工作亮点，强化 API 交互与复杂前端组件治理的成果。
输出：经过微调优化的 Profile JSON 数据
```

### 2.2 步骤 2：HTML+Jinja2 动态渲染
系统将微调后的 JSON 数据作为上下文，灌入 `templates/resume_template.html` 简历模板中，输出临时 HTML。

### 2.3 步骤 3：WeasyPrint 编译输出 PDF
```bash
weasyprint data/resumes/temp_rendered.html data/resumes/martin-sun-resume-tailored.pdf
```

---

## 3. HTML/CSS 打印简历模板设计

为了保持原版简历极其精致的“单工程师、AI 赋能、全栈输出”高级棕色色调风格，我们使用 HTML5/CSS3 严格控制打印分页样式（`@page` CSS 规范）。

### 3.1 核心 CSS 布局设计 (`templates/resume_template.html`)
```css
@page {
    size: letter;
    margin: 15mm 15mm 15mm 15mm; /* Page margins */
}

body {
    font-family: 'Inter', 'Outfit', sans-serif;
    color: #2D241E;
    line-height: 1.4;
    background-color: #FFFFFF;
}

/* Elegant Brown accents matching original designer style */
.header-band {
    border-bottom: 2px solid #C07F54;
    padding-bottom: 8px;
}

.intro-box {
    background-color: #3D2D24; /* Original dark brown accent */
    color: #FFFFFF;
    border-radius: 8px;
    padding: 16px;
}

/* Avoid page breaking inside elements */
.experience-block, .project-card {
    page-break-inside: avoid;
}
```

---

## 4. 阶段 4 验证方法 (Verification)

1. **模板编译验证**：
   手动运行：
   ```bash
   weasyprint templates/resume_template.html test_output.pdf
   ```
   用 PDF 查看器打开 `test_output.pdf`，确保：
   * 文字无溢出，两栏或单栏排版无错位。
   * 中英文字体显示正常，优雅高保真。
2. **微调一致性校验**：
   比较 `profile.json` 和微调后的数据。在逻辑上检查是否存在被 LLM “捏造”出来的非客观技术名。我们的 Prompt 验证阶段如果发现新增了 Profile 中完全不存在的框架（如擅自添加了 Profile 中没写过的 Rust/Go），直接中断流程并重新提示生成。
