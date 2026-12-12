---
name: mathtranslation-cls-v31-upgrade
description: "把中文数学译稿从旧版 ctexart mathtranslation 模板（v1.x）迁移到 mathtranslation.cls v3.x（ctexbook，kvoptions）。涵盖标题层级重映射、公式编号连续化、共享定理计数器，以及 PDF 回归检查。类文件由项目提供；仓库附带的 ctexart 模板仍留在 assets/。"
agent_created: true
---

# 迁移到 mathtranslation.cls v3.x

旧模板包装 ctexart，用 `\section` 充当章。`mathtranslation.cls` v3.x 包装的是 ctexbook。只换一行类声明，编译能过，但编号会全变。类文件不在本仓库里。项目没有提供时，向书籍项目要这个文件，不要自造类。仓库附带的 ctexart 文件是 `assets/mathtranslations-translation-template.tex`，那是旧模板，不能代替类文件。

旧样式的特征：`\ChapterSectionLabel`、`\sectionbreak`、`mybibliography`、没有 `\chapter`、`ctexart`。比较类文件前先把换行统一（`\r\n` → `\n`）；每行差一个字节的原始哈希差异就是换行符。

## 类声明行

```latex
\documentclass[BookTitleCN={...},BookTitleEN={...},OriginalAuthor={...},
  HeadingFont=hei,Biblatex=true,BibStyle=numeric-comp]{mathtranslation}
```

`Biblatex=false` 走 bibtex 和 `thebibliography`。v3.x 没有 `mybibliography`。类没有加载的宏包要保留，例如 `esint`。类已经加载 biblatex 时，不要再写 `\usepackage{biblatex}`。

## 标题

因为旧的 `\section` 实际渲染成章，层级要整体下移一级，目录同样下移：

| 旧 | 新 |
| --- | --- |
| `\section`, `\section*` | `\chapter`, `\chapter*` |
| `\subsection` | `\section` |
| `\subsubsection` | `\subsection` |
| `\addcontentsline{toc}{section}` | `\addcontentsline{toc}{chapter}` |

先替换最长的命令，否则 `\subsection` 会变成 `\subchapter`。然后对新文件应用反向映射，与备份做 diff，必须能还原出原来的字节。注释里的命中也要计数，这样往返替换才是精确的。

## 编号

ctexbook 按章给公式编号。旧模板是连续编号：

```latex
\makeatletter
\@removefromreset{equation}{chapter}
\renewcommand{\theequation}{\arabic{equation}}
\makeatother
```

把 `\numberwithin{X}{section}` 改成 `{chapter}`，否则编号会变成 `n.m.k`。

`\newtheorem{proposition}[theorem]{命题}` 不会创建 `\c@proposition`，而 hyperref 仍然会求值它。重建定理环境后，补上 `\let\c@proposition\c@theorem`（每个别名同样处理）。

重定义定理不会移除 `\@addtoreset{theorem}{section}`。层级重映射之后 `\section` 变成了 subsection，计数器会在每个 subsection 重启。对每个计数器都要写 `\@removefromreset{theorem}{section}`。不要清空 `\cl@section`，它同时保存着书自己的重置设置。

## 后置部分

没有 `\appendix` 时，`\printterminology` 里的 `\chapter{术语索引}` 是带编号的。在这一次调用里局部让 `\chapter` 变成无编号章，但仍写入一行目录。若已有 `\appendix`，类默认行为已经正确。

```latex
\makecover
\frontmatter
\mainmatter
  \chapter{...}
\appendix          % when the book has appendices
\makebibliography  % class command; do not load biblatex again
\printterminology  % last
```

类里没有 `\makebibliography` 时，用 `\chapter*{参考文献}` 和 `\printbibliography`。

## 核对

完整 XeLaTeX 构建。最后一次日志：0 error（`^!` 和 `file.tex:line:` 都要为 0）、0 undefined reference。用 `pymupdf` 把新 PDF 与替换前的 PDF 对比：标题顺序、公式标签多重集、定理编号、图数量、引用数量，以及 `\u22c4` 环境结束符的计数。比较标题前先去掉空白，否则脚注看起来像多出来的标题。真正的黑体标题字体和不同的章标签是有意为之。

`python` 和 `xelatex` 从 `PATH` 或 `TEXLIVE_BIN` 取。保留每个文件原有的换行。

本技能不附带脚本。层级重映射就是一遍正则替换，加上前面说的反向 diff。
