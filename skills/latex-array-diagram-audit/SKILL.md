---
name: latex-array-diagram-audit
description: Audit diagrams in a LaTeX math translation against the original PDF. Convert array diagrams to tikzcd, and check existing tikzcd blocks for arrow direction, row order, and missing zero rows. Use when diagrams were not drawn with tikzcd or arrows may be backwards.
agent_created: true
---

# 交换图

先渲染原书和译稿的同一页，再改。数学内容搜不到（字体被拆开），用 `main.aux` 的印刷页定位，再加上在这一本上测得的偏移：`index = folio + offset`（0-based）。陈述和证明里的图经常不在同一页。

当前模型若不能看图，用 `page.get_drawings()` 和源码，并在报告里写明没有目视核对。

## 常见真错误

1. 行序颠倒。
2. 少一整行或一整列（零行、商行）。
3. 正合列少了前导或末尾的 `0`。
4. 单射、满射、等号被画成普通箭头。分别用 `hook`、`two heads`、`equal`。

域塔、素理想链、菱形图常常是没有箭头头的直线。相关竖向笔画若只有 `l`、没有短斜向箭头头，译稿的 `no head` 是对的，不要改。

`array` 里用 `\Big\downarrow` 和 `\xrightarrow` 拼的图，改成矩形 `tikzcd`，标签逐项保留。空行会使节点不存在，对角箭用 `\ar[ddl]` 这类跨格方向。`"label"` 在箭头一侧，`"label"'` 在另一侧。

正合列的顶行和底行放零；顶行的零画向下的箭，底行的零不画。行首 `0 \ar[r]`，进入末列零用 `\ar[r]`。

## 哪些 array 要改

列出 `\begin{array}`。方阵、带竖箭的两行图、域塔是交换图。单行公式、滤列、写成文本的长正合列可以留下。

## 验收

完整 XeLaTeX 构建（根技能的序列；有 `.idx` 才加 `texindy`，且 `LC_ALL=C`）。0 error、0 undefined reference、0 multiply-defined。然后渲染改过的页。

同一文件的替换串行做。批量替换时每处断言只出现一次。写回时保留该文件原来的换行。新宏加在 `main.tex`，不改 `mycommand.sty`。本技能不附带脚本。
