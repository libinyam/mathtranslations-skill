# 安装到最小示例的 smoke test

记录一次从空目录 clone、安装依赖、编译示例译稿到跑审计的结果。自动检查不能替代数学审校。

## 平台

- 系统：Ubuntu 24.04.5 LTS，Linux 6.12.120+，x86_64
- Python：3.12.3（`python3`；本机没有名为 `python` 的命令）
- TeX：TeX Live 2023/Debian 的 `xelatex`、`biber`、`texindy`
- 中文字体：TeX Live 自带 Fandol
- 英文字体：`cmunrm.otf` 等 CMU Serif OpenType
- 本次**没有**安装或启动 Codex CLI、Claude Code，因此没有实测这两个客户端是否列出根技能或 12 个嵌套技能

## 步骤

在干净目录执行。依赖按 Ubuntu 包装。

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
```

本示例译稿没有 `.bcf` 和 `.idx`，完整构建会跑四次 `xelatex`，不调用 `biber` 和 `texindy`。

## 结果

（构建完成后填写。）

## 未测

- Codex CLI：未安装，未调用 `$mathtranslations`，未查看技能列表
- Claude Code：未安装，未调用 `/mathtranslations`，未查看 `/skills`
- RapidOCR 与扫描件 OCR 流程
- `mathtranslation.cls` 书籍项目（类文件不在本仓库）
- `skills/latex-eq-numbering-audit/scripts/verify_sections.py` 所依赖的书籍项目模块 `compare_eq_numbers`
