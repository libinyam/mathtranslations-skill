# MathTranslations

中文 | [English](README_EN.md)

把英文数学书、论文和讲义译成中文 LaTeX：能编译，能对照原书，也能接着改。这是数译官方的 Agent Skill，流程来自[数学翻译指南](https://mathtranslations.org/guide/)，供 Claude Code、Codex 等 Agent 使用。

给它原书的 PDF 或 TeX，它会先建术语表，再逐节翻译，用 `tikz-cd` 重绘交换图，最后编译，并从生成的 PDF 里核对定理编号、公式编号和引用。已有的译稿也可以交给它复核和修复。

![源文与译稿对照](examples/kernel-universal-property/source-vs-translation.png)

左边是英文源稿，右边是译稿。源文件、PDF 和审计报告都在[示例目录](examples/kernel-universal-property/README.md)里。

## 安装

```bash
npx skills add libinyam/mathtranslations-skill
```

也可以把整个仓库 clone 到客户端的技能目录，见[安装说明](docs/install.md)。其他 Agent 只要能读文件、运行命令，直接让它读 [SKILL.md](SKILL.md) 就行。

## 使用

在 Claude Code 里用 `/mathtranslations`，在 Codex 里用 `$mathtranslations`：

```text
/mathtranslations 把 paper.pdf 译成中文 LaTeX，并编译校对。
/mathtranslations 对照 book.pdf 复核 translation/ 里的译稿，先列出问题，不要直接改。
```

## 依赖

- **编译译稿：** TeX Live（XeLaTeX）。有参考文献或索引时，还要 Biber 和 texindy。
- **读取 PDF：** `python3 -m pip install pymupdf`
- **运行脚本：** Python 3.10 以上。

Ubuntu 的安装命令、字体和可选 OCR 见[依赖说明](docs/dependencies.md)。

## 专项技能

翻译由根技能负责，遇到下面的问题时，它会去读对应的专项技能。

| 技能 | 什么时候用 |
| --- | --- |
| `mathtranslation-build-verify` | 一次修改必须编译，并证明 PDF 正确 |
| `mathtranslation-cls-v31-upgrade` | 从 ctexart / v1.x 迁到 `mathtranslation.cls` v3.x |
| `mathtranslation-hardref` | 把硬编码的「定理 3.4」「(2.3)」改成可点击引用 |
| `latex-translation-fidelity-audit` | 缺节、裸引用、残留英文、算子与花体 |
| `latex-eq-numbering-audit` | 公式编号必须与原书逐条一致 |
| `latex-display-layout-audit` | 行间公式版面，且不能改动编号 |
| `latex-array-diagram-audit` | `array` 图改 `tikzcd`，或核对箭头与网格 |
| `latex-footnote-fidelity-audit` | 证明 OCR 中的每条脚注都进入了 PDF |
| `latex-ocr-math-defect-audit` | OCR 在进入 LaTeX 之前损毁了公式 |
| `latex-bookmark-anchor-audit` | 书签或目录点进去位置不对 |
| `math-pdf-bookmark` | 给已有数学 PDF 加跳到标题位置的书签 |
| `pdf-scanned-ocr-bookmark` | 纯扫描 PDF 需要文本层和目录书签 |

## 单独检查一个项目

```bash
python3 scripts/audit_latex.py path/to/project
```

它检查标签、引用、图片、参考文献键和编译日志，不需要安装 TeX。更多参数见[审计说明](docs/auditing.md)，数译的两套模板见[模板说明](docs/templates.md)。

自动检查不能替代数学审校。编译通过、脚本通过，都不表示数学内容正确。

## 许可

[MIT License](LICENSE)。12 个专项技能由一位朋友贡献，对方同意公开发布；模板的授权记录见 [NOTICE.md](NOTICE.md)。原书和在线术语仍受各自的许可约束，公开发布有版权作品的译本前，请先取得授权。
