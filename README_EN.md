# MathTranslations

[中文](README.md) | English

[![tests](https://github.com/libinyam/mathtranslations-skill/actions/workflows/test.yml/badge.svg)](https://github.com/libinyam/mathtranslations-skill/actions/workflows/test.yml)

An agent skill for faithful, compilable and auditable Chinese mathematical LaTeX.

English→Chinese translation, review, build, and verification for books, papers, notes, and existing LaTeX. Formulas, theorems, numbering, cross-references, and commutative diagrams stay in maintainable source. Workflow adapted from the [MathTranslations guide](https://mathtranslations.org/guide/). Independent project; not an official MathTranslations release.

Runnable demo: [examples/kernel-universal-property](examples/kernel-universal-property/README.md). Left: English source PDF, page 1. Right: Chinese translation body page. Automated checks do not replace human math review.

![Source PDF beside the Chinese translation](examples/kernel-universal-property/source-vs-translation.png)

## Quick Start

The root skill is `mathtranslations`; the entry point is the repository-root [`SKILL.md`](SKILL.md). Clone the **whole repository** into the client skills directory so that file is visible. A clone in an ordinary working directory is not discovered. Paths below follow the official docs. [`docs/smoke-test.md`](docs/smoke-test.md) did **not** test discovery or invocation in Codex CLI or Claude Code.

**Codex CLI / IDE.** User skills: `~/.agents/skills`. Project skills: `.agents/skills` from the current directory up to the repository root.

```bash
git clone https://github.com/libinyam/mathtranslations-skill.git ~/.agents/skills/mathtranslations
```

Invoke `$mathtranslations`, or pick it from `/skills`.

**Claude Code.** Personal skills: `~/.claude/skills/<skill-name>/SKILL.md`. Project skills: `.claude/skills/<skill-name>/SKILL.md`.

```bash
git clone https://github.com/libinyam/mathtranslations-skill.git ~/.claude/skills/mathtranslations
```

Invoke `/mathtranslations`.

Twelve specialized skills live under `skills/`. The root skill loads them when needed. Do not assume every client registers those nested folders as separate skills: Claude Code documents one directory level, and Codex install docs do not guarantee nested discovery. That was not tested here. Details: [Chinese README](README.md).

```text
Use $mathtranslations to translate this math paper into Chinese LaTeX, then compile and review it.
Redraw commutative diagrams with tikzcd; do not replace them with screenshots.
```

In Claude Code, use `/mathtranslations`. If the client has no skill mention syntax, ask the agent to read `SKILL.md` first. Any agent that can read Markdown, open project files, and run commands can start from `SKILL.md`.

## Dependencies

Core scripts need Python 3.10+. CI uses 3.12. Compiling Chinese output needs XeLaTeX, not pdfLaTeX; Biber if a `.bcf` is present; `texindy` if an `.idx` is present. Optional packages: [`requirements-optional.txt`](requirements-optional.txt). Full table and install commands: [Chinese README](README.md). Recorded run: [`docs/smoke-test.md`](docs/smoke-test.md).

## Docs

- Execution contract: [`SKILL.md`](SKILL.md)
- Specialized skills, templates, and audit commands: [Chinese README](README.md)
- Demo, PDFs, and audit report: [`examples/kernel-universal-property`](examples/kernel-universal-property/README.md)
- Install-to-demo smoke test: [`docs/smoke-test.md`](docs/smoke-test.md)

## License

MIT. See [`LICENSE`](LICENSE). The bundled template [`assets/mathtranslations-translation-template.tex`](assets/mathtranslations-translation-template.tex) is included under MIT with the copyright holder's authorization; see [`NOTICE.md`](NOTICE.md). MathTranslations is not affiliated with this repository. A clean compile or a passing audit does not mean the mathematics is correct.
