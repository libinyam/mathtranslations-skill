# Review Checklist

Use three distinct passes. Combining them encourages the reviewer to notice
fluent Chinese while missing a mathematical or structural defect.

Load the specialized skill named on an item before closing that item. The
map is in the root `SKILL.md`. A name that appears in a skill but is missing
from that skill's `scripts/` directory is an optional tool in the book
project: use it only if that project already has it. This repository does
not need it. Do not invent a substitute.

## Pass 1: Chinese And Terminology

- [ ] The Chinese is natural, concise, and suitable for mathematical writing.
- [ ] No source sentence, heading, caption, footnote, or list item is omitted.
      For a whole book, run the structural pass in
      `skills/latex-translation-fidelity-audit` (section parity, bare
      cross-references, untranslated titles) before the prose pass.
- [ ] Terms match the project glossary and current authoritative usage.
- [ ] Pronouns and omitted subjects remain unambiguous.
- [ ] Logical connectors retain their force.
- [ ] Proper names, transliterations, acronyms, and capitalization are stable.
- [ ] Punctuation and spacing are consistent.
- [ ] Chinese double quotes use the TeX ligatures (two grave accents opening,
      two straight apostrophes closing), not Unicode curly quotes.
- [ ] If the MathTranslations template is selected, Chinese prose sentences
      end in ASCII `.` and first-introduction terms use unique `\newterm` keys.
- [ ] Translator additions are visibly distinguished from source content.

## Pass 2: Mathematics And Structure

- [ ] Every definition preserves the defined object and its scope.
- [ ] Every hypothesis, conclusion, quantifier, negation, and uniqueness claim
  matches the source.
- [ ] Formula symbols, indices, limits, signs, delimiters, and equation order
  match the source PDF. When the numbers themselves are in doubt, load
  `skills/latex-eq-numbering-audit`. When OCR may have mangled a formula
  before it reached TeX, load `skills/latex-ocr-math-defect-audit` and judge
  from the page image.
- [ ] Theorem-like environment types and proof boundaries are preserved.
- [ ] Section hierarchy, lists, examples, exercises, figures, and tables are
  complete and in the correct order.
- [ ] Every arrow-and-node mathematical diagram is rebuilt with `tikzcd`;
  nodes, labels, directions, arrow styles, and commutativity match the source.
  Load `skills/latex-array-diagram-audit` when an `array` diagram or an
  existing `tikzcd` must be checked against the original page.
- [ ] Other figures follow the template priority: re-rendered at 400 DPI from a
  clean vector source PDF with `pymupdf` and autocropped (preferred for clarity),
  ordinary TikZ for simple figures.
- [ ] Display formulas use `align`-family environments with no juxtaposed
  `\[ \]` blocks; ordered lists use `enumerate`, never manual numbering.
  Load `skills/latex-display-layout-audit` when a display is over-wrapped or
  falsely aligned. That pass must not change equation numbers.
- [ ] Labels are unique and all references resolve to the intended objects.
  Load `skills/mathtranslation-hardref` to turn hard-coded numbers into
  links. Current `mathtranslation.cls` is ctexbook v3.x; do not apply the
  legacy ctexart `\thmref` converter unless the supplied class defines those
  macros. The printed number is field 1 of `\newlabel`, not the hyperref
  anchor in field 4 (`latex-translation-fidelity-audit`).
- [ ] Citation keys and locators match the source.
- [ ] Suspected source errors are recorded instead of silently altered.

## Pass 3: Build And Visual Comparison

- [ ] The complete build succeeded from a clean or documented state. For
  `mathtranslation.cls` (ctexbook v3.x) that is XeLaTeX, not pdfLaTeX:
  `xelatex → xelatex → biber → xelatex → xelatex`. If a `.idx` exists,
  `texindy` (with `LC_ALL=C`) runs immediately before the final `xelatex`.
  Judge the last log. `tools/build.sh` is an optional book-project driver.
  Use `bash tools/build.sh full` only when the project already has it and it
  runs this sequence. This repository does not include that script and does
  not need it. Do not invent a substitute. Otherwise use `PATH` or
  `TEXLIVE_BIN`, or
  `skills/mathtranslation-build-verify/scripts/build_and_check.py` when
  `tools/build.sh` is absent.
  Auxiliary files were cleared after any template or `main.tex` change.
  Load `skills/mathtranslation-build-verify` for the log traps (both the
  `^!` and the `file.tex:line:` patterns, and which `.ind` the log inputs).
- [ ] Bibliography, index, glossary, and cross-references are resolved; no
  undefined references/citations, no `LaTeX Error`, no missing figures, no rerun
  warnings in the log.
- [ ] The audit script reports no unexplained errors or warnings
  (`--profile mathtranslations --strict`).
- [ ] Displayed numbering was verified by extracting text from the compiled PDF:
  定义 `X.M.K`, 定理/问题/图 `X.Y` match the source book; no stray three-level
  numbers.
- [ ] The generated PDF has been compared with the source PDF page by page or
  section by section.
- [ ] Display equations, tables, figures, captions, footnotes, and page breaks
  are readable and not clipped. For an OCR re-typesetting, load
  `skills/latex-footnote-fidelity-audit` and require every recorded note to
  reach the PDF. Measure this book's folio offset; do not reuse 16 or 18.
- [ ] Every `tikzcd` diagram compiles without overlap, clipping, missing labels,
  or arrows pointing to the wrong node.
- [ ] Fonts contain all required Chinese and mathematical glyphs.
- [ ] Overfull boxes, bad breaks, widows, and orphans have been reviewed where
  they materially affect reading.
- [ ] Links and bookmarks point to the correct destinations. Load
  `skills/latex-bookmark-anchor-audit` when a starred heading plus
  `\addcontentsline` may have borrowed an anchor. `\phantomsection` comes
  after the starred heading, not before it.
  `math-pdf-bookmark` and `pdf-scanned-ocr-bookmark` are for a folder of
  existing PDFs. Any batch or pipeline filename those skills mention is an
  optional book-project tool: use it only if that project already has it.
  This repository does not include those files and does not need them. Do
  not invent a substitute.
- [ ] `biblatex` is loaded only by the class — `main.tex` does not contain a
  manual `\usepackage{biblatex}` (would cause an option clash).
- [ ] MathTranslations long-proof links and environments are paired.
- [ ] MathTranslations exercises and answer prefixes preserve source order and
  navigate to the intended counterparts.
- [ ] Cover metadata no longer contains sample title, author, translator,
      model, edition, or date values, and the `\Translator 翻译及重排` credit
      line sits directly below the publisher line.
- [ ] `\makecover`, `\makecontents`, `\makebibliography`, and `\printterminology`
      are each called exactly as required; `\printterminology` is the final
      document content.

## Completion Note

Record:

- scope reviewed;
- source edition and files used;
- compilation command and result;
- date or version of external terminology resources consulted;
- unresolved ambiguities and known visual differences;
- any intentional departure from the source.
