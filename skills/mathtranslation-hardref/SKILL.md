---
name: mathtranslation-hardref
description: "把中文数学译稿中的硬编码引用改成可点击的交叉引用。覆盖定理与公式的正文表述（定理 3.4、方程 (22)）以及裸印刷编号（(2.3)、§VI.7.2、跨章引用）。在完整构建之后使用：这些字符串应改写为 \\ref 或 \\eqref。编号必须取自 \\newlabel 的第 1 个字段，且只有唯一候选时才转换。"
agent_created: true
---

# 硬编码引用

只有当某个标签同时具备该印刷编号、正确的类型和正确的章节范围时，才把印刷编号改成链接。其余情况保持字面写法。

`mathtranslation.cls` v3.x 就是 ctexbook。定理编号取决于该文档类和 `main.tex` 实际设置的方式（通常按章，定义有时按节）。用项目自带的 `\ref` / `\eqref` / `\autoref` / `\cref`。先读文档类，再假定宏名。

## 对照

在 `main.aux` 中，`\newlabel{lab}{{PRINTED}{page}...{counter.a.b}{}}` 的第 1 个字段是印刷编号。锚点的第一个整数常常是章号，因此不是印刷编号。跳过 `@cref` 行。解析嵌套花括号。

类型按以下顺序判定：显式的 `§` 或 `\S`；前置的定义/定理/命题/引理/推论/注/例；前置的习题/练习；同一行的 `[...]` 提示（通常是习题）；附近的 `\ref{ex:`；否则依次是节、定理、习题。混合的括号要对照原文判断。

已含章号的节号改成普通 `\ref`。省略章号的定理号和习题号保留字面的章前缀：`VI.\ref{label}`。

替换编号本身，不替换前缀；否则已在匹配范围之外的 `§` 会被重复一次。

## 用哪个脚本

`scripts/convert_hardrefs.py` 是旧的 ctexart / `part*.tex` 转换器。它生成 `\thmref` 风格的宏。默认只做试运行；只有项目里已有这些宏时才用 `--apply`。`MT_ROOT`、`MT_PART_GLOB`（默认 `part*.tex`）、`MT_GF_PARTS`（共享计数器的文件，按 `main.tex` 中的顺序）、`MT_AUX`。

`scripts/convert_bare_refs.py` 是处理裸 `(2.3)` / `见 3.25` 的书类转换器。默认试运行；`--go` 才写文件。它按章读取 aux。括号里的单个整数常常是 `\tag`，不是定理：不要动。没有标签的手工编号项用 `\phantomsection\hypertarget{item:<chap>.<N.M>}{}` 和 `\hyperlink`，不要新建会改变粗体行的 `\label`。必须写 `\phantomsection`，否则链接会复用上一个锚点。

文中的 "p. N" 改成指向真实标签的 `\pageref`，或在目标句处新建 `\phantomsection\label{pg:...}`。不要改指 `\erratum` 注记或别的书的页码。

跨章的 `(II, § 1)` 使用项目的节标签。把*本书*的章号统一成标题印出的样式，并加上链接。另一本书的章号样式按原文写法保留。扫描前先屏蔽注释；文件头注释不是引用。

## 保持不变

- 译者注中的示例文字（`如``定理 3.4''`）。
- 译稿不使用的编号体系，包括在人工补上标签之前没有标签的陈述。
- 正文里指错环境的用词。这是编辑取舍：要么保留该词并指向真实标签，要么修好环境。不要猜。

## 收尾

完整 XeLaTeX 构建。最后一次日志：0 error（`^!` 与 `file.tex:line:` 都为 0）、0 undefined reference、0 multiply-defined。可见文字不变，只是变成了链接。aux 里不出现 `\hypertarget`。重跑 `scripts/audit_latex.py --profile mathtranslations`，硬编码引用警告应减少。

保留每个文件原有的换行。计数器跨 `\input` 按 `main.tex` 中的顺序累加；不要只模拟单个文件。
