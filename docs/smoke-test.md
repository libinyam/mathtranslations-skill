# 安装到最小示例的 smoke test

记录一次从 clone、安装依赖、编译示例译稿到跑审计的结果。自动检查不能替代数学审校。

## 平台

- 系统：Ubuntu 24.04.5 LTS，Linux 6.12.120+，x86_64
- Python：3.12.3（`python3`；本机没有名为 `python` 的命令）
- TeX：XeTeX 3.141592653-2.6-0.999995（TeX Live 2023/Debian）、Biber 2.19、texindy（xindy 2.5.1）
- 中文字体：TeX Live 自带 Fandol
- 英文字体：`texlive-fonts-extra` 提供的 `cmunrm.otf`、`cmunbx.otf`、`cmunti.otf`、`cmunbi.otf`
- 可选 Python 包：PyMuPDF 2.3、Pillow 13.0.0
- 本次**没有**安装或启动 Codex CLI、Claude Code，因此没有实测这两个客户端是否列出根技能或 12 个嵌套技能

系统级 TeX 包装在这台机器上，不在每一次 clone 里重复安装。仓库本身 clone 到空目录 `/tmp/mt-smoke/mathtranslations-skill`。

## 步骤

```bash
git clone https://github.com/libinyam/mathtranslations-skill.git
cd mathtranslations-skill

sudo apt-get install -y texlive-xetex texlive-lang-chinese texlive-pictures \
  texlive-latex-extra texlive-science texlive-bibtex-extra texlive-fonts-extra \
  biber xindy texlive-binaries poppler-utils

python3 -m pip install -r requirements-optional.txt

python3 -m unittest discover -s tests
python3 scripts/check_repo.py

python3 skills/mathtranslation-build-verify/scripts/build_and_check.py \
  examples/kernel-universal-property/translation

python3 scripts/audit_latex.py examples/kernel-universal-property/source
python3 scripts/audit_latex.py examples/kernel-universal-property/translation --strict
python3 scripts/audit_latex.py examples/kernel-universal-property/translation \
  --profile mathtranslations --strict

python3 skills/latex-translation-fidelity-audit/scripts/extract_pdf_text.py \
  examples/kernel-universal-property/translation/main.pdf 4 4
```

本示例译稿没有 `.bcf` 和 `.idx`，完整构建跑了四次 `xelatex`，没有调用 `biber` 和 `texindy`。这两个命令在本次环境里可以执行。

本次实际 clone 的是当时的本地分支 `cursor/install-deps-docs-3093`，因为 smoke test 在推送到 GitHub 之前完成。步骤与从 GitHub clone 相同。

## 结果

- `python3 -m unittest discover -s tests`：32 项通过
- `python3 scripts/check_repo.py`：通过
- `skills/mathtranslation-build-verify/scripts/build_and_check.py`：退出码 0，`VERDICT : CLEAN`，四次 `xelatex` 返回码都是 0，最后日志 0 error、0 missing character、0 undefined reference，PDF 5 页
- 三次审计均退出码 0、0 error、0 warning
- `skills/latex-translation-fidelity-audit/scripts/extract_pdf_text.py` 从译稿 PDF 第 4 页读出「定义 1.1.1」「定理 1.1.1」和公式编号 `(1)` `(2)`

构建产物写在 clone 目录里，没有改仓库中已提交的示例 PDF。

## 未测

- Codex CLI：未安装，未调用 `$mathtranslations`，未查看技能列表
- Claude Code：未安装，未调用 `/mathtranslations`，未查看 `/skills`
- RapidOCR 与扫描件 OCR 流程
- `mathtranslation.cls` 书籍项目（类文件不在本仓库）
- `skills/latex-eq-numbering-audit/scripts/verify_sections.py` 所依赖的书籍项目模块 `compare_eq_numbers`
- `skills/latex-eq-numbering-audit/scripts/render_orig_strip.py`：Pillow 已安装并可 import，本次没有生成条带图
