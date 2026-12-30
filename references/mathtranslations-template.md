# MathTranslations 模板说明

用户提供或要求使用 MathTranslations 风格的 LaTeX 模板时，读这份参考。目前有三条相关路线，它们**不**互相通用：

- **当前书籍路线：** `mathtranslation.cls` v3.x —— 基于 `ctexbook` 的文档类，带真正的 `\chapter`/`\section`/`\subsection` 层级、公开的封面/目录/参考文献接口，以及由文档类加载的 biblatex。该文档类由书籍项目维护，不在本仓库内。
- **随仓库附带的 ctexart 模板：** `assets/mathtranslations-translation-template.tex`。这是授权的单文件模板（小节编号、`exercises` / `answers` / `longproof`、本地 `mybibliography`）。它留在本仓库里。项目用的就是这套模板时才用它；不要删除它，也不要把它当成文档类的替身。默认封面不插入数译标识。
- **指南上的最新官方模板：** 以当时下载到的压缩包为准。它不在本仓库内。采用它时，把排版所需的模板文件复制进项目。默认新建译本时，不要把官方模板里的数译标识复制进项目。若项目副本里的类文件或模板在封面写死了该图，或缺少该图会编译失败，就在项目副本里去掉或关掉这处封面图。不要改官方压缩包，也不要把该类文件收进本仓库。

文档类文件由用户维护（正本放在用户的模板目录里），所以要检查*用户提供的* `mathtranslation.cls`，不要凭记忆推断。下面的说明基于 `mathtranslation.cls` v3.x 整理。

## 权威来源

分清两层优先级：

1. 原书或论文 PDF 是内容、公式、结构和显示编号的最高权威来源；
2. 选定的模板是排版的权威来源：ctexbook 项目用用户提供的 `mathtranslation.cls`，ctexart 模板用随仓库附带的 `assets/mathtranslations-translation-template.tex`，或用指南上的最新官方模板。封面是否出现数译标识不跟随官方模板的默认图；
3. OCR、MinerU Markdown 或抽取出的 TeX 只是工作草稿。

原书编号与模板计数器冲突时，调整计数器或环境定义，使显示结果与对应的原书版本一致。不要在正文里硬写可见编号。

## 引擎与基础版面

当前模板要求：

- **XeLaTeX**，不是 pdfLaTeX。完整构建是 `xelatex → xelatex → biber → xelatex → xelatex`。项目会写出 `.idx` 时，在最后一次 `xelatex` 之前立刻插入 `texindy`（配 `LC_ALL=C`）。只调用一次 `xelatex` 无法解决目录、交叉引用、biblatex 参考文献或术语索引。`tools/build.sh` 是书籍项目的可选驱动脚本。项目里已经有 `bash tools/build.sh full` 且执行上述序列时，就用它。本仓库不包含这个脚本，也不需要它。不要另造替代品。见 [workflow.md](workflow.md)。
- `mathtranslation.cls` 包装的是 **`ctexbook`** —— 所以 `\part`/`\chapter`/`\section`/`\subsection` 是真正的原生层级。不要用 `\section` 冒充章节（v1.2 的旧做法）；直接用 `\chapter`。
- `tikz-cd` 用于交换图和箭头-节点数学图。
- **Fandol** 中文字体：正文与例题用 Fandol Song，新引入的术语用 Fandol Kai，定理类正文用 Fandol Fang（通过 `\theoremfont`）。英文用 CMU Serif 或其他拉丁字体。
- A4 纸，用文档类的默认页边距；段落缩进 2 em，行距用文档类的设置。

## 公开接口（v3.x）

文档类公开以下命令；在 `main.tex` 里调用，不要自己重建这套机制：

```tex
\makecover                 % title page (uses the BookTitle*/Translator metadata)
\frontmatter               % Roman numerals; for 译者说明 / 前言 (\chapter*)
\makecontents             % table of contents
\mainmatter               % Arabic numerals; the book body
\appendix                 % switches chapter counters to letters A, B, C, ...
\makebibliography         % emits \chapter{参考文献} + prints biblatex entries
\printterminology         % emits \chapter{术语索引}; call once, last
```

`main.tex` 的最小形状：

```tex
\documentclass[
  BookTitleCN={...}, BookTitleEN={...}, OriginalAuthor={...},
  OriginalEdition={...}, OriginalPublisher={...}, OriginalYear={...},
  Translator={...}, ModelUsed={...}, BibStyle=numeric
]{mathtranslation}

\addbibresource{references.bib}   % biblatex is loaded by the class; do NOT \usepackage{biblatex} here

\begin{document}
\makecover
\frontmatter
\chapter*{译者说明}\addcontentsline{toc}{chapter}{译者说明}
\chapter*{前言}\addcontentsline{toc}{chapter}{前言}
\makecontents
\mainmatter
\include{chapters/ch01}
% ... chapters ...
\appendix
\include{chapters/chA}
\makebibliography
\printterminology
\end{document}
```

## 封面元数据

通过 `\documentclass` 选项设置元数据（文档类定义了 `\BookTitleCN`、`\BookTitleEN`、`\OriginalAuthor`、`\OriginalEdition`、`\OriginalPublisher`、`\OriginalYear`、`\Translator`、`\ModelUsed`、`\TranslationDate`；也可以用 `\renewcommand` 改写它们）。本仓库不再分发数译标识，默认流程不要往封面加它。数译标识本身不算可保留的项目封面图。只有用户明确要求保留某个非数译封面图时，才保留那一张；不要因此改外部项目里已经存在的非数译封面图。封面先打印出版者行，紧随其后是 `\Translator\ 翻译及重排` 署名行。版权与来源信息要准确。

## 术语约定

概念第一次正式引入时，用：

```tex
\newterm{stable-key}{中文术语}{English term}
```

稳定键必须唯一，且能安全用作标签。该命令把中文术语排成楷体，在括号里附上英文术语，并为术语索引记下首次出现的页码。首次引入之后，正常写中文术语。`\termcn{...}` 只用于刻意的视觉强调（不生成索引行）。用 `\addterm{中文术语}{English term}{页码文字}` 强制写入固定页码条目。文档末尾只放一个 `\printterminology` 调用。

## 语义环境

文档类提供以下环境（默认都**按节**编号，`X.M`）：

- `definition`, `lemma`, `theorem`, `corollary`, `proposition`, `remark` —— 仿宋正文；
- `example`, `problem` —— 宋体正文；
- `proof` —— 宋体，以 `\square` 结尾；
- `longproof` / `\longprooflink` —— 把长证明移到本节末尾，并给出可点击链接；
- `exercises` / `answers` —— 小节级的习题/答案配对，带回链。

保持原书的环境类型。用标签和真正的引用（`\autoref`、`\ref`、`\eqref`、`\cref`）。文档类提供了中文的 `\autoref` 和 `\cref` 名称。

### 把编号改成与原书一致

文档类默认全部按节编号，但多数印刷书的定理/问题/习题/图**按章**编号（`X.Y`），定义**按节**编号（`X.M.K`）。在 `main.tex` 里用计数器手术实现——不要改文档类：

```tex
% 定理/引理/推论/命题/注/例/问题 按章编号 (X.Y)
\counterwithout{theorem}{section}   \counterwithin{theorem}{chapter}
\counterwithout{lemma}{section}     \counterwithin{lemma}{chapter}
\counterwithout{corollary}{section} \counterwithin{corollary}{chapter}
\counterwithout{proposition}{section}\counterwithin{proposition}{chapter}
\counterwithout{remark}{section}    \counterwithin{remark}{chapter}
\counterwithout{example}{section}   \counterwithin{example}{chapter}
\counterwithout{problem}{section}   \counterwithin{problem}{chapter}
% definition 保持按节编号 (X.M.K)：不动
% 图按章编号 (X.Y)
\counterwithout{figure}{section}    \counterwithin{figure}{chapter}
% 正文穿插的 Question 环境（按章）
\theoremstyle{mtsong}\newtheorem{question}{问题}[chapter]
\crefname{question}{问题}{问题}
\makeatletter\MT@defautorefname{question}{问题}\makeatother
```

通过从编译好的 PDF 抽取文本来核对*实际*输出的编号（见下面的「常见陷阱」），不要相信 `exit code 0`。

## 行间公式、列表与引号

模板要求三种统一的排版习惯：

- 行间公式只能用 `align`、`aligned` 或 `align*` 环境；连排多个 `\[ \]` 块必须合并进同一个环境；
- 所有有序列表都用 `enumerate`；不接受手工编号；
- 中文双引号用 TeX 连字——开引号用两个重音符，闭引号用两个直撇号——绝不用 Unicode 弯引号；
- 中文正文句子以 ASCII `.` 结尾（不用 `。`），与模板的标点策略一致。

审计脚本在 `mathtranslations` 配置下会标出连续的行间公式块、Unicode 弯引号、手工编号和零散的 `。`。

## 图

图的处理按下面的优先级，图必须**清晰**：

1. 原书 PDF 是干净的**矢量** PDF 时，从原件以高分辨率（400 DPI）重渲染图区并自动裁边——`pymupdf`（`fitz`）的清晰度完美，没有栅格模糊。书籍项目里已经有 `tools/figcrop.py` 时，用它定位每个 `Fig. N.M` 图注，裁出它的外接框，把白边裁掉，输出到 `images/fig/fig-X-Y.png`。本仓库不包含这个脚本，也不需要它。不要另造替代品。否则用 `pymupdf` 裁剪。
2. 简单图形用普通 TikZ 重画；交换图、态射图、范畴图、拉回图/推出图的正方形，以及类似的箭头-节点图，全部在 `tikzcd` 环境里重建——绝不用截图。
3. 遇到难办的裁剪（图注在图*下方*，或边界异常）时，只有书籍项目已经有覆盖表才把手工核验过的 `bbox` 传进去（有些项目把它放在 `tools/_figoverride.json`）。本仓库不包含这个文件，也不需要它。不要另造替代品。否则用 `pymupdf` 和核验过的 bbox 裁那幅图。

裁剪之后，重新指向每个 `\includegraphics`。书籍项目里已经有 `tools/rewire_figures.py` 时就用它（先备份 `chapters/`）。本仓库不包含这个脚本，也不需要它。不要另造替代品。否则自己重新指向图片。要把真正的图注 `Fig. N.M` 与只是以 "Figure N.M …" 开头的说明段落区分开。

## 常见陷阱（踩坑换来的）

- **换模板后残留的辅助文件。** 大幅改动文档类或 `main.tex` 后，删掉 `main.aux`、`main.toc`、`main.out`、`main.bbl`、`main.bcf`、`main.run.xml`，干净重建。旧模板版本留下的 `.toc` 可能含条件标记（例如 `\InAppendixToctrue`），新文档类没有定义它，第一遍编译就会以 `! Undefined control sequence` 崩掉。
- **不要重复加载 biblatex。** `mathtranslation.cls` 已经按 `BibStyle`/`BibFile` 选项加载了 biblatex。在 `main.tex` 里再加 `\usepackage{biblatex}` 会引起选项冲突或重复加载错误。只调用 `\addbibresource`。
- **文档类版本漂移。** v1.2 用 `\section` 冒充 `\chapter`，定义按小节编号；v3.x 是真正的 `ctexbook`。在假定环境名、编号方式或公开宏之前，先检查用户提供的 `.cls`（用 `grep` 找 `ctexbook`、`\newtheorem` 和那些公开命令）。文档类定义了 `problem`，但**没有**定义 `question`；在 `main.tex` 里定义 `question`。
- **从 PDF 核对编号，不要信退出码。** 编译干净也可能带出错误编号（例如多出一层的三级 `问题 1.4.1`）。用 `pymupdf` 抽取文本，断言 `定义 X.M.K`、`定理 X.Y`、`图 X.Y` 这些模式，再宣布完成。
- **前后置部分的顺序。** 术语索引和参考文献必须排在 `\appendix`/`\mainmatter` 之后，顺序要对；`\printterminology` 字面上是最后一次调用。

## 落地步骤

1. 保留一份用户提供的 `mathtranslation.cls` 原件副本，供对比。
2. 没有提供文档类时，向用户要书籍项目的 `mathtranslation.cls`。单文件 ctexart 模板则复制 `assets/mathtranslations-translation-template.tex`。采用指南上的最新官方模板时，复制排版所需文件，但不要复制其中的数译标识；若项目副本封面依赖该图，就在副本里去掉或关掉这处封面图。不要修改仓库里这份母版，也不要改官方压缩包。项目特有的改动写在副本里、`main.tex` 里，或 `mycommand` 风格的前导文件里。
3. 原样编译项目一次，建立基线。
4. 换掉全部封面元数据，保留 `\Translator 翻译及重排` 署名行。
5. 导入原书结构；按上面的办法重映射计数器，与该版本对齐。
6. 只有项目里已经有 `tools/figcrop.py` 时才用它裁图；否则用 `pymupdf`。重新指向 `\includegraphics`。本仓库不包含这个裁图脚本，也不需要它。不要另造替代品。
7. 每个进索引的概念只用一次 `\newterm`；长证明与习题-答案的链接对保持平衡。
8. 行间公式用 `align` 系环境排版，有序列表用 `enumerate`，中文引号用 TeX 连字。
9. 把 `\printterminology` 放在最后；跑完整构建（`xelatex → xelatex → biber → xelatex → xelatex`，有 `.idx` 时在最后一轮前加 `texindy`）；把生成的 PDF 与原书 PDF 和预期编号都对比。只有书籍里那个 `tools/build.sh full` 已存在且实现上述序列时才用它。本仓库不包含它，也不需要它。不要另造替代品。否则从 `PATH` 或 `TEXLIVE_BIN` 跑这个序列，或用 `skills/mathtranslation-build-verify/scripts/build_and_check.py`。
