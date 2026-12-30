# 核的泛性质：端到端翻译示例

这是一份可复现的短示例：原创英文讲义 → 中文译稿 → 编译 → 审计。源文、译稿、生成的 PDF 和对照图都在本目录。自动检查不能替代数学审校。

## 许可与来源

- 英文讲义 `source/kernel-universal-property.tex` 是为本仓库新写的原创短文，不是教材摘录，也不含受限材料。
- 中文译稿 `translation/main.tex` 是上述讲义的译文。
- 本目录全部文件采用 MIT License，与仓库根目录 `LICENSE` 一致。见本目录 `LICENSE`。

## 模板边界

本仓库有两套正式模板，互不替代。

| 模板 | 位置 | 本示例 |
| --- | --- | --- |
| 单文件 ctexart 模板 | `assets/mathtranslations-translation-template.tex` | 使用。复制到 `translation/main.tex` 后改副本，不改仓库原件。 |
| `mathtranslation.cls`（ctexbook v3.x） | 由书籍项目提供，不在本仓库内 | 不使用，也不自造。 |

译稿沿用附带模板的封面、术语命令 `\newterm`、定理环境和 `\printterminology`。封面不插入数译标识。定理、定义、引理按小节编号，与英文源稿的 `Definition 1.1.1`、`Theorem 1.1.1`、`Lemma 1.1.1` 以及公式 `(1)`–`(3)` 对照。

## 内容对照

源稿与译稿使用同一组标签：

- `def:kernel`、`thm:kernel-universal`、`lem:kernel-subgroup`
- `eq:kernel`、`eq:factor`、`eq:unique`

两边都有定理与证明、带编号公式、交叉引用、一条脚注，以及一幅 `tikz-cd` 交换图。

## 生成环境

本次实际编译环境：

- XeTeX 3.141592653-2.6-0.999995（TeX Live 2023/Debian）
- `ctex`、Fandol 字体（`texlive-lang-chinese`）
- CMU Serif OpenType：`cmunrm.otf`、`cmunbx.otf`、`cmunti.otf`、`cmunbi.otf`
- `tikz-cd`（`texlive-pictures`）
- 本示例没有 `.bcf`，因此完整构建没有调用 `biber`

Ubuntu 上可按下面安装。`fonts-cmu` 提供的是 TrueType，模板要的是 `cmunrm.otf` 这类 OpenType；若 `kpsewhich cmunrm.otf` 找不到文件，需要让 XeLaTeX 能看到 CMU OpenType。

```bash
sudo apt-get install -y texlive-xetex texlive-lang-chinese texlive-pictures \
  texlive-latex-extra texlive-science poppler-utils fonts-cmu
```

## 构建

在仓库根目录执行。

英文源稿：

```bash
cd examples/kernel-universal-property/source
xelatex -interaction=nonstopmode -file-line-error kernel-universal-property.tex
xelatex -interaction=nonstopmode -file-line-error kernel-universal-property.tex
```

中文译稿（完整 XeLaTeX 序列；job 名是 `main`）：

```bash
python skills/mathtranslation-build-verify/scripts/build_and_check.py \
  examples/kernel-universal-property/translation
```

审计：

```bash
python scripts/audit_latex.py examples/kernel-universal-property/source
python scripts/audit_latex.py examples/kernel-universal-property/translation --strict
python scripts/audit_latex.py examples/kernel-universal-property/translation \
  --profile mathtranslations --strict
```

从 PDF 核对印出的编号：

```bash
pdftotext -layout examples/kernel-universal-property/source/kernel-universal-property.pdf -
pdftotext -layout examples/kernel-universal-property/translation/main.pdf -
```

对照图由源 PDF 第 1 页与译稿正文页（PDF 第 4 页）并排得到，文件是 `source-vs-translation.png`。

本次运行记录见 [audit-report.md](audit-report.md)。

## 仓库内不跑 TeX 的检查

```bash
python -m unittest tests.test_example_demo
```

该测试只检查示例文件是否齐全、源稿与译稿标签是否对齐、审计报告是否在，不安装 TeX Live。
