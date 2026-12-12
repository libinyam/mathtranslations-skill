---
name: latex-translation-fidelity-audit
description: "审计重排版的中文 LaTeX 译稿对原书的忠实度。先做结构检查（缺节、裸交叉引用、印出编号与 hyperref 锚点的陷阱、习题标题、未翻译的标题），再做词汇与数学检查（算子宏、花体、残留英文、数学簇）。用于最后一遍审校，或读者报告错误时。"
agent_created: true
---

# 译文忠实度

任何数学比对之前，先做成本低的结构检查。缺掉的节对词汇扫描器和干净构建都是隐形的。

下面的脚本用 `python` 运行，前提是它在 `PATH` 上。读取 PDF 文本需要 `pymupdf`。扫描器写成文件；不要通过 `python -c` 或 shell heredoc 传 LaTeX 正则。

## 结构

1. **章节对齐。** 按章统计 `\section`，与原书目录对照。`scripts/section_parity.py <project> [--expect "I=6,II=5"]`。整节缺失时，两个 PDF 看起来都还是完整的。
2. **裸交叉引用。** 裸写的 `§VI.7.2`、`习题~VI.6.5`、`[VI.6.16]` 印出正确的数字，却没有任何链接。`scripts/aux_number_map.py` 写出印出编号映射；先 `scripts/xref_bare_scan.py <project> report`，再 `apply`。
3. **取印出编号，不取锚点。** 在 `\newlabel{name}{{7.4}{118}{...}{theorem.6.4}{}}` 里，第 1 个字段（`7.4`）才是页面上印出来的。第 4 个字段是 hyperref 锚点；它的第一个整数常常是章号，只有章号与节号相同时才与第 1 个字段一致。按花括号解析（第 3 个字段可能含 `\texorpdfstring`）。跳过 `<label>@cref`。用锚点里的计数器名区分定理与习题，不要看数字的形状。
4. **归属判断。** `§` / `\S` → 节或小节。前面有 习题 / Exercise / 定义 / 定理 → 对应那一类。在 `[...]` 里 → 习题，再与原书核对混合括号。节引用写成 `\ref{label}`（章号已在编号里）。定理和习题引用保留字面章前缀 `VI.\ref{label}`，因为它们印出的编号不含章号。
5. **习题标题与英文标题。** 本该以习题标题结尾的节，可能用了带星号的标题、居中加粗的一行、裸 `\addcontentsline`，或者根本没有标题。锚点修复见 `latex-bookmark-anchor-audit`。另外用 `grep -n '^\\section{[A-Za-z]'` 查未翻译的标题。以数学开头的标题不算命中。
6. **无声丢失。** 日志里的 `Missing character` 必须是 0（索引行间公式里裸露的 `≥` 会消失）。日志实际输入的 `.ind`（`grep -o '(\./<job>[a-z0-9-]*\.ind'`）必须是 `texindy` 写出的那个文件。xindy 会缩进 `\item`；用 `'^ *\\item'` 统计。新增标签后，要求最后一次日志里 0 未定义引用，添加前先 grep 重复的标签名。FandolFang 定理正文里的 `\textbf` 没有粗体字形；中文强调改用 `\emph`。

## 词汇与数学

| 检查 | 脚本 | 保留 |
| --- | --- | --- |
| 用 `\operatorname{Fr}` / `{N}` 代替项目里的 `\Frob` / `\Nm` | `operator_macro_scan.py` | 不要新增 Hom, Aut, Res, ord, Tr, Art |
| `\mathfrak` 字母计数，整本对整本 | `fraktur_audit.py <orig.md> <trans dir>` | 只出现一次的缺口通常是 OCR 造成的（`\mathfrak{K}(s)` 对 `\Re(s)`）。用 `show_context.py` |
| 定理 / 引理 / 证明 / …… 仍是英文 | `residual_english_scan.py` | 跳过注释、参考文献、`\erratum` 和标题 |
| 数学簇 | `math_cluster_audit.py` | 只做抽查。OCR 包起来的数学很少 |

按局部提取数学（`$...$`、`\[...\]`、`\(...\)`）。全局统计 `$` 的配对会失败，因为 `\erratum` 和嵌套的行间公式会让文件失衡。只有当一个数学簇带有数学信号、且长度 ≥ 3 的英文单词不足三个时才留下它。

按节标题和定理陈述比对，不按页码。章首是对齐的；章内译文会重排。用 `scripts/extract_pdf_text.py` 定位一章，再顺着节走。

次数与指数上的错漏（Lubin–Tate、互反性、Pell 方程）不是一张固定清单。grep 源文实际印出的形式，包括项目已决定采用的勘误。

## 收尾

按根技能的序列做完整 XeLaTeX 构建。要求最后一次日志里 0 error（`^!` 和 `file.tex:line:` 都是 0）、0 未定义引用、0 `Missing character`。保留该文件原有的换行。扫描所有 `.tex`，不只是 `chapters/ch*.tex`。
