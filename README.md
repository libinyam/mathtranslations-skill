# MathTranslations

中文 | [English](README_EN.md)

数译官方的 Agent Skill，平台无关，面向严谨中文数学翻译。它把书籍、论文、讲义或已有 LaTeX 项目译成可编译、可对照原文、可继续维护的中文 LaTeX，也用于复核和修复现有译稿。任何能阅读 Markdown、访问项目文件并运行必要命令的 Agent 都可以使用。工作流来自 [MathTranslations 数学翻译指南](https://mathtranslations.org/guide/)。

可复现示例：[examples/kernel-universal-property](examples/kernel-universal-property/README.md)。下图左侧是英文源 PDF 第 1 页，右侧是中文译稿正文页。自动检查不能替代数学审校。

![源文与译稿对照](examples/kernel-universal-property/source-vs-translation.png)

## 做什么

- 以出版 PDF 为内容依据，以源 TeX 恢复结构和标记
- 保留定理、证明、公式、标签、引用、脚注、图表和层级
- 建立项目术语表，并分中文、数学、编译与版面三遍校对
- 交换图用 `tikz-cd` 重绘；行间公式用 `align` 类环境；有序列表用 `enumerate`
- 用 `scripts/audit_latex.py` 检查标签、引用、资源、模板约定和编译日志

`agents/openai.yaml` 只是部分客户端的可选界面元数据。不使用它的 Agent 直接阅读 `SKILL.md`。

## 安装与调用

根技能名是 `mathtranslations`，入口是仓库根目录的 `SKILL.md`。其他 Agent 只要能读 Markdown、访问项目文件并运行命令，直接阅读这份 `SKILL.md` 即可，不必先注册技能。

只 clone 到普通工作目录，不会让 Codex 或 Claude Code 自动发现本技能。要把**整个仓库**放到该客户端的技能目录，目录里必须能看到根 `SKILL.md`。下面的路径和调用方式来自官方文档；本次 smoke test **没有**在 Codex CLI 或 Claude Code 里实测发现与调用。

**Codex CLI / IDE。** 当前文档写的用户目录是 `~/.agents/skills`，项目目录是从当前工作目录向上直到仓库根的 `.agents/skills`。旧路径 `~/.codex/skills`（以及设置了 `CODEX_HOME` 时的 `$CODEX_HOME/skills`）是早期名称；OpenAI 文档现推荐 `~/.agents/skills`。

```bash
git clone https://github.com/libinyam/mathtranslations-skill.git ~/.agents/skills/mathtranslations
```

在 Codex 里用 `$mathtranslations` 点名，或用 `/skills` 选出该技能。项目内使用时，把同一仓库放到该项目的 `.agents/skills/mathtranslations`。

**Claude Code。** 个人技能放在 `~/.claude/skills/<skill-name>/SKILL.md`，项目技能放在 `.claude/skills/<skill-name>/SKILL.md`。官方文档按这一层目录发现技能。

```bash
git clone https://github.com/libinyam/mathtranslations-skill.git ~/.claude/skills/mathtranslations
```

调用 `/mathtranslations`。项目内使用时，放到 `.claude/skills/mathtranslations`。个人目录里的技能不会进入 Cowork 或云端会话。

**嵌套的 12 个专项技能。** 它们各自在 `skills/` 下的子目录里，入口是该目录的 `SKILL.md`，由根技能在对应任务里要求阅读。不要假定所有客户端都会把这 12 个目录自动登记成独立技能。

- Claude Code 官方布局只认技能根下的一层 `<skill-name>/SKILL.md`。把整个仓库放进 `~/.claude/skills/mathtranslations` 时，按文档能对上的是根技能；`skills/` 里更深的 `SKILL.md` 不在这一层。
- Codex 官方安装说明没有写会把仓库内 `skills/` 下的专项技能登记成 12 个独立技能。当前 Codex 源码对用户/仓库技能根做有限深度的递归扫描，某些版本可能会额外列出这些嵌套文件。这不是官方安装文档保证的行为，本次也没有实测。
- 若要单独调用某个专项技能，把它的目录再放到客户端技能根下，或直接让 Agent 阅读该专项技能自己的 `SKILL.md`。

```text
使用 $mathtranslations 把这篇数学论文翻译成中文 LaTeX，并编译校对。
交换图、态射图和适合节点箭头表达的数学图用 tikzcd 重绘，不用截图代替。
```

Claude Code 把上面的 `$mathtranslations` 换成 `/mathtranslations`。不支持技能点名时，改为要求 Agent 先阅读 `SKILL.md` 并按其中的工作流执行。审校已有译本时，同时提供原书 PDF 和译稿项目。

依据：[Codex 技能文档](https://developers.openai.com/codex/skills)、[Codex 定制说明](https://learn.chatgpt.com/docs/customization/overview)、[Claude Code 技能文档](https://code.claude.com/docs/en/skills)、[Claude Agent Skills 概述](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)。

## 依赖

核心审计 `scripts/audit_latex.py`、仓库检查 `scripts/check_repo.py` 和多数专项脚本只用 Python 标准库。脚本使用了 `list[str]`、`Path | None` 这类写法，需要 **Python 3.10+**。CI 使用 3.12。命令里的 `python` 指当前环境里的 Python 3；若系统只有 `python3`，把命令里的 `python` 换成 `python3`。

按功能再装：

| 用途 | 依赖 | 谁用 |
| --- | --- | --- |
| 读 PDF 文本、几何、渲染页面 | PyMuPDF（`import pymupdf`） | `skills/latex-translation-fidelity-audit/scripts/extract_pdf_text.py`；`skills/latex-eq-numbering-audit/scripts/find_orig_page.py`、`skills/latex-eq-numbering-audit/scripts/probe_eq_tags.py`、`skills/latex-eq-numbering-audit/scripts/render_orig_strip.py`、`skills/latex-eq-numbering-audit/scripts/textlayer_eqseq.py`、`skills/latex-eq-numbering-audit/scripts/verify_sections.py`；`latex-bookmark-anchor-audit` 与 `mathtranslation-build-verify` 的检查步骤 |
| 公式编号条带图 | Pillow（`from PIL import ...`） | 仅 `skills/latex-eq-numbering-audit/scripts/render_orig_strip.py` |
| 编译中文译稿 | TeX Live 的 XeLaTeX；有 `.bcf` 时要 Biber；有 `.idx` 时要 `texindy` | `skills/mathtranslation-build-verify/scripts/build_and_check.py` |
| 中文与模板字体 | Fandol（Song / Kai / Fang / Hei）；模板还要 CMU Serif OpenType（`cmunrm.otf` 等） | 附带 ctexart 模板与示例译稿 |
| 宏包 | `ctex`、`fontspec`、`xeCJK`、`amsmath`、`tikz-cd` 等，见模板导言区 | 附带模板 |
| 可选 OCR | 本仓库不捆绑 OCR 引擎。扫描件流程按 RapidOCR 编写；Windows OCR 只是外部备选 | `pdf-scanned-ocr-bookmark` |
| 可选 PDF 文本工具 | `pdftotext`（Poppler） | 示例说明和部分审计技能把它当作对照，不是 `audit_latex.py` 的必需命令 |

可选 Python 包装在 `requirements-optional.txt`，按需安装，不要把它当成必须一次装齐的运行时：

```bash
python3 -m pip install pymupdf          # 读 PDF 时
python3 -m pip install Pillow           # 跑 render_orig_strip.py 时
```

Ubuntu 上编译示例译稿可装：

```bash
sudo apt-get install -y texlive-xetex texlive-lang-chinese texlive-pictures \
  texlive-latex-extra texlive-science texlive-bibtex-extra texlive-fonts-extra \
  biber xindy texlive-binaries poppler-utils
```

Ubuntu 24.04 上，`cmunrm.otf` 这类 CMU OpenType 由 `texlive-fonts-extra` 提供。`fonts-cmu` 只有 TrueType，不够。`texindy` 来自 `xindy` 包。`xelatex`、`biber`、`texindy` 从 `PATH` 查找；不在 `PATH` 上时，把 `TEXLIVE_BIN` 设成 TeX Live 的 `bin` 目录。`skills/mathtranslation-build-verify/scripts/build_and_check.py` 会在该目录下同时尝试不带后缀和 `.exe` 的名字。

从安装到最小示例的实测记录见 [docs/smoke-test.md](docs/smoke-test.md)。

## 工作流

`SKILL.md` 是执行合同。顺序是：

1. **依据。** 出版 PDF 决定可见的数学内容和结构。源 TeX 用来恢复标记；与 PDF 冲突时以 PDF 为准。源文疑似错误时保留并记录，不擅自改正。
2. **建项目。** 沿用已有文档类和构建，除非用户改用 MathTranslations 模板。先建一份小术语表。
3. **翻译。** 译数学含义，公式留在 LaTeX 里，编号对象用 `\label` 和项目的引用命令。
4. **核对。** 完整构建是 XeLaTeX，不是 pdfLaTeX：`xelatex → xelatex → biber → xelatex → xelatex`。有 `.idx` 时，在最后一次 `xelatex` 前加 `texindy`（`LC_ALL=C`）。判定看最后一次日志。再从 PDF 文本抽查实际印出的编号。
5. **审阅。** 中文与术语、数学与结构、编译与版面分开做。某一类缺陷改由下表对应的专项技能处理。完成前阅读 `references/review-checklist.md`。

`tools/build.sh` 是书籍项目里的可选驱动。项目里已经有它，且它执行的是上述序列，才用它。本仓库不包含这个脚本，也不需要它，不要另写一个替代品。没有它时，从 `PATH` 或 `TEXLIVE_BIN` 调用引擎，或用本仓库的 `skills/mathtranslation-build-verify/scripts/build_and_check.py`。`mathtranslation.cls` 由书籍项目提供，不在本仓库内；没有就向用户要，不要自造。

## 模板

两套模板都是正式材料，用途不同。

**ctexbook 类（当前书籍项目）。** `mathtranslation.cls` v3.x 由书籍项目维护，不在本仓库内。封面、目录、参考文献和术语索引走类文件的 `\makecover`、`\makecontents`、`\makebibliography`、`\printterminology`。biblatex 由类加载，正文只写 `\addbibresource`。

**ctexart 单文件模板（本仓库附带）。** `assets/mathtranslations-translation-template.tex` 经版权所有者授权，随本仓库以 MIT 许可分发。这是单文件 ctexart 模板，用于该模板本身的项目：复制这份文件到项目里，不要改仓库中的原件。它不能代替 `mathtranslation.cls`。默认封面不插入数译标识。采用指南上的最新官方模板时，同样不要把其中的数译标识复制进项目。

`mathtranslation.cls` 包装的是 ctexbook，有真正的 `\chapter` 层级，封面、目录、参考文献和术语索引走类文件接口。附带模板包装的是 ctexart，用 `\section` 作为最高章节层级，并自带本地术语表命令。示例 [examples/kernel-universal-property](examples/kernel-universal-property/README.md) 用的是附带 ctexart 模板，不需要类文件。

书籍项目里有时才有的辅助模块，本仓库不包含，也不需要。例如 `skills/latex-eq-numbering-audit/scripts/verify_sections.py` 只在项目已经提供 `compare_eq_numbers`（需有 `extract(pdf, xmin, page_indices)`）时使用；没有该模块时脚本会停下，改用同目录下随仓库提供的其他编号脚本。`tools/build.sh`、`tools/figcrop.py` 等同理。

## 专项技能

根技能写明何时加载。各技能独立，也可单独注册。

| 技能 | 何时 |
| --- | --- |
| `mathtranslation-build-verify` | 一次修改必须编译，并证明 PDF 正确 |
| `mathtranslation-cls-v31-upgrade` | 从 ctexart / v1.x 迁到 `mathtranslation.cls` v3.x |
| `mathtranslation-hardref` | 把硬编码的「定理 3.4」「(2.3)」改成可点击引用 |
| `latex-translation-fidelity-audit` | 缺节、裸引用、残留英文、算子与花体 |
| `latex-eq-numbering-audit` | 公式编号必须与原书逐条一致 |
| `latex-display-layout-audit` | 行间公式版面，且不能改动编号 |
| `latex-array-diagram-audit` | `array` 图改 `tikzcd`，或核对箭头与网格 |
| `latex-footnote-fidelity-audit` | 证明 OCR 中的每条脚注都进入了 PDF |
| `latex-ocr-math-defect-audit` | OCR 在进入 LaTeX 之前损毁了公式 |
| `latex-bookmark-anchor-audit` | 书签或目录点进去位置不对 |
| `math-pdf-bookmark` | 给已有数学 PDF 加跳到标题位置的书签 |
| `pdf-scanned-ocr-bookmark` | 纯扫描 PDF 需要文本层和目录书签 |

技能 `scripts/` 与根目录 `scripts/audit_latex.py` 随仓库提供，文档里的路径就是这些文件。另外点到、但不在这些目录中的文件名，是书籍项目里的可选项：项目里已经有，才用。本仓库不包含它们，也不需要它们。不要另写替代品。

## 审计

```bash
python scripts/audit_latex.py path/to/project
python scripts/audit_latex.py path/to/project --strict
python scripts/audit_latex.py path/to/project --profile mathtranslations --strict
```

确定性错误会使命令失败。`--strict` 把警告也当作失败。`--profile mathtranslations` 额外检查 XeLaTeX、模板元信息、术语键、长证明、句末标点、行间公式、引号、列表，以及 `mathtranslation.cls` 项目的封面、目录和参考文献调用。

编译通过或脚本通过，并不表示数学内容已经正确。编号要从生成的 PDF 文本里抽查。

## 仓库检查

```bash
python -m unittest discover -s tests
python scripts/check_repo.py
```

CI 会跑审计测试和仓库约定检查：数译标识不得回到默认流程，技能文档引用的仓库路径必须存在，根 `SKILL.md` 与 `skills/` 目录必须一致。

## 许可

仓库内容（含 `assets/mathtranslations-translation-template.tex`）采用 MIT License。授权记录见 `NOTICE.md`。在线术语和原书仍受其各自许可约束。
