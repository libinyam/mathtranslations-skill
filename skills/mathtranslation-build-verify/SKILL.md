---
name: mathtranslation-build-verify
description: "编译 LaTeX 文档，并证明 PDF 是对的，而不只是日志没有报错。当 .tex 或 .cls 的改动必须验证、当排查一个报错、当检查字体、交叉引用、目录、术语索引时使用。完整构建是 XeLaTeX：xelatex、xelatex、biber、xelatex、xelatex；只有在存在 .idx 时，才在最后一次之前用 C locale 跑 texindy。"
---

# 构建与验证

`mathtranslation.cls` 和 `tools/build.sh` 属于书籍项目，前提是该项目已经有它们。本仓库不包含这两个文件，也不需要它们。不要自造类文件或构建脚本。如果项目已经有构建驱动脚本且它执行的是下面的序列，就用它。否则：

```bash
python <this-skill>/scripts/build_and_check.py <project_dir>
```

`xelatex`、`biber` 和 `texindy` 来自 `PATH`，或来自 `TEXLIVE_BIN`。job 名默认为 `main`（`MT_JOB`）。Python 就是 `python` 解析到的那个；检查 PDF 需要 `pymupdf`。

## 完整构建

用 XeLaTeX，不用 pdfLaTeX。序列与根技能相同：

```text
xelatex → xelatex → biber → xelatex → xelatex
```

若存在 `<job>.idx`，把下面这条紧接在最后一次 `xelatex` 之前插入。`texindy` 在 UTF-8 locale 下以 2 退出，之后 LaTeX 会静默复用旧的 `.ind`：

```text
LC_ALL=C LANG=C LC_CTYPE=C texindy -M texindy -I xelatex -C utf8 <job>.idx
```

省略 `biber`（当没有 `.bcf` 时），省略 `texindy`（当没有 `.idx` 时）。以**最后一次** `xelatex` 为准。保留 `-file-line-error`。项目路径含非 ASCII 字符时不要传 `-output-directory`（会报 `I can't write on file main.log`）；把工作目录设成项目目录再构建。

`build_and_check.py` 把判定打印到标准输出，并写入 `_build_report.txt`。只有同时满足下面全部条件时，才给出 `CLEAN` 并以 0 退出：每一次实际执行的 `xelatex`、`biber`、`texindy` 返回码都是 0；本次构建写出了最终的 `<job>.log` 和 `<job>.pdf`；最后一次日志里的问题计数全是 0。某一步非零退出时，输出会写明步骤名和退出码。最终日志或 PDF 缺失，或时间戳早于本次构建，都判失败，不能拿旧文件当成功证据。中间几遍 `xelatex` 里常见的引用未解析是警告，XeLaTeX 仍以 0 退出，不当成步骤失败；`-interaction=nonstopmode` 遇到真正的错误仍会返回非零。

`imakeidx` 提示再跑一次 xelatex 是时间戳噪声：每一遍都会重写 `.idx`。对 `.idx` 求哈希，重跑 `texindy`，对 `.ind` 求哈希。`.ind` 哈希不变说明索引已经一致。

`.ind` 的文件名必须是日志里输入的那个（`(./main-main.ind`，即 `imakeidx` 下的默认索引）。写到别的名字的文件永远不会被读，印出来的索引一直是旧的。

## 日志

在最后一次日志上数这两种模式。在 `-file-line-error` 下，`./ch04.tex:665: Missing } inserted.` 前面没有 `!`。

- `^! ` 和 `\.(tex|cls):[0-9]+:` —— 两者都必须是 0
- `Missing character` —— 0。在 `fontset=none` 时这意味着字形消失
- 最后一遍出现 `undefined` —— 0
- `Font shape ... undefined` —— FandolFang 定理正文里的中文 `\textbf` 回退到了常规字重。改用 `\emph`。在 PDF 里确认该段字体（`FandolHei-Bold` 还是 `FandolFang-Regular`），不要靠肉眼

`Overfull` / `Underfull` 会报出来。它们不能代替上面那些检查。

## PDF

渲染几页（封面、一个正文页、目录、末页），用 `pymupdf` 读文本。若当前模型无法查看 PNG，就说明这一点，改用 `get_text` 和字体名。检查目录条目是否带编号、交叉引用是不是 `??`、术语索引有没有页码。默认封面不应出现数译标识。只有用户明确要求保留某个非数译封面图时，才确认该图能解析。

书签：带星号的标题加 `\addcontentsline` 会借用上一个锚点，除非 `\phantomsection` 位于标题**之后**。在 XeLaTeX 下，`bookmark` 宏包可能不再重写 `.out`；删掉 `.out`，重新构建，确认它恢复。`\printindex` 之前需要 `\cleardoublepage\phantomsection`。细节见 `latex-bookmark-anchor-audit`。用 `doc.get_toc()` 验证，不要只看 `main.out`。

## 溢出行间公式

逐行量宽度（`\sbox` + `\the\wd`，导言区要与文档一致）。比版心宽的行在顶层关系符处断开。在 `aligned` 里，第一个 `&` 之前有一个宽单元格会把整列撑宽，所有行都受影响；内容要放在 `&` 之后。`\label` 和 `\tag` 留在断开之外，并 diff aux 里的编号，免得重新断行改变公式编号。

## 会改变诊断结论的坑

- `&` 写在 `aligned` 里的行末，且加载了 `mathtools` 时，若该单元格后面有顶层运算符，就会以 `Missing control sequence inserted` 报错。把 `&<content>` 写在一行里。不加载 `mathtools` 的探针复现不出这个错误。
- `\IfFileExists` 不搜索 `\graphicspath`。
- `\par` 在 `\titleformat` 参数里不是 `\long`，会报 `Paragraph ended before \ttl@format@ii`。
- `ctexbook` 已经把章前缀写进 `.toc`。再加一个 `\numberline` 会与之重叠。没有 `\maketitle`；重新定义之前先自己提供一个。
- 改用 `ctexbook` 后公式按章编号。项目需要连续编号时，用 `\counterwithout{equation}{chapter}` 恢复。
- `@` 在 `.cls` 里已经是字母。在那里执行 `\makeatother` 会破坏后面的内部命令。
- `xdvipdfmx: fatal: Unable to open "main.pdf"` 是查看器占着文件。重跑这一遍即可。

项目文件写成 UTF-8 且不带 BOM，保留各文件原有的换行。不要在生成的 `.ps1` 或 `.bat` 里放非 ASCII 路径。
