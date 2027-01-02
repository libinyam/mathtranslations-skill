# 依赖说明

核心审计 `scripts/audit_latex.py`、仓库检查 `scripts/check_repo.py` 和多数专项脚本只用 Python 标准库。脚本使用了 `list[str]`、`Path | None` 这类写法，需要 **Python 3.10+**。CI 使用 3.12。命令里的 `python` 指当前环境里的 Python 3；若系统只有 `python3`，把命令里的 `python` 换成 `python3`。

按功能再装：

| 用途 | 依赖 | 谁用 |
| --- | --- | --- |
| 读 PDF 文本、几何、渲染页面 | PyMuPDF（`import pymupdf`） | `skills/latex-translation-fidelity-audit/scripts/extract_pdf_text.py`；`skills/latex-eq-numbering-audit/scripts/find_orig_page.py`、`skills/latex-eq-numbering-audit/scripts/probe_eq_tags.py`、`skills/latex-eq-numbering-audit/scripts/render_orig_strip.py`、`skills/latex-eq-numbering-audit/scripts/textlayer_eqseq.py`、`skills/latex-eq-numbering-audit/scripts/verify_sections.py`；`latex-bookmark-anchor-audit` 与 `mathtranslation-build-verify` 的检查步骤 |
| 公式编号条带图 | Pillow（`from PIL import ...`） | 仅 `skills/latex-eq-numbering-audit/scripts/render_orig_strip.py` |
| 编译中文译稿 | TeX Live 的 XeLaTeX；有 `.bcf` 时要 Biber；有 `.idx` 时要 `texindy` | `skills/mathtranslation-build-verify/scripts/build_and_check.py` |
| 中文与模板字体 | Fandol（Song / Kai / Fang / Hei）；模板还要 CMU Serif OpenType（`cmunrm.otf` 等） | 附带 ctexart 模板与示例译稿 |
| 宏包 | `ctex`、`fontspec`、`xeCJK`、`amsmath`、`tikz-cd` 等，见模板导言区 | 附带模板 |
| 可选 OCR | 本仓库不捆绑 OCR 引擎。扫描件流程按 RapidOCR 编写；Windows OCR 只是外部备选 | `pdf-scanned-ocr-bookmark` |
| 可选 PDF 文本工具 | `pdftotext`（Poppler） | 示例说明和部分审计技能把它当作对照，不是 `audit_latex.py` 的必需命令 |

可选 Python 包装在 `requirements-optional.txt`，按需安装，不要把它当成必须一次装齐的运行时：

```bash
python3 -m pip install pymupdf          # 读 PDF 时
python3 -m pip install Pillow           # 跑 render_orig_strip.py 时
```

Ubuntu 上编译示例译稿可装：

```bash
sudo apt-get install -y texlive-xetex texlive-lang-chinese texlive-pictures \
  texlive-latex-extra texlive-science texlive-bibtex-extra texlive-fonts-extra \
  biber xindy texlive-binaries poppler-utils
```

Ubuntu 24.04 上，`cmunrm.otf` 这类 CMU OpenType 由 `texlive-fonts-extra` 提供。`fonts-cmu` 只有 TrueType，不够。`texindy` 来自 `xindy` 包。`xelatex`、`biber`、`texindy` 从 `PATH` 查找；不在 `PATH` 上时，把 `TEXLIVE_BIN` 设成 TeX Live 的 `bin` 目录。`skills/mathtranslation-build-verify/scripts/build_and_check.py` 会在该目录下同时尝试不带后缀和 `.exe` 的名字。

从安装到最小示例的实测记录见 [smoke-test.md](smoke-test.md)。
