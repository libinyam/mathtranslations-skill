# Translation Workflow

Use this workflow for a new mathematical translation or a substantial new
chapter. Adapt the granularity to the project instead of forcing every job into
the same number of files or passes.

## 1. Inventory Inputs

Locate and classify:

- the published source PDF;
- editable TeX and bibliography sources;
- figures, tables, diagrams, and external data;
- custom classes, packages, fonts, and macros;
- an existing Chinese translation or terminology list;
- the build command and expected engine.

Record gaps before translating. A source PDF without TeX may require careful
transcription or OCR. TeX without the published PDF cannot support reliable
visual comparison.

## 2. Choose Evidence Priority

Use this default order for content when evidence conflicts:

1. published source PDF for the visible mathematical work;
2. source TeX for exact markup, labels, citation keys, and macro intent;
3. errata or an authoritative later edition, when the user wants corrections;
4. OCR, HTML, notes, or secondary copies as supporting evidence only.

Do not merge editions silently. Record the edition, revision, or date used when
it is known.

Presentation has a separate authority. If the user selects the
MathTranslations template, its TeX governs layout, fonts, semantic environments,
links, and terminology-index mechanics. Source content still governs what the
translation says and how displayed objects are numbered.

## 3. Bootstrap Or Preserve The Project

For an existing project, first compile an unchanged baseline when feasible.
Preserve local conventions unless they prevent a correct result.

For a new project:

- review the current resources linked from
  <https://mathtranslations.org/guide/>;
- when using the MathTranslations template, read
  [mathtranslations-template.md](mathtranslations-template.md), preserve an
  untouched copy, and compile the unchanged template as a baseline;
- if the user did not supply template files, copy the skill's bundled
  `assets/mathtranslations-translation-template.tex` and `assets/logo.pdf`
  for the ctexart template, or use the book project's `mathtranslation.cls`
  plus `logo.pdf` for the ctexbook class (the class is not bundled here);
- otherwise choose a Unicode-capable Chinese TeX setup appropriate to the
  environment;
- keep source assets and generated build artifacts separate;
- establish a repeatable complete build, defined in the next section. For
  `mathtranslation.cls` that is XeLaTeX, not pdfLaTeX. `tools/build.sh` is
  optional: use it only when the book project already has it and it runs
  that sequence. This repository does not include it and does not need it.
  Do not invent a substitute;
- create a minimal sample containing Chinese prose, formulas, theorem
  environments, references, citations, and one figure before scaling up.

Do not vendor a remote terminology export without checking its license and
version. The bundled MathTranslations template and logo are MIT-licensed;
prefer a user-supplied newer template when available.

The recommended extraction path is source PDF to MinerU or another parser,
then Markdown as a working draft, followed by translation and LaTeX reassembly.
Extraction output never outranks the source PDF.

## 4. Establish Terminology

Create a project glossary with at least:

| Source term | Preferred Chinese | Context or exception | Evidence |
|---|---|---|---|
| compact | 紧 | topology; not everyday "compact" | current glossary/textbook |

Use the current MathTranslations terminology page as one reference, then check
the field's established Chinese literature and the local context. The project
glossary wins only for deliberate, documented choices.

For a new or disputed term:

1. identify its mathematical field and exact sense;
2. inspect nearby definitions and usage;
3. compare established Chinese sources;
4. choose one translation and record alternatives or exceptions;
5. search the project for inconsistent variants.

Keep symbols, transliterations, capitalization, and named constructions
consistent. Do not translate a term mechanically when its meaning changes by
context.

With the MathTranslations template, encode the first formal occurrence with
`\newterm{stable-key}{中文术语}{English term}` and write the Chinese term normally
afterward. Reserve `\termcn` for emphasis that should not create an index row.

## 5. Translate In Reviewable Units

Work by a coherent unit such as a section or subsection:

1. map headings, environments, labels, citations, figures, and footnotes;
2. translate the prose while preserving all mathematical dependencies;
3. compile the unit;
4. compare it against the corresponding source pages;
5. update the glossary and issue log;
6. commit or checkpoint a clean state before moving on.

Keep units small enough that a missing paragraph, swapped equation, or broken
reference can be localized quickly.

## 6. Handle Special Content

### Definitions, Theorems, And Proofs

Preserve environment type, numbering behavior, hypotheses, conclusions, and
proof boundaries. Do not upgrade an informal claim into a theorem or fill an
omitted argument.

### Equations

Retain displayed versus inline status when it carries meaning. Preserve
alignment, tags, cases, punctuation, and surrounding grammatical connections.
Compare every symbol, subscript, superscript, delimiter, and quantifier. With
the MathTranslations template, typeset display formulas in `align`, `aligned`,
or `align*` environments and never place multiple `\[ \]` blocks side by side.
Load `skills/latex-eq-numbering-audit/SKILL.md` when the numbers themselves
must be checked against the original, and
`skills/latex-display-layout-audit/SKILL.md` when the line breaks are wrong
and the numbers must stay put. Load
`skills/latex-ocr-math-defect-audit/SKILL.md` when a formula was copied from
OCR and looks wrong; the page image is the authority, not the OCR dump.

### Figures And Tables

Follow the template's figure priority: when the source PDF is a clean vector
PDF, re-render the figure region at 400 DPI with `pymupdf` and autocrop it as
the preferred asset (perfect clarity, no raster blur); redraw simple figures
with ordinary TikZ; rebuild arrow-and-node diagrams with `tikz-cd` (never
screenshots of them). `tools/figcrop.py` and `tools/rewire_figures.py` are
optional book-project helpers. Use them only if that project already has
them: locate each `Fig. N.M` caption, crop to `images/fig/fig-X-Y.png`, and
repoint `\includegraphics` (back up `chapters/` first). This repository does
not include those scripts and does not need them. Do not invent a substitute.
If they are absent, crop with `pymupdf` and repoint the graphics yourself.
Translate captions and table text
without changing data. Preserve labels and references. If an asset is missing,
use an explicit placeholder and report it rather than inventing a replacement.
Load `skills/latex-array-diagram-audit/SKILL.md` when an existing diagram may
have the wrong arrows, rows, or an `array` that should be `tikzcd`.

Rebuild commutative diagrams, morphism diagrams, category diagrams, exact
diagrammatic sequences, and pullback or pushout squares with `tikz-cd`. Match
the source's node arrangement, arrow direction, arrow style, labels, and
commutativity.

Record every figure that cannot follow this priority, such as photographs or
free-form illustrations that TikZ cannot faithfully express.

### Bibliography

Preserve citation keys and bibliographic facts. Translate a title only when the
project has a consistent policy. Do not fabricate metadata that cannot be
verified.

### Front And Back Matter

Translate title pages, prefaces, appendices, indices, acknowledgements, and
license notices according to project scope. Keep legal and attribution text
faithful.

For the MathTranslations cover, replace all sample metadata: Chinese and
English titles, author, edition, publisher, year, translator, model, and update
date. Keep the `\Translator 翻译及重排` credit line directly below the
publisher line. Keep the terminology index after the bibliography and all
other content.

## 7. Track Uncertainty

Maintain a short issue log for:

- suspected source errors;
- terminology disputes;
- illegible or missing source content;
- edition differences;
- unresolved references or citations;
- layout differences that may alter interpretation.

Separate observed facts from proposed fixes. This makes editorial decisions
reviewable and prevents quiet drift from the source.

## Complete build

For a `mathtranslation.cls` project (ctexbook v3.x) a complete build is
XeLaTeX, not pdfLaTeX:

```text
xelatex → xelatex → biber → xelatex → xelatex
```

If the project writes a `.idx`, insert `texindy` immediately before the final
`xelatex`, with `LC_ALL=C`, `LANG=C`, and `LC_CTYPE=C`:

```text
xelatex → xelatex → biber → xelatex → texindy → xelatex
```

Judge the last `xelatex` log. One `xelatex` pass, or `pdflatex`, is not a
complete build. Skipping `texindy` when an `.idx` exists does not raise an
error; LaTeX reuses the previous `.ind` and the index page numbers go stale.

After a class or `main.tex` change, delete stale `*.aux`, `*.toc`, `*.out`,
`*.bbl`, `*.bcf`, `*.run.xml` (and a stale `*.ind` when the index will be
regenerated) before the first pass.

`tools/build.sh` is an optional book-project driver. If the project already
has `bash tools/build.sh full` and it runs the sequence above, read it and
use it. This repository does not include that script and does not need it.
Do not invent a substitute. Otherwise run `xelatex`, `biber`, and `texindy`
from `PATH`, or set `TEXLIVE_BIN` to the TeX Live `bin` directory.
`skills/mathtranslation-build-verify/scripts/build_and_check.py` is the
fallback when `tools/build.sh` is absent: it runs this sequence and
summarizes the log. It does not replace a driver the project already has,
and it does not ship `mathtranslation.cls`.

The same sequence is what the root `SKILL.md` and
[review-checklist.md](review-checklist.md) mean by a complete build. Load
`skills/mathtranslation-build-verify/SKILL.md` for the log traps (both error
patterns, the `.ind` filename the log actually inputs, the non-ASCII
`-output-directory` failure, the `texindy` locale).

## Printed folio and PDF page

Do not reuse another book's page offset.

1. Open the PDF in PyMuPDF.
2. On a body page, read the printed folio `F` from the running header or footer.
3. Let `I` be that page's 0-based index. In the convention used by the
   equation-number scripts, `folio = I - offset`, so `offset = I - F`.
4. Repeat on a second body page. If the two offsets differ, the mapping is not
   one constant (front matter, plates, blank pages). Build a table.
5. Roman-numeral front matter does not follow the Arabic offset.

Worked measurements, not defaults: one scanned analysis book had `offset = 16`
(index 322 showed folio 306). One algebra translation used printed page =
PDF page − 18 for the translation and − 21 for the original. Measure again.

## 8. Run the specialized audits

Before the handoff, load the skill that matches the defect. The table in the
root `SKILL.md` is the map. In this workflow the usual order is:

1. `latex-translation-fidelity-audit` — missing sections and bare
   cross-references, before prose polish.
2. `latex-eq-numbering-audit` and, separately,
   `latex-display-layout-audit` — numbers, then line breaks that must not
   change numbers.
3. `latex-array-diagram-audit` for diagrams; `latex-footnote-fidelity-audit`
   then `latex-ocr-math-defect-audit` for OCR notes and the math inside them.
4. `mathtranslation-hardref` for hard-coded references. Read which class the
   project actually uses: current `mathtranslation.cls` is ctexbook v3.x, not
   a ctexart wrapper.
5. `latex-bookmark-anchor-audit` when a bookmark or TOC entry jumps wrong.
   The `\phantomsection` order is part of that skill.
6. `mathtranslation-build-verify` for the complete build and a look at the PDF.
7. `mathtranslation-cls-v31-upgrade` only when migrating a v1.x / ctexart
   template onto the v3.x class.

`math-pdf-bookmark` and `pdf-scanned-ocr-bookmark` apply to a folder of
existing PDFs, not to compiling this translation. A batch or pipeline
filename those skills name is an optional book-project tool: use it only if
that project already has it. This repository does not include those files
and does not need them. Do not invent a substitute.

## 9. Deliver

A finished handoff should include the editable project, generated PDF when the
toolchain permits, build instructions already present in the project, the
project glossary, and a concise unresolved-issues list. Do not claim a complete
PDF comparison when only source text or compilation logs were checked.
