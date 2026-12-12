---
name: latex-bookmark-anchor-audit
description: >-
  修复 PDF 书签与目录锚点，使点击落在标题上。当书签跳到错误位置、
  当带星号的标题与 \addcontentsline 配对、
  或当每个节都应配习题条目时使用。
  原因是带星号的标题不创建 hyperref 目标。
agent_created: true
---

# 书签锚点

带星号的标题（`\subsection*{习题}`、`\section*{Bibliographie}`）不调用 `\refstepcounter`，也不定义目标。紧随其后的 `\addcontentsline` 会继承 `\@currentHref`，于是 `.toc` 里存的是借来的锚点（`theorem.5.20`），而印刷页码仍然正确。

标准顺序：

```latex
\subsection*{习题}
\phantomsection
\addcontentsline{toc}{subsection}{习题}
```

`\phantomsection` 要放在标题**之后**。放在它前面时，标题一旦挪到下一页，锚点就留在上一页。目录页码仍然正确；书签会早一页。

这种情况下，健康的 `.toc` 锚点形如 `section*.N`。`theorem.*`、`proof.*`、`subsection.*`、`paragraph*.*` 都是借来的。

以上形状都要改成上面那三行。如果块的上方紧邻处已经有 `\phantomsection`，就把它吸收进来，这样第二次运行不会重复添加。本技能不附带规范化脚本；直接改这一块，或让项目运行自己的幂等改写，并确认试运行报告没有待改内容。

| 形状 | 缺什么 |
| --- | --- |
| 带星号的标题，后接 `\addcontentsline` | 锚点 |
| 只有带星号的标题 | 锚点和目录条目 |
| `\begin{center}\textbf{...}\end{center}` | 锚点、目录条目和标题命令 |
| 没有标题的 `\addcontentsline` | 锚点和标题 |
| 标题和 `\addcontentsline` 在同一行 | 锚点；拆成三行 |

当每一节都以习题册结尾时，这些块的数量等于该章中 `\section` 的数量。数量对不上，说明有一个习题册的标题从未设置。添加之前先查原书。

## 检查

```python
import pymupdf
toc = pymupdf.open("main.pdf").get_toc(simple=False)  # level, title, page, dest
```

在正文页上测本书的偏移（`offset = index − folio`）。把书签页码与印刷页码加该偏移作比较。`bookmarksnumbered` 的标题含编号，所以用 `in` 匹配。章是 1 级，`\section` 是 2 级，`\subsection` 和习题册是 3 级。可用的目标必须有真实页码。`dest["to"]` 是 PDF 坐标，原点在左下；在 A4 上标题靠近页顶，不靠近页底。

把改动写进文件，不要用 `python -c` 一行命令。保留文件原有的换行（可能是 `\r\n`）。然后按根技能执行完整 XeLaTeX 构建：只跑一遍仍会显示旧锚点。若查看器正打开着 `main.pdf`，写入会失败；把它关掉。

本技能不附带脚本。
