# MathTranslations

[中文](README.md) | English

[![tests](https://github.com/libinyam/mathtranslations-skill/actions/workflows/test.yml/badge.svg)](https://github.com/libinyam/mathtranslations-skill/actions/workflows/test.yml)

The official MathTranslations agent skill for faithful, compilable and auditable Chinese mathematical LaTeX.

English→Chinese translation, review, build, and verification for books, papers, notes, and existing LaTeX. Formulas, theorems, numbering, cross-references, and commutative diagrams stay in maintainable source. Workflow from the [MathTranslations guide](https://mathtranslations.org/guide/).

Runnable demo: [examples/kernel-universal-property](examples/kernel-universal-property/README.md). Left: English source PDF, page 1. Right: Chinese translation body page. Automated checks do not replace human math review.

![Source PDF beside the Chinese translation](examples/kernel-universal-property/source-vs-translation.png)

## Quick Start

```bash
npx skills add libinyam/mathtranslations-skill
```

Then ask your agent. Use `/mathtranslations` in Claude Code and `$mathtranslations` in Codex:

```text
/mathtranslations Translate paper.pdf into Chinese LaTeX, then compile and review it.
```

To install with git, clone the **whole repository** into the client's skills directory: `~/.claude/skills/mathtranslations` for Claude Code, `~/.agents/skills/mathtranslations` for Codex. See [installation notes](docs/install.md) (Chinese). Any other agent that can read files and run commands can start from [`SKILL.md`](SKILL.md).

Twelve specialized skills live under `skills/`. The root skill reads them when needed, so they need no separate install.

## Dependencies

Core scripts need Python 3.10+. CI uses 3.12. Compiling Chinese output needs XeLaTeX, not pdfLaTeX; Biber if a `.bcf` is present; `texindy` if an `.idx` is present. Optional packages: [`requirements-optional.txt`](requirements-optional.txt). Full table and install commands: [dependency notes](docs/dependencies.md) (Chinese). Recorded run: [`docs/smoke-test.md`](docs/smoke-test.md).

## Docs

- Execution contract: [`SKILL.md`](SKILL.md)
- Specialized skills: [Chinese README](README.md)
- Templates and audit commands: [docs/templates.md](docs/templates.md), [docs/auditing.md](docs/auditing.md) (Chinese)
- Demo, PDFs, and audit report: [`examples/kernel-universal-property`](examples/kernel-universal-property/README.md)
- Install-to-demo smoke test: [`docs/smoke-test.md`](docs/smoke-test.md)

## License

MIT. See [`LICENSE`](LICENSE). The bundled template [`assets/mathtranslations-translation-template.tex`](assets/mathtranslations-translation-template.tex) is included under MIT with the copyright holder's authorization; see [`NOTICE.md`](NOTICE.md). A clean compile or a passing audit does not mean the mathematics is correct.
