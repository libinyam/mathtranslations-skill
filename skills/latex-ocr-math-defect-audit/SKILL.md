---
name: latex-ocr-math-defect-audit
description: >
  Find mathematics an OCR layer mangled before it reached LaTeX, especially inside
  footnotes, and repair it from the page image. Use when formulas look strange
  even though the book compiles and every footnote is present: an integral stolen
  into an exponent, a lost limit, a misplaced brace, a differential outside math,
  or a whole word set in math.
agent_created: true
---

# OCR math

The page image is the authority. The OCR dump and `pdftotext` already contain the corruption. Presence of the footnote is `latex-footnote-fidelity-audit`; this skill is the math inside it.

## Detectors

`scripts/mathaudit.py` scans inline and display math for the four classes. Aim for 0 findings, then confirm each hit on the image.

| Tag | Pattern | Fix |
| --- | --- | --- |
| `SUPINT` | `^` wrapping `\int`, `\sum`, `\oint`, `\iint`, `\prod` | Remove the superscript wrapper |
| `LIMIT` | `\int` / `\sum` / `\oint` then a bare digit and a relation (`\int_0 <`) | Brace the set: `\int_{0<\varepsilon}` |
| `SEMIBR` | `\}` immediately before `;` in math | Close the set at the end: `\{x \in X ; P\}` |
| `ROMAND` | A closing `$` or `\]` then `d` plus one of `tsxyzruvwnm` | Move it inside as `\,dt` |

Also: `$word$` of two or more letters (`$norm$` → `\textit{norm}`; `$f$` is normal). `Theorem` / `Corollary` / `Lemma` / `Inequality` / `Eq.` plus a literal number becomes `\ref` only when that label exists. `Section 3` stays literal.

A second pass is worth doing by hand. A book project may already have a scanner for these patterns (some call it `scan_ocr4.py`). Use that scanner only if the project already has it. This repository does not include it and does not need it. Do not invent a substitute.

| Tag | Pattern |
| --- | --- |
| `NOBRACE` | `^` or `_` before two or more letters (`e^irs`, `e^-ry`) |
| `BAR_SWALLOW` | An odd count of `\|` in a `$...$` group, or `\big]` / `\big[` without its partner |
| `SUB_COMMA` | `[a-z], *[<>]` (`x, > 0` for `x_1 > 0`) |
| `EMPTYOP` | `\mathop{}`, `\mathopen{}`, `\mathord{}`, `\mathbin{}`, `\mathrel{}` |
| `WORDSPLIT` | `$of f$`, or `Iff ` |
| `TEXTGLUE` | `\text{for}k` |
| `STARPOS` | `weak*` and `sgn*` may differ in the same book. Read the page; do not generalise |

Footnotes: `scripts/fnaudit.py` (dollar parity, `\left`/`\right`, braces, a display in a note, a word in math, a hard-coded number). `scripts/fndump.py` and `scripts/fnshow.py` print a note with its source line.

Without a dictionary, a hapax scan nominates typos: strip comments and math, keep words that occur once, report those at edit distance ≤ 1 from a word that occurs ≥ 20 times. The page still decides. A typo printed in the book stays.

Brace balance of an `aligned` row is per row (split on unescaped `\\`, ignore `\{` / `\}`), not per source line.

## Fixes

Edit by substring, one batch, each old string exactly once on its line. Apply bottom-up so line numbers hold. Keep the file's newline. A `$` group that opened on an earlier line reports that opening line; grep the literal to find the text.

False hits, do not "fix": `$dx = ...$` (the differential is inside math; exclude the word *do*); `y_0 > 0` unless the relation hangs on `\int` or `\sum`; a display in a footnote that the OCR dump also has as a display; `\left.` / `\right.` counted as ordinary `\left` / `\right`.

Clear the math buffer when `$` opens and when it closes. Keep backslash commands in the buffer. A footnote is its own `$` context.

## Close

Scanners at 0. Last log: both `file.tex:line:` and `^!` are 0, undefined references 0, `\newlabel` count unchanged. Render the repaired spot next to the original page. Record the before/after pair in the project's notes so the next pass does not reintroduce it.
