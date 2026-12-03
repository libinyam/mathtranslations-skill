---
name: mathtranslation-build-verify
description: "Compile a LaTeX document and prove the PDF is right, not merely that the log is quiet. Use when a .tex or .cls change must be validated, when diagnosing an error, or when checking fonts, cross-references, the TOC, or the terminology index. The complete build is XeLaTeX: xelatex, xelatex, biber, xelatex, xelatex, with texindy in the C locale before the final pass only if a .idx exists."
---

# Build and verify

`mathtranslation.cls` and `tools/build.sh` belong to the book project when that project already has them. This repository does not include either file and does not need them. Do not invent a class or a build script. If the project already has a driver and it runs the sequence below, use that driver. Otherwise:

```bash
python <this-skill>/scripts/build_and_check.py <project_dir>
```

`xelatex`, `biber`, and `texindy` come from `PATH`, or from `TEXLIVE_BIN`. The job name defaults to `main` (`MT_JOB`). Python is whatever `python` resolves to; PDF inspection needs `pymupdf`.

## Complete build

XeLaTeX, not pdfLaTeX. Same sequence as the root skill:

```text
xelatex → xelatex → biber → xelatex → xelatex
```

If `<job>.idx` exists, insert this immediately before the final `xelatex`. `texindy` exits 2 on a UTF-8 locale and then LaTeX silently reuses the old `.ind`:

```text
LC_ALL=C LANG=C LC_CTYPE=C texindy -M texindy -I xelatex -C utf8 <job>.idx
```

Omit `biber` when there is no `.bcf`, and `texindy` when there is no `.idx`. Judge the **last** `xelatex`. Keep `-file-line-error`. Do not pass `-output-directory` when the project path is non-ASCII (`I can't write on file main.log`); build with the working directory set to the project.

The `imakeidx` reminder to run xelatex again is timestamp noise: each pass rewrites `.idx`. Hash `.idx`, rerun `texindy`, hash `.ind`. An unchanged `.ind` hash means the index already matches.

The `.ind` name must be the one the log inputs (`(./main-main.ind` for the default index under `imakeidx`). A file written to another name is never read, and the printed index stays stale.

## Log

Count both patterns on the last log. Under `-file-line-error`, `./ch04.tex:665: Missing } inserted.` has no leading `!`.

- `^! ` and `\.(tex|cls):[0-9]+:` — both must be 0
- `Missing character` — 0. With `fontset=none` this is a vanished glyph
- `undefined` on the last pass — 0
- `Font shape ... undefined` — a CJK `\textbf` inside a FandolFang theorem body falls back to regular weight. Use `\emph`. Confirm the span font in the PDF (`FandolHei-Bold` versus `FandolFang-Regular`), not by eye

`Overfull` / `Underfull` are reported. They are not a substitute for the checks above.

## PDF

Render a few pages (cover, a body page, contents, last page) and read the text with `pymupdf`. If the running model cannot view the PNG, say so and use `get_text` and font names. Check that the logo resolved, contents entries are numbered, cross-references are not `??`, and the terminology index has page numbers.

Bookmarks: a starred heading plus `\addcontentsline` borrows the previous anchor unless `\phantomsection` sits **after** the heading. The `bookmark` package can stop rewriting `.out` under XeLaTeX; delete `.out`, rebuild, and confirm it returns. `\printindex` needs `\cleardoublepage\phantomsection` before it. Details are `latex-bookmark-anchor-audit`. Verify with `doc.get_toc()`, not only with `main.out`.

## Displays that overflow

Measure each row (`\sbox` + `\the\wd`, preamble matching the document). Split a row wider than the measure at a top-level relation. In `aligned`, one wide cell before the first `&` widens the column for every row; put the content after `&`. Keep `\label` and `\tag` outside the split, and diff the aux numbers so a rebreak cannot renumber equations.

## Traps that change the diagnosis

- `&` at end of line inside `aligned`, with `mathtools` loaded, dies as `Missing control sequence inserted` when the cell later has a top-level operator. Write `&<content>` on one line. A probe without `mathtools` will not reproduce it.
- `\IfFileExists` does not search `\graphicspath`.
- A `\par` inside a `\titleformat` argument is not `\long` and reports `Paragraph ended before \ttl@format@ii`.
- `ctexbook` already writes the chapter prefix into the `.toc`. A second `\numberline` overlaps it. There is no `\maketitle`; provide one before redefining it.
- Moving to `ctexbook` numbers equations per chapter. Restore continuous numbering with `\counterwithout{equation}{chapter}` when the project requires it.
- `@` is already a letter inside a `.cls`. `\makeatother` there breaks later internals.
- `xdvipdfmx: fatal: Unable to open "main.pdf"` is a viewer lock. Retry the pass.

Write project files as UTF-8 without a BOM, and keep each file's existing newline. Do not put a non-ASCII path inside a generated `.ps1` or `.bat`.
