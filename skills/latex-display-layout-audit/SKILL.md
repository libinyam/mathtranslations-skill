---
name: latex-display-layout-audit
description: Audit display-math layout in a re-typeset LaTeX math book against the original PDF, then repair over-wrapped formulas, fake alignment, nested displays, and spaced hyphens inside \text, without changing any equation number.
agent_created: true
---

# 行间公式版面

先看原书那一页，再改源码。编号是红线：改版面不得改变 `\newlabel` 的个数和编号。

页码偏移在这一本上测量。正文页印刷 folio 为 `F`，PyMuPDF 的 0-based 索引为 `I`，则 `offset = I - F`。再测一页；两页不一致就不要用单一常数。罗马文前页另算。文本层只用来定位，断行和居中以渲染为准。当前模型若不能看图，改用行数、行中心和字体名，并在报告里写明没有目视核对。

几何上只看三件事：原书几行、行中心是否落在该页正文块中心、字形是不是原书那个（例如 `\Re` 与斜体 `Re`）。中心在该 PDF 上量，不要套用另一开本的磅值。

## 步骤

1. 用公式里的独特片段在 `chapters/*.tex` 和原书文本层里定位。
2. 扫描：

```bash
python <this-skill>/scripts/scan_layout_oddities.py [chapters_dir]
```

(A) 显示环境套显示环境，命中少，但是否真错要逐处渲染。(B) 编号环境全是 `\notag`，多为合法推导，抽查，不批量改。行首 `&` 的启发式区分度太低，不用。项目自己的显示环境名用 `MT_EXTRA_DISPLAY_ENVS`（逗号分隔）。

3. 改写时先数编号：

| 原块 | 做法 |
| --- | --- |
| 每行都有 `\notag` | 可改成居中的 `\[ ... gathered ... \]` |
| 有 `\label`，或有的行会编号 | 只调整断点，不改环境结构 |
| 混合 | 改完后编号行数必须等于原来的编号个数 |

假对齐通常是 `align` 里用 `&\quad` 做悬挂缩进。原书若是居中，就改成居中，行数按原书。嵌套环境不要并进外层 `align`，否则列宽会把整行推出版心。

4. `\text` 里的 ` - ` 先对照原书是连字符还是破折号，再跑 `scripts/fix_hyphen_spacing.py`。它会备份并保留文件原有的换行。

5. 完整 XeLaTeX 构建（根技能的序列）。最后一次日志里 `^!` 和 `file.tex:line:` 都是 0。改动前后 `main.aux` 的 `\newlabel` 条数与编号不变。页码若因此移动，且书籍项目里已经有索引重定基脚本（有的项目叫 `rebase_index.py`），再跑那个脚本。本仓库不包含它，也不需要它。不要另写一个替代品。

不确定的记号（一种花体是否该全改）先拿出证据，问用户。看完整行，不要用截断后的 `\nota` 判断有没有 `\notag`。
