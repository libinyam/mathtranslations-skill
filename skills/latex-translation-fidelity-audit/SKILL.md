---
name: latex-translation-fidelity-audit
description: "Audit a re-typeset Chinese LaTeX translation for fidelity to the original. Structural checks come first (missing sections, bare cross-references, the printed-number versus hyperref-anchor trap, exercise headings, untranslated titles), then lexical and math checks (operator macros, fraktur, residual English, math clusters). Use for a final pass or when a reader reports errors."
agent_created: true
---

# Translation fidelity

Do the cheap structural pass before any math diff. A missing section is invisible to the lexical scanners and to a clean build.

Run the scripts below with `python` on `PATH`. PDF text needs `pymupdf`. Write scanners to files; do not pass LaTeX regexes through `python -c` or a shell heredoc.

## Structural

1. **Section parity.** Count `\section` per chapter against the original table of contents. `scripts/section_parity.py <project> [--expect "I=6,II=5"]`. An entire section can be absent while both PDFs still look complete.
2. **Bare cross-references.** Plain `§VI.7.2`, `习题~VI.6.5`, `[VI.6.16]` print the right digits and link nowhere. `scripts/aux_number_map.py` writes the printed-number map; `scripts/xref_bare_scan.py <project> report` then `apply`.
3. **Printed number, not the anchor.** In `\newlabel{name}{{7.4}{118}{...}{theorem.6.4}{}}`, field 1 (`7.4`) is what the page prints. Field 4 is the hyperref anchor; its first integer is often the chapter, so it matches field 1 only when chapter and section numbers coincide. Parse braces (field 3 may contain `\texorpdfstring`). Skip `<label>@cref`. Tell a theorem from an exercise by the counter name in the anchor, not by the shape of the number.
4. **Disposition.** `§` / `\S` → section or subsection. A preceding 习题 / Exercise / 定义 / 定理 → that kind. Inside `[...]` → exercise, then check mixed brackets against the original. Section refs become `\ref{label}` (the chapter is in the number). Theorem and exercise refs keep a literal chapter prefix, `VI.\ref{label}`, because their printed number omits it.
5. **Exercise headings and English titles.** A section that should end in an exercises heading may have a starred heading, a centered bold line, a bare `\addcontentsline`, or no heading. Anchor repair is `latex-bookmark-anchor-audit`. Separately, `grep -n '^\\section{[A-Za-z]'` for untranslated titles. A title that starts with math is not a hit.
6. **Silent loss.** `Missing character` in the log must be 0 (a bare `≥` in an index display vanishes). The `.ind` the log actually inputs (`grep -o '(\./<job>[a-z0-9-]*\.ind'`) must be the file `texindy` wrote. xindy indents `\item`; count with `'^ *\\item'`. After new labels, require 0 undefined references on the last log, and grep for duplicate label names before adding them. `\textbf` inside a FandolFang theorem body has no bold face; use `\emph` for Chinese emphasis.

## Lexical and math

| Check | Script | Keep |
| --- | --- | --- |
| `\operatorname{Fr}` / `{N}` instead of the project's `\Frob` / `\Nm` | `operator_macro_scan.py` | Do not add Hom, Aut, Res, ord, Tr, Art |
| `\mathfrak` letter counts, whole book against whole book | `fraktur_audit.py <orig.md> <trans dir>` | A single-occurrence gap is often OCR (`\mathfrak{K}(s)` for `\Re(s)`). Use `show_context.py` |
| Theorem / Lemma / Proof / … left in English | `residual_english_scan.py` | Skip comments, bibliography, `\erratum`, and titles |
| Math clusters | `math_cluster_audit.py` | Spot-check only. OCR wraps little math |

Extract math locally (`$...$`, `\[...\]`, `\(...\)`). A global `$` balance fails because `\erratum` and nested displays unbalance the file. Keep a cluster only if it has a math signal and fewer than three English words of length ≥ 3.

Compare by section title and theorem statement, not by page number. Chapter openings align; inside a chapter the translation reflows. Anchor a chapter with `scripts/extract_pdf_text.py`, then follow the section.

Degree and exponent slips (Lubin–Tate, reciprocity, Pell) are not a fixed list. Grep the forms the source actually prints, including errata the project has decided to apply.

## Close

Complete XeLaTeX build from the root skill. Require 0 errors (both `^!` and `file.tex:line:`), 0 undefined references, and 0 `Missing character` on the last log. Preserve each file's existing newline. Scan every `.tex`, not only `chapters/ch*.tex`.
