---
name: latex-eq-numbering-audit
description: >
  核对重排版 LaTeX 书籍的公式编号与原书是否一致，然后修掉不一致之处。当出现下列情况时使用：
  带编号的行间公式被压成行内；章首没有重置计数器；
  标签名与渲染出来的编号对不上；
  或者 (i)(ii)(iii) 这类罗马编号被印成了阿拉伯数字。
agent_created: true
---

# 公式编号与原书对照

对每一节的阿拉伯编号最大值做表决。某个来源的值是 0 表示没有数据，忽略。

| 来源 | 是什么 |
| --- | --- |
| A | 我们的构建：标签对 `main.aux`，外加对计数器的人工重数 |
| B | 结构化 OCR（按几何位置给出 `formula_number`），前提是项目里已有 |
| C | 第二份 OCR markdown。只作旁证；老扫描件丢掉大多数公式 |
| D | 原书 PDF 右边距的编号带 |

`CONFLICT`：所有有数据的来源彼此一致，却与我们印出的不一致。修。`layer-ok`：D 与我们一致。`layer-diff`：D 与我们不一致；去查，通常是分节边界或间隙过滤造成的。`agree`：全部一致。

不要从文本层读公式。右边距的编号过滤之后才可用。

## 我们的编号

标签常命名为 `eq:<Roman>.<section>.<n>`。名字里的数字是原书预期的编号；`\newlabel` 是我们实际印出的。检查脚本只认这一种模式。

```bash
python <this-skill>/scripts/audit_eq_numbering.py --aux main.aux
```

- 恒定的偏移（`rendered = name − 1`）说明前面少了一个带编号的公式。
- `1,2,3,…` 里出现断号，就是缺了一个编号。重复号往往是合法的 `(1')`。
- 标签名可以是稀疏的。如果名字从 `.1, .3, .4` 跳过去，原书的 `(2)` 被丢了。
- 正文里硬写的 `($4$)` 通常是被压成行内的公式。

本仓库没有计数器模拟器。按 `\begin{equation}` / `\tag` 在 `\input` 顺序重数，含重置，再与 aux 比对，然后才敢说「我们的编号」。

## 原书

在这个 PDF 上量编号带（`scripts/probe_eq_tags.py --pdf`）。默认切分位置是 `x0 ≥ 0.74 × page width`。真正的编号左侧与正文之间还约有 8 pt 的空隙；行内的 "(1)" 没有。

```bash
python <this-skill>/scripts/find_orig_page.py --pdf ORIG.pdf "phrase"
python <this-skill>/scripts/render_orig_strip.py --pdf ORIG.pdf FROM TO out.png --layout row
python <this-skill>/scripts/textlayer_eqseq.py --pdf ORIG.pdf [--data-dir DIR]
python <this-skill>/scripts/triangulate_eqnums.py --data-dir DIR [--strong]
```

`textlayer_eqseq.py` 保留带括号的编号，收尾符号可以是 `)`、`]` 或 `}`；空隙小于 8 pt 的编号被丢弃；并在某节起始页出现的第一个阿拉伯编号 `(1)` 处切分章节。若书籍项目里已经有 `_orig_struct.json` 和 `_ours_eqseq.json`，用 `--data-dir` 传进去。脚本写出 `_textlayer_eqseq.json`。表决时还会在已有 `_mineru_eqseq.json` 的情况下把它一起读入。本仓库不包含 B、C 和「我们的」JSON 的生成器，也不需要它们。不要另写替代品。

印刷页码偏移是 `index − folio`，在两个正文页上测得（`--offset`）。罗马文前页不适用。

`verify_sections.py` 每次比较一个 `CH.SEC`。传入 `--chapter-cmd` 和 `--section-cmd`，用于形如 `\ChapterMacro{ROMAN}{title}` 的宏。它不是普通的 `\section` 解析器。编号提取用的是书籍项目里的模块 `compare_eq_numbers`（`extract(pdf, xmin, page_indices) -> {page, num}`，`page` 从 1 开始），且只在该项目已经提供该模块时使用。本仓库不包含这个模块，也不需要它。不要另写替代品。没有该模块时脚本会停下；表决请用上面随仓库提供的脚本。

## 修法

- 缺失的带编号公式用 `equation` 恢复（原书给一段文字条件编号时，用 `minipage` 放进 `equation`）。
- 夹在阿拉伯编号之间的罗马编号 `(i)…(viii)` 不能推进阿拉伯计数器。用带星号的环境加 `\tag`。不带星号的环境里 `\tag` 仍会推进。
- 当重置只挂在 `\section` 上时，无编号的章首引言会继承上一个计数器。在章首重置。
- 原书不编号的公式改成 `\[ \]`，指向它的 `\eqref` 改成正文文字。也要核对下一页：最早的编号可能落在后一个印刷页上。
- 标签存在之后，`($1$)` 才能改成 `\eqref{...}`，前提是这一节里每个这样的字面量都指同一条公式。

`layer-diff` 多数是分节边界问题（第一个 `(1)` 读不出来，编号被算到上一节），或下一节起始页上丢掉的尾段，或间隙过滤器把贴着公式的编号滤掉，或 OCR 已经不再匹配。若几何 OCR 与我们一致，记录下来即可收工。

## 收尾

完整 XeLaTeX 构建。最后一次日志：0 error、无未定义引用。反复核对 aux 和表决结果，直到 `CONFLICT` 为空。公式编号本来就会改变 `\eqref`，页码会移动。若书籍项目里已经有索引重定基脚本，就再跑一次。本仓库不包含该脚本，也不需要。不要另写替代品。保留该文件原有的换行。
