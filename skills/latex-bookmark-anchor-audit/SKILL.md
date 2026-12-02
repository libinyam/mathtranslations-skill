---
name: latex-bookmark-anchor-audit
description: >
  Repair PDF bookmark and TOC anchors so a click lands on the heading. Use when a
  bookmark jumps to the wrong place, when a starred heading is paired with
  \addcontentsline, or when every section should have an exercises entry. The cause
  is that a starred heading creates no hyperref destination.
agent_created: true
---

# Bookmark anchors

A starred heading (`\subsection*{习题}`, `\section*{Bibliographie}`) does not call `\refstepcounter` and defines no destination. The following `\addcontentsline` inherits `\@currentHref`, so the `.toc` stores a borrowed anchor (`theorem.5.20`) while the printed page is still right.

Canonical order:

```latex
\subsection*{习题}
\phantomsection
\addcontentsline{toc}{subsection}{习题}
```

`\phantomsection` comes **after** the heading. Before it, a heading that moves to the next page leaves the anchor on the previous page. The TOC page stays correct; the bookmark is one page early.

A healthy `.toc` anchor for this case looks like `section*.N`. `theorem.*`, `proof.*`, `subsection.*`, `paragraph*.*` are borrowed.

These shapes all become the three lines above. Absorb a `\phantomsection` that already sits immediately above the block, so a second run does not double it. No normaliser is bundled; edit the block, or have the project run its own idempotent rewrite and check that a dry run reports nothing left to change.

| Shape | Missing |
| --- | --- |
| Starred heading, then `\addcontentsline` | The anchor |
| Starred heading alone | Anchor and TOC entry |
| `\begin{center}\textbf{...}\end{center}` | Anchor, TOC entry, and the heading command |
| `\addcontentsline` with no heading | Anchor and the heading |
| Heading and `\addcontentsline` on one line | The anchor; split into three lines |

Where every section ends in an exercises booklet, the number of those blocks equals the number of `\section` in the chapter. A gap is a booklet whose heading was never set. Check the original before adding one.

## Check

```python
import pymupdf
toc = pymupdf.open("main.pdf").get_toc(simple=False)  # level, title, page, dest
```

Measure this book's offset on a body page (`offset = index − folio`). Compare bookmark page with printed page plus that offset. `bookmarksnumbered` titles contain the number, so match with `in`. Chapter is level 1, `\section` is 2, `\subsection` and the exercises booklet are 3. A working destination has a real page. `dest["to"]` is PDF coordinates, origin at the bottom left; on A4 a heading sits near the top, not the bottom.

Write the edit to a file rather than a `python -c` one-liner. Keep the file's existing newline (`\r\n` if that is what it had). Then the complete XeLaTeX build from the root skill: one pass still shows the old anchor. If a viewer holds `main.pdf`, the write fails; close it.

This skill ships no script.
