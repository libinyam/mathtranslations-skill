---
name: mathtranslation-hardref
description: "Convert hard-coded references in a Chinese math translation into clickable cross-references. Covers theorem and equation prose (定理 3.4, 方程 (22)) and bare printed numbers ((2.3), §VI.7.2, cross-chapter refs). Use after a clean build when those strings should become \\ref or \\eqref. The number must come from field 1 of \\newlabel, and only a unique candidate is converted."
agent_created: true
---

# Hard-coded references

Convert a printed number to a link only when one label has that printed number, the right kind, and the right chapter scope. Anything else stays literal.

`mathtranslation.cls` v3.x is ctexbook. Theorem numbering is whatever that class and `main.tex` actually set (often per chapter, definitions sometimes per section). Use the project's `\ref` / `\eqref` / `\autoref` / `\cref`. Read the class before assuming a macro name.

## Map

From `main.aux`, field 1 of `\newlabel{lab}{{PRINTED}{page}...{counter.a.b}{}}` is the printed number. The anchor's first integer is often the chapter, so it is not the printed number. Skip `@cref` lines. Parse nested braces.

Kind, in order: an explicit `§` or `\S`; a preceding 定义/定理/命题/引理/推论/注/例; a preceding 习题/练习; a `[...]` hint on the same line (usually an exercise); a nearby `\ref{ex:`; else subsection, then theorem, then exercise. Check a mixed bracket against the original.

Section numbers that already include the chapter become a plain `\ref`. Theorem and exercise numbers that omit the chapter keep a literal chapter prefix: `VI.\ref{label}`.

Replace the number, not the prefix, or a `§` already outside the match is doubled.

## Which script

`scripts/convert_hardrefs.py` is the legacy ctexart / `part*.tex` converter. It emits `\thmref`-style macros. Dry-run by default; `--apply` only when those macros exist. `MT_ROOT`, `MT_PART_GLOB` (default `part*.tex`), `MT_GF_PARTS` (files that share counters, in `main.tex` order), `MT_AUX`.

`scripts/convert_bare_refs.py` is the book-class converter for bare `(2.3)` / `见 3.25`. Dry-run; `--go` writes. It reads the aux by chapter. A single integer in parentheses is often a `\tag`, not a theorem: leave it. Unlabeled hand-set items get `\phantomsection\hypertarget{item:<chap>.<N.M>}{}` and `\hyperlink`, not a new `\label` that would change the bold line. `\phantomsection` is required or the link reuses the previous anchor.

Internal "p. N" becomes `\pageref` of a real label, or a new `\phantomsection\label{pg:...}` at the target sentence. Do not retarget `\erratum` notes or another book's page numbers.

Cross-chapter `(II, § 1)` uses the project's section label. Unify *this* book's chapter numerals with the style the headings print, and link them. Leave another book's chapter style as the source wrote it. Mask comments before scanning; a file-header comment is not a reference.

## Leave unchanged

- Illustrative text in a translator's note (`如``定理 3.4''`).
- A number whose scheme the translation does not use, including an unlabeled statement until a human adds the label.
- A prose word that names the wrong environment. That is an editorial choice: keep the word and point at the real label, or fix the environment. Do not guess.

## Close

Complete XeLaTeX build. On the last log: 0 errors (both `^!` and `file.tex:line:`), 0 undefined references, 0 multiply-defined. The visible words stay the same; they are now links. `\hypertarget` does not appear in the aux. Re-run `scripts/audit_latex.py --profile mathtranslations` and expect fewer hard-coded-reference warnings.

Preserve each file's newline. Counters run across `\input` in `main.tex` order; do not simulate one file alone.
