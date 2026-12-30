---
name: mathtranslations
description: 把数学书籍、论文、讲义和已有 LaTeX 项目译成严谨的中文 LaTeX，或复核、修复已有的数学译稿，含使用 MathTranslations 模板的项目。当原文忠实度、数学正确性、术语一致性、交叉引用、参考文献、编译和 PDF 级校对都重要时使用。普通的非数学翻译不要用。
---

# MathTranslations

产出可编译、可与原文逐条对照、可作为真实 LaTeX 项目维护的中文数学译稿。

## 确定权威来源

1. 动手编辑前，先清点给定的 PDF、TeX 源文件、参考文献、插图、字体、模板以及已有的译文文件。
2. 以出版 PDF 作为可见数学内容和结构的权威来源。用源 TeX 恢复标记、减少转写错误；与出版 PDF 冲突时以 PDF 为准。
3. 拿不到源 PDF 时，说明这一限制，改用可得的最佳来源，不要假装做过逐页比对。
4. 不要默默改掉疑似原文错误。默认原样保留并清楚记录；只有用户要求，或可靠证据能判定时才改正。
5. 把内容权威与呈现权威分开：数学内容由源 PDF 决定，排版跟随所用模板——用户提供的 `mathtranslation.cls`（ctexbook v3.x，不在本仓库内），或仓库附带的单文件模板 `assets/mathtranslations-translation-template.tex`（ctexart）。

## 准备项目

- 保留已有项目的文档类、宏包、文件结构、标签、引用键、宏和构建系统，除非确有必要改动，或用户明确选择 MathTranslations 模板。
- 新建项目时，先查当前的 MathTranslations 指南，再决定模板和术语来源。排版约定优先对照 <https://mathtranslations.org/guide/> 链接到的最新稳定模板，不要凭仓库里过期副本的记忆。默认新建译本时，不要把官方模板里的数译标识复制进项目，也不要把它排进封面。
- 给定 `mathtranslations-translation-template.zip`、官方类文件或 `mathtranslations-translation-template.tex` 时，检查那个确切版本，不要凭记忆。旧名 `MathTranslations-Template.zip` 的压缩包是同一模板的早期版本。改造前先读 [references/mathtranslations-template.md](references/mathtranslations-template.md)。若该版本封面写死了数译标识，或缺少该图会编译失败，只改项目里的模板副本：去掉或关掉这处封面图。不要改仓库外的官方压缩包，也不要把官方类文件收进本仓库。
- 当前书籍项目用的 MathTranslations 模板是 `mathtranslation.cls` 类（ctexbook v3.x，不是 ctexart 的包装）。用户提供或指定它时，用它的公开接口（`\makecover`、`\frontmatter`、`\makecontents`、`\makebibliography`、`\printterminology`）和下文的完整构建。biblatex 由该类按 `BibStyle`/`BibFile` 选项加载，因此只写 `\addbibresource`，绝不写 `\usepackage{biblatex}`。单文件 ctexart 模板是下一条里的仓库附带文件，不是这个类。
- 本仓库包含经授权的 ctexart 模板 `assets/mathtranslations-translation-template.tex`，不包含 `mathtranslation.cls`。用户想要 ctexbook 类又没提供时，向他要这个文件。不要自造类，也不要拿仓库附带的 ctexart 模板顶替。书籍项目可能已有可选辅助脚本，如 `tools/build.sh`、`tools/figcrop.py`、`tools/rewire_figures.py`；只有项目里本来就有才用。本仓库不需要这些文件，也不要另写替代品。单文件 ctexart 变体：把附带模板复制进项目，仓库里的原件保持不动，改副本。默认不要往封面加数译标识。数译标识本身不算可保留的项目封面图。只有用户明确要求保留某个非数译封面图时，才保留那一张。
- 用户提供了更新的模板时，先把它的约定与仓库基线比对、记录有意义的改动，再优先使用该版本。采用该版本时仍不要把其中的数译标识复制进项目。
- 翻译较长正文前，先建一份小型项目术语表。沿用已有的中文数学术语；命名的对象和符号在各章之间保持一致。
- 开始新译、导入长篇原文，或决定工作如何分阶段时，读 [references/workflow.md](references/workflow.md)。

## 翻译

- 翻译数学含义，而不是句子的形状。用自然、简洁的中文，同时保留定义、假设、量词、逻辑依赖、记号、公式内容、定理的成立状态，以及「if」「only if」「unique」「respectively」这类词的语气分量。
- 数学内容留在 LaTeX 里。源文的宏和环境可靠时就复用。不要把公式改写成散文、截图或 Unicode 仿制字符。
- 保留定理类环境、公式结构、参考文献链接、脚注、插图、表格和章节层级。
- 交换图、态射图、范畴图、拉回或推出方图，以及其他用箭头和节点表达的数学图，一律用 `tikz-cd` 宏包和 `tikzcd` 环境重绘。不要用截图或位图替代。源文中的每个节点、标签、箭头方向、箭头样式和交换关系都要保留。
- 普通插图按优先级处理：源 PDF 是干净的矢量 PDF 时，用 `pymupdf` 以 400 DPI 重新渲染插图区域并自动裁切，作为首选素材（清晰无噪、无位图模糊）；简单图形用普通 TikZ 重绘；箭头加节点的图仍用 `tikzcd`。裁切歪斜时，通过覆盖表填入手工核过的 `bbox`。任何例外都要记录。
- 行间公式统一用 `align`、`aligned` 或 `align*` 环境排版。绝不要把多个 `\[ \]` 块并排放，合并进同一个环境。
- 所有有序列表都用 `enumerate` 环境，编号不要手打。
- 中文双引号用 TeX 连字输入：开引号用两个重音符，闭引号用两个直撇号。单写撇号对即可排出闭引号，本模板不使用 Unicode 弯引号。
- MathTranslations 封面上，出版方信息行下方紧接 `\Translator 翻译及重排` 这一署名行，字号比出版方行略大，按模板样例排。
- 使用 MathTranslations 模板时，一个概念只用 `\newterm{stable-key}{中文术语}{English term}` 引入一次，之后正常写中文术语，并把 `\printterminology` 放在文档内容末尾。
- 遵守所选模板的标点规定。检查过的 MathTranslations 模板使用中文标点，只有中文散文句末用 ASCII `.`。
- 带编号的对象用 `\label` 加上项目自带的引用命令。译文中不要硬写定理、公式、章节、插图、表格或页码。
- 不要补写原文中缺失的证明步骤、参考文献、定义、标签或引用。原文含义不明的地方要明确标注。
- 编辑 TeX、处理歧义记号、处理 OCR 或修复引用时，读 [references/latex-quality.md](references/latex-quality.md)。
- 任务只涉及某一类缺陷的修复或复核时（公式编号、图、脚注、硬编码引用、书签、类升级），编辑前先加载 [专项技能](#专项技能) 中对应的技能。根规则同样适用。

## 核对

核对是翻译的一部分，不是可选的收尾润色。

1. 尽早并反复地用**完整构建**编译。`mathtranslation.cls`（ctexbook v3.x）用 XeLaTeX 引擎，不是 pdfLaTeX：

   ```text
   xelatex → xelatex → biber → xelatex → xelatex
   ```

   项目生成 `.idx` 时，在最后一次 `xelatex` 之前插入 `texindy`，并设置 `LC_ALL=C`、`LANG=C`、`LC_CTYPE=C`：

   ```text
   xelatex → xelatex → biber → xelatex → texindy → xelatex
   ```

   以最后一次 `xelatex` 的日志为准。跑一遍 `xelatex` 或用 `pdflatex` 都不是完整构建。改动类文件或 `main.tex` 后，第一次编译前删掉过期的 `*.aux`、`*.toc`、`*.out`、`*.bbl`、`*.bcf`、`*.run.xml`（索引会重新生成时还要删过期的 `*.ind`）。`tools/build.sh` 是书籍项目里的可选构建驱动脚本。项目里已经有 `bash tools/build.sh full` 且它执行的就是这个序列时，读过再用。本仓库不包含该脚本，也不需要它，不要另写替代品。否则从 `PATH` 调用 `xelatex`、`biber`、`texindy`，或把 `TEXLIVE_BIN` 设为 TeX Live 的 `bin` 目录。需要证明改动正确、而不只是没有报错时，加载 [skills/mathtranslation-build-verify/SKILL.md](skills/mathtranslation-build-verify/SKILL.md)。其中 `skills/mathtranslation-build-verify/scripts/build_and_check.py` 是没有 `tools/build.sh` 时的备用方案，它执行的就是这个序列，不能取代项目已有的驱动脚本。
2. 逐节把生成的 PDF 与源 PDF 比对。在本书上测出印刷页 → PDF 页的偏移量（见 [references/workflow.md](references/workflow.md)），不要沿用别的书的常数。同时从 PDF 提取文本，核对*实际排出*的编号（项目改写了计数器时，期望 `定义 X.M.K`、`定理 X.Y`、`图 X.Y`）；构建干净也可能带着错编号发布。要求编号与原书逐条一致时，加载 `latex-eq-numbering-audit`。
3. 分三遍单独做：中文与术语；数学与结构忠实度；编译与视觉版面。结构那一遍用 `latex-translation-fidelity-audit`。图、行间版面、脚注、OCR 数学、硬编码引用和书签锚点，在下表各有对应技能；加载与缺陷匹配的那一个，不要把它们并进同一次通读。
4. 用 `scripts/audit_latex.py <project-or-tex-file>` 做确定性检查。基于 `mathtranslation.cls` 模板的项目加 `--profile mathtranslations`；希望警告也导致 CI 失败时加 `--strict`。
5. 宣布某章或整个项目完成之前，读 [references/review-checklist.md](references/review-checklist.md)。

## 专项技能

`skills/` 下有十二个技能。表中条件成立时读对应的 `SKILL.md`，然后回到这里执行权威来源和完整构建的规则。

| 何时 | 读 |
| --- | --- |
| 改动 `.tex` 或 `.cls` 后必须编译并检查 PDF（日志、字体、目录、索引、交叉引用） | `skills/mathtranslation-build-verify/SKILL.md` |
| 旧的 ctexart / v1.x 模板要迁到 `mathtranslation.cls` v3.x（ctexbook） | `skills/mathtranslation-cls-v31-upgrade/SKILL.md` |
| 硬编码引用（`定理 3.4`、裸的 `(2.3)`、`§VI.7.2`）要改成链接 | `skills/mathtranslation-hardref/SKILL.md` |
| 全书或中途的忠实度检查：缺节、裸交叉引用、残留英文、算子宏、花体字 | `skills/latex-translation-fidelity-audit/SKILL.md` |
| 公式编号必须与原书逐条一致 | `skills/latex-eq-numbering-audit/SKILL.md` |
| 行间版面有问题（换行过碎、假对齐、行间公式嵌套），且公式编号不能变 | `skills/latex-display-layout-audit/SKILL.md` |
| 用 `array` 画的交换图，或需要核对 `tikzcd` 的箭头、行、零行 | `skills/latex-array-diagram-audit/SKILL.md` |
| OCR 重排后要证明每条脚注都进入了 PDF | `skills/latex-footnote-fidelity-audit/SKILL.md` |
| 公式（尤其脚注里的）看着不对，因为 OCR 在进入 LaTeX 之前就损坏了公式 | `skills/latex-ocr-math-defect-audit/SKILL.md` |
| 书签或目录跳到了错误位置 | `skills/latex-bookmark-anchor-audit/SKILL.md` |
| 一个存放已有数学 PDF 的目录需要 y 坐标精确的书签 | `skills/math-pdf-bookmark/SKILL.md` |
| 扫描件没有文本层，需要 OCR 加书签 | `skills/pdf-scanned-ocr-bookmark/SKILL.md` |

从该技能的 `scripts/` 目录运行仓库附带的脚本，按技能指明的方式传入项目路径、PDF 或环境变量。上面的路径就是本仓库随附的文件。技能里提到、但该目录下没有的文件名，是书籍项目里的可选项：项目里本来就有才用。本仓库不需要它，不要另写替代品。

## 报告结果

汇总：

- 翻译或复核的范围；
- 使用的源文件与权威来源；
- 构建命令及是否成功；
- 做过的检查；
- 尚未解决的歧义、疑似原文错误、缺失素材，或仍需人工判断的版面差异。
