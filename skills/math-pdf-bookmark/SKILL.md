---
name: math-pdf-bookmark
description: >-
  Add bookmarks that jump to a heading's vertical position, not the top of the
  page, for a folder of math PDFs. Text-layer files are parsed from span
  geometry. Scans need an invisible text layer first (see
  pdf-scanned-ocr-bookmark). Use when someone asks to bookmark a folder of PDFs.
---

# Bookmarks on existing PDFs

The destination is the heading's distance from the top of the page, in points. Follow the method below. A book project may already have a batch named `tlbmk.py`, `build_t1.py`, or a similar name. Use that batch only if the project already has it, and point every path at the folder you are processing. This repository does not include those files and does not need them. Do not invent a substitute.

## Rules

1. The fourth field of `set_toc` is a number (points from the top of the page). A dict becomes a dead link.
2. Drop an entry you cannot locate. Do not fall back to the previous page.
3. Match titles by token overlap. Do not require an exact substring, and do not tokenize a string after deleting its spaces: English titles collapse into one token and the overlap is 0.
4. Write bookmarks one PDF at a time. Keep OCR to two workers.

## Method

Sample about 11 pages spread through the file, excluding the last two. A scan that has a metadata blurb only on the last page must not be classified as a text-layer PDF. If fewer than half the sampled pages have real text, it is a scan: add a text layer with `pdf-scanned-ocr-bookmark`, then continue.

On a text layer, rebuild each contents row from spans, not from lines. A row is usually three spans (number, title, page) clustered by y within about 3 pt. Drop running heads outside `[0.055H, 0.935H]`. Deduplicate a span repeated within 4 pt. A dot leader is at least two leader characters; a single dot is the dot in `1. Title`. A row of one span must not be indexed as if it had a page number.

Assign the level from the indent. Locate each title on the body page given by this book's printed-to-PDF offset, checked on a sample of pages. If the offset will not validate, search by token overlap (about 0.72) and stop after ten consecutive misses, so the next volume's contents is not attached to this file. Reject the whole bookmark set when the located entries collapse onto fewer than three pages.

Verify: no destination past the last page, pages monotonic, and a spot check that the target page contains the heading. Report how many PDFs remain without bookmarks, and which of those are scans still missing a text layer. Do not claim full coverage.

Measure the page offset on this book. Do not reuse another folder's path or another book's offset.
