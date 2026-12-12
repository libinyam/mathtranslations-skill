---
name: pdf-scanned-ocr-bookmark
description: >-
  用命令行 OCR 引擎给扫描 PDF 加一层不可见文本层，
  再用这层文本生成书签。当 get_text() 为空、而 PDF
  需要检索和目录时使用。Foxit 和 Adobe 的 OCR 只能图形界面操作。
  这里不附带 Windows WinRT OCR。
agent_created: true
---

# 扫描 PDF，然后加书签

如果 `page.get_text()` 已经返回文本，就不要做 OCR。解析文本层，按 `math-pdf-bookmark` 执行。

书籍项目可能已经有 OCR 流水线，名为 `ocr_batch.py`、`winocr.ps1` 或类似名字。只有该项目本来就有时才用它。本仓库不包含这些文件，也不需要它们。不要另造替代品。否则用本机已安装的命令行引擎（本方法以 RapidOCR 为准编写）。Foxit 的 OCR 插件和 Acrobat 的 OCR 没有可脚本化的批处理。

## OCR

用 PyMuPDF 渲染并逐页识别。用 `render_mode=3`（不可见）写入文本，并选用本机存在的 CJK 字体。另写一个旁挂文件（`===== PAGE n =====`）供目录解析使用。缓存结果，只重跑文本为错误标记的页面。本次运行报告没有 OCR 错误之前，不要替换原文件。

RapidOCR 的默认设置会占满所有核心。显式设置 `intra_op_num_threads`（2 是合理起点），`inter_op_num_threads` 设为 1，否则多个 worker 并不会更快。

渲染 DPI 要与扫描件匹配。`native_dpi = image_width / (page_width_pt / 72)`。当 `page_width/72*150 ≥ 1000` 时用 150；否则把原生 DPI 限制在 200–300。小页面上固定用 150 会悄悄降低扫描分辨率。

Windows OCR（`Windows.Media.Ocr`，语言 `zh-Hans-CN`）是本地 ONNX 运行时加载不了时的外部备选。它不属于本仓库，本仓库也不需要它。如果书籍项目已经有生成它的脚本，有用的记录形式是每个识别行一行：`y`、`x0`、`x1`、`h`、`text`，单位为 PNG 像素，且要先落实每行的词，再读它们的矩形。不要另造这个脚本。

## 书签

印刷页到 PDF 页的换算是 `pdf − printed`，在正文页上实测。罗马数字前置部分不遵循这个常数。页码以正文标题为准，标题与顺序以目录列表为准。

`set_toc` 的条目是 `[level, title, page, top]`。`top` 是浮点数：距页顶的点数。dict 是死目标（`page = -1`）。像素 `y` 按产生它的那次渲染用 `72/dpi` 换算。

目录行是彼此分离的 span（编号、标题、页码），按 y 聚类。要求至少两个点引导字符。若一段既没有目录/Contents 标题带，也没有至少一半条目带页码，就整段丢弃。目录只有标题没有页码时，从上一个已解析的页面往后找。

忽略页面顶部和底部几个百分点内的行（书眉和页码）。不要在目录页里搜索正文标题。

## 检查

`get_toc()` 没有越界页码，页码单调，中间页有文本。只有零 OCR 错误之后才把结果覆盖到原文件；有 worker 仍在写该文件时绝不能覆盖。
