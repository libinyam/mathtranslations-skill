# 模板说明

两套模板都是正式材料，用途不同。

**ctexbook 类（当前书籍项目）。** `mathtranslation.cls` v3.x 由书籍项目维护，不在本仓库内。封面、目录、参考文献和术语索引走类文件的 `\makecover`、`\makecontents`、`\makebibliography`、`\printterminology`。biblatex 由类加载，正文只写 `\addbibresource`。

**ctexart 单文件模板（本仓库附带）。** `assets/mathtranslations-translation-template.tex` 经版权所有者授权，随本仓库以 MIT 许可分发。这是单文件 ctexart 模板，用于该模板本身的项目：复制这份文件到项目里，不要改仓库中的原件。它不能代替 `mathtranslation.cls`。默认封面不插入数译标识。采用指南上的最新官方模板时，同样不要把其中的数译标识复制进项目。

`mathtranslation.cls` 包装的是 ctexbook，有真正的 `\chapter` 层级，封面、目录、参考文献和术语索引走类文件接口。附带模板包装的是 ctexart，用 `\section` 作为最高章节层级，并自带本地术语表命令。示例 [examples/kernel-universal-property](../examples/kernel-universal-property/README.md) 用的是附带 ctexart 模板，不需要类文件。

书籍项目里有时才有的辅助模块，本仓库不包含，也不需要。例如 `skills/latex-eq-numbering-audit/scripts/verify_sections.py` 只在项目已经提供 `compare_eq_numbers`（需有 `extract(pdf, xmin, page_indices)`）时使用；没有该模块时脚本会停下，改用同目录下随仓库提供的其他编号脚本。`tools/build.sh`、`tools/figcrop.py` 等同理。

## 书籍项目里的可选文件

`tools/build.sh` 是书籍项目里的可选驱动。项目里已经有它，且它执行的是完整构建序列（`xelatex → xelatex → biber → xelatex → xelatex`，有 `.idx` 时在最后一次前加 `texindy`），才用它。本仓库不包含这个脚本，也不需要它，不要另写一个替代品。没有它时，从 `PATH` 或 `TEXLIVE_BIN` 调用引擎，或用本仓库的 `skills/mathtranslation-build-verify/scripts/build_and_check.py`。`mathtranslation.cls` 由书籍项目提供，不在本仓库内；没有就向用户要，不要自造。

技能 `scripts/` 与根目录 `scripts/audit_latex.py` 随仓库提供，文档里的路径就是这些文件。另外点到、但不在这些目录中的文件名，是书籍项目里的可选项：项目里已经有，才用。本仓库不包含它们，也不需要它们。不要另写替代品。
