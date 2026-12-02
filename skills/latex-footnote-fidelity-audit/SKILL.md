---
name: latex-footnote-fidelity-audit
description: >
  Prove that every footnote recorded by OCR reached the typeset PDF, then restore
  the ones that did not. Use when a scanned book is re-typeset from per-block OCR
  and a note can vanish because the scanner wrote the mark as $^3$, {~}^2, .^4,
  ^{\mathrm{5}}, {}^{2}, \ldots^{7}, or a Unicode superscript. The math inside a
  note that is present is a different skill.
agent_created: true
---

# Footnote presence

This skill checks that each OCR note is in the PDF. The math inside a note that is already there is `latex-ocr-math-defect-audit`.

A dropped note also drops any `\index` inside it, and the following sentence is often parsed as math.

## Marks

Accept a superscript as a footnote mark only when a note with that number exists. Forms that have all occurred:

| Form | Why it is a mark |
| --- | --- |
| `$^3$`, `{~}^{2}` | The usual ones |
| `.^4`, `,^1` | A caret after sentence punctuation |
| `^{\mathrm{5}}` | At the end of a display |
| `{}^{2}` | An empty base is not an exponent |
| `\ldots^{7}` | Not an exponent on the dots; keep `\ldots` |
| Unicode `¹²³` | In a math book these are usually marks |

Two shapes still need a hand entry read off the page: a mark hidden in a symbol, and a broken command such as `^{	ext S}`. The page image decides. `pdftotext -layout` is only a guide.

## Three ways a note disappears

1. **Mark not recognised.** The note was collected and never emitted. Diff collected numbers against numbers the emitter actually expanded.
2. **Band not collected.** A y-threshold such as `y0 > 950` misses a tall note that starts higher. Widening it blindly can swallow body text that resumes below the band. Use a per-page override for how many following blocks belong to the note.
3. **Split wrong.** A note may be prose, then a display, then more prose. Stop at the next note head. The head is not part of the tail count.

Key notes by `(page, number)`. A bare `{number: text}` dict overwrites a repeated number. A display inside the note must be repaired on its own; running a `$` scan across the whole note eats a dollar.

## Check

```bash
python <this-skill>/scripts/footnote_survey.py <src-dir> <n>
python <this-skill>/scripts/check_footnote_text.py <project-root> <n>...
```

Default layout is `src/chN.blocks.md` and `chapters/chNN.tex`. Override with `MT_OCR_BLOCKS` and `MT_CHAPTER_TEX` (`{n}` in the pattern). With no chapter numbers the survey discovers `chN.blocks.md`.

`\footnote{` in the `.tex` should match the distinct OCR notes. The `.tex` count may be higher when OCR misread a number; check the page before deleting a note. Match a 3-word alphabetic window, not a string that includes math the OCR left as plain text.

Hand-written chapters are not converter output. Count `\footnote` there directly.

After a restore, rebuild, rerun this check, and expect the index-mark count to rise if the note contained `\index`. Render the page: the audit proves presence, the render proves where the mark sits.
