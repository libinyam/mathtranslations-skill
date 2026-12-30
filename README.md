# MathTranslations

一个平台无关、面向严谨中文数学翻译的 Agent Skill。它把书籍、论文、讲义或已有 LaTeX 项目译成可编译、可对照原文、可继续维护的中文 LaTeX，也用于复核和修复现有译稿。任何能阅读 Markdown、访问项目文件并运行必要命令的 Agent 都可以使用。工作流整理自 [MathTranslations 数学翻译指南](https://mathtranslations.org/guide/)。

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

```bash
git clone https://github.com/libinyam/mathtranslations-skill.git
```

把仓库放到该 Agent 的 skills、rules 或 instructions 目录，或在任务里要求它先阅读 `SKILL.md`。

```text
使用 $mathtranslations 把这篇数学论文翻译成中文 LaTeX，并编译校对。
交换图、态射图和适合节点箭头表达的数学图用 tikzcd 重绘，不用截图代替。
```

不支持 `$skill` 语法时，改为要求 Agent 先阅读 `SKILL.md` 并按其中的工作流执行。审校已有译本时，同时提供原书 PDF 和译稿项目。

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
