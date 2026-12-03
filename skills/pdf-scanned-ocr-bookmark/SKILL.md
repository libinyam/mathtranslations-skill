---
name: pdf-scanned-ocr-bookmark
description: >-
  Add an invisible text layer to a scanned PDF with a command-line OCR engine,
  then build bookmarks from that text. Use when get_text() is empty and the PDF
  needs search and a table of contents. Foxit and Adobe OCR are GUI-only.
  Windows WinRT OCR is not shipped here.
agent_created: true
---

# Scanned PDF, then bookmarks

If `page.get_text()` already returns text, do not OCR. Parse the text layer and follow `math-pdf-bookmark`.

A book project may already have an OCR pipeline named `ocr_batch.py`, `winocr.ps1`, or a similar name. Use it only if that project already has it. This repository does not include those files and does not need them. Do not invent a substitute. Otherwise use a command-line engine already installed (RapidOCR is the one this method was written against). Foxit's OCR plugin and Acrobat's OCR have no scriptable batch.

## OCR

Render with PyMuPDF and recognise each page. Insert the text with `render_mode=3` (invisible) and a CJK font that exists on this machine. Write a sidecar (`===== PAGE n =====`) for the contents parse. Cache results and rerun only pages whose text is an error marker. Do not replace the original until the run reports no OCR errors.

RapidOCR's defaults use every core. Set `intra_op_num_threads` explicitly (2 is a sane start) and `inter_op_num_threads` to 1, or several workers do not go faster.

Match render DPI to the scan. `native_dpi = image_width / (page_width_pt / 72)`. Use 150 when `page_width/72*150 ≥ 1000`; otherwise clamp the native DPI to 200–300. A fixed 150 on a small page silently downsamples the scan.

Windows OCR (`Windows.Media.Ocr`, language `zh-Hans-CN`) is an external fallback when a native ONNX runtime cannot load. It is not part of this repository, and this repository does not need it. If the book project already has a script that emits it, the useful record is one line per recognised line: `y`, `x0`, `x1`, `h`, `text`, in the PNG's pixels, with each line's words materialised before their rectangles are read. Do not invent that script.

## Bookmarks

Printed page to PDF page is `pdf − printed`, measured on body pages. Roman front matter does not follow that constant. Prefer the body heading for the page, and the contents list for title and order.

`set_toc` entries are `[level, title, page, top]`. `top` is a float: points from the top of the page. A dict is a dead destination (`page = -1`). Pixel `y` converts by `72/dpi` of the render that produced it.

Contents rows are separate spans (number, title, page), clustered by y. Require at least two dot-leader characters. Reject a run that has neither a 目录/Contents banner nor page numbers on at least half its entries. When the contents has titles and no page numbers, search forward from the last page already resolved.

Ignore lines in the top and bottom few percent of the page (running heads and folios). Do not search the contents pages themselves for a body heading.

## Check

`get_toc()` has no out-of-range page, pages are monotonic, and a middle page has text. Copy the result over the original only after zero OCR errors, and never while a worker is still writing that file.
