---
name: mathtranslation-cls-v31-upgrade
description: "Migrate a Chinese math translation from the old ctexart mathtranslation template (v1.x) onto mathtranslation.cls v3.x (ctexbook, kvoptions). Covers the heading remap, continuous equation numbers, shared theorem counters, and a PDF regression check. The class is supplied by the project; the bundled ctexart template stays in assets/."
agent_created: true
---

# Move onto mathtranslation.cls v3.x

The old template wraps ctexart and paints chapters with `\section`. `mathtranslation.cls` v3.x wraps ctexbook. A class-line swap compiles and then renumbers. The class is not in this repository. If it was not supplied, ask for the book project's file. Do not invent a class. The bundled ctexart file is `assets/mathtranslations-translation-template.tex`; it is the old template, not a substitute for the class.

Fingerprints of the old style: `\ChapterSectionLabel`, `\sectionbreak`, `mybibliography`, no `\chapter`, `ctexart`. Compare class files with newlines normalized (`\r\n` → `\n`); a raw hash mismatch of one byte per line is line endings.

## Class line

```latex
\documentclass[BookTitleCN={...},BookTitleEN={...},OriginalAuthor={...},
  HeadingFont=hei,Biblatex=true,BibStyle=numeric-comp]{mathtranslation}
```

`Biblatex=false` uses bibtex and `thebibliography`. v3.x has no `mybibliography`. Keep packages the class does not load, such as `esint`. Do not `\usepackage{biblatex}` when the class already loads it.

## Headings

Because old `\section` rendered as a chapter, shift one level, including the TOC:

| Old | New |
| --- | --- |
| `\section`, `\section*` | `\chapter`, `\chapter*` |
| `\subsection` | `\section` |
| `\subsubsection` | `\subsection` |
| `\addcontentsline{toc}{section}` | `\addcontentsline{toc}{chapter}` |

Replace the longest command first, or `\subsection` becomes `\subchapter`. Then apply the inverse map to the new files and diff against the backup. It must restore the bytes. Count hits inside comments so the round trip is exact.

## Numbers

ctexbook numbers equations per chapter. The old template numbered them continuously:

```latex
\makeatletter
\@removefromreset{equation}{chapter}
\renewcommand{\theequation}{\arabic{equation}}
\makeatother
```

Change `\numberwithin{X}{section}` to `{chapter}`, or the number becomes `n.m.k`.

`\newtheorem{proposition}[theorem]{命题}` does not create `\c@proposition`. hyperref still evaluates it. After rebuilding the theorems, `\let\c@proposition\c@theorem` (and the same for each alias).

Redefining a theorem does not remove `\@addtoreset{theorem}{section}`. After the remap, `\section` is a subsection, so the counter restarts every subsection. `\@removefromreset{theorem}{section}` for each counter. Do not clear `\cl@section`; it also holds the book's own resets.

## Back matter

Without `\appendix`, `\printterminology`'s `\chapter{术语索引}` is numbered. Locally let `\chapter` be a starred chapter that still writes a TOC line, for that call only. If `\appendix` is present, the class default is already right.

```latex
\makecover
\frontmatter
\mainmatter
  \chapter{...}
\appendix          % when the book has appendices
\makebibliography  % class command; do not load biblatex again
\printterminology  % last
```

If the class has no `\makebibliography`, use `\chapter*{参考文献}` and `\printbibliography`.

## Verify

Complete XeLaTeX build. Last log: 0 errors (both `^!` and `file.tex:line:`), 0 undefined references. With `pymupdf`, compare the new PDF to the pre-swap PDF: heading sequence, equation-label multiset, theorem numbers, figure count, citation count, and the `\u22c4` end-of-environment count. Compare titles after removing whitespace; footnotes otherwise look like extra headings. A real hei heading font and a different chapter label are intended.

`python` and `xelatex` come from `PATH` or `TEXLIVE_BIN`. Keep each file's existing newline.

This skill ships no script. The remap is one regex pass plus the inverse diff above.
