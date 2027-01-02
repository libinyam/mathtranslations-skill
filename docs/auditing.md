# 审计说明

## 检查译稿项目

```bash
python3 scripts/audit_latex.py path/to/project
python3 scripts/audit_latex.py path/to/project --strict
python3 scripts/audit_latex.py path/to/project --profile mathtranslations --strict
```

确定性错误会使命令失败。`--strict` 把警告也当作失败。`--profile mathtranslations` 额外检查 XeLaTeX、模板元信息、术语键、长证明、句末标点、行间公式、引号、列表，以及 `mathtranslation.cls` 项目的封面、目录和参考文献调用。

编译通过或脚本通过，并不表示数学内容已经正确。编号要从生成的 PDF 文本里抽查。

## 检查本仓库

```bash
python3 -m unittest discover -s tests
python3 scripts/check_repo.py
```

CI 会跑审计测试和仓库约定检查：数译标识不得回到默认流程，技能文档引用的仓库路径必须存在，根 `SKILL.md` 与 `skills/` 目录必须一致。
