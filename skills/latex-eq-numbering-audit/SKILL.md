---
name: latex-eq-numbering-audit
description: >
  Audit equation numbers of a re-typeset LaTeX book against the original, then fix
  the mismatches. Use when a numbered display was flattened inline, a chapter opening
  did not reset the counter, label names disagree with the rendered numbers, or roman
  tags (i)(ii)(iii) were printed as arabic.
agent_created: true
---

# Equation numbers against the original

Vote on each section's maximum arabic tag. A source value of 0 means no data and is ignored.

| Source | What it is |
| --- | --- |
| A | Our build: labels versus `main.aux`, and a hand recount of the counter |
| B | Structured OCR (`formula_number` by geometry), if the project has it |
| C | A second OCR markdown. Corroboration only; old scans drop most displays |
| D | The original PDF's right-margin tag band |

`CONFLICT`: every source that has data agrees, and disagrees with us. Fix. `layer-ok`: D agrees with us. `layer-diff`: D disagrees; inspect, usually a boundary or gap-filter artifact. `agree`: all agree.

Do not read formulas from the text layer. The right-margin tags are usable once filtered.

## Our numbers

Labels are often named `eq:<Roman>.<section>.<n>`. The name is the intended original number; `\newlabel` is what we printed. The checker only understands that pattern.

```bash
python <this-skill>/scripts/audit_eq_numbering.py --aux main.aux
```

- A constant offset (`rendered = name − 1`) means one numbered display is missing earlier.
- A gap in `1,2,3,…` is a missing number. A duplicate is often a legitimate `(1')`.
- Names can be sparse. If the names jump `.1, .3, .4`, the original `(2)` was dropped.
- A hard-coded `($4$)` in the prose is usually a display that was flattened inline.

There is no counter simulator in this repository. Recount `\begin{equation}` / `\tag` in `\input` order, including resets, and compare with the aux before claiming "our number".

## The original

Measure the tag band on this PDF (`scripts/probe_eq_tags.py --pdf`). The default cut is `x0 ≥ 0.74 × page width`. A real tag also has a gap of about 8 pt to the text on its left; an inline "(1)" does not.

```bash
python <this-skill>/scripts/find_orig_page.py --pdf ORIG.pdf "phrase"
python <this-skill>/scripts/render_orig_strip.py --pdf ORIG.pdf FROM TO out.png --layout row
python <this-skill>/scripts/textlayer_eqseq.py --pdf ORIG.pdf [--data-dir DIR]
python <this-skill>/scripts/triangulate_eqnums.py --data-dir DIR [--strong]
```

`textlayer_eqseq.py` keeps bracketed tags whose closing mark may be `)`, `]`, or `}`, rejects a tag with a gap under 8 pt, and splits sections at the first arabic `(1)` on a section's start page. If the book project already has `_orig_struct.json` and `_ours_eqseq.json`, pass them with `--data-dir`. The script writes `_textlayer_eqseq.json`. The vote reads those plus `_mineru_eqseq.json` when they are already there. This repository does not include generators for B, C, or the "ours" JSON and does not need them. Do not invent a substitute.

Folio offset is `index − folio`, measured on two body pages (`--offset`). Roman front matter does not follow it.

`verify_sections.py` compares one `CH.SEC` at a time. Pass `--chapter-cmd` and `--section-cmd` for macros shaped like `\ChapterMacro{ROMAN}{title}`. It is not an ordinary `\section` parser. Tag extraction uses a book-project module `compare_eq_numbers` (`extract(pdf, xmin, page_indices) -> {page, num}`, `page` 1-based) only when that project already provides it. This repository does not include that module and does not need it. Do not invent a substitute. Without the module the script stops; use the shipped scripts above for the vote.

## Fixes

- Restore a missing numbered display as `equation` (or a `minipage` inside `equation` when the original numbered a prose condition).
- Roman tags `(i)…(viii)` that sit between arabic numbers must not step the arabic counter. Use a starred environment and `\tag`. `\tag` in an unstarred environment still steps.
- An unnumbered chapter introduction inherits the previous counter when the reset is hooked only to `\section`. Reset at the chapter start.
- A display the original leaves unnumbered becomes `\[ \]`, and `\eqref` to it becomes prose. Confirm the next page too: the first tags may sit on the following folio.
- After the label exists, `($1$)` becomes `\eqref{...}` only if every such literal in the section means that equation.

`layer-diff` is usually a section boundary (the first `(1)` was unreadable, so tags were billed to the previous section), a tail lost at the next section's start page, a gap filter that rejected a tag sitting close to its display, or OCR that no longer matches. If the geometric OCR agrees with us, record it and stop.

## Close

Complete XeLaTeX build. Last log: 0 errors, no undefined references. Re-check the aux and the vote until `CONFLICT` is empty. Equation numbers are supposed to change `\eqref`; pagination moves. If the book project already has an index rebaser, rerun it. This repository does not include that rebaser and does not need one. Do not invent a substitute. Keep each file's existing newline.
