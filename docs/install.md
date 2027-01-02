# 安装说明

## 用 npx 安装

需要 Node.js。在项目目录里运行，技能装进当前项目；加 `-g` 装到用户目录，所有项目都能用。

```bash
npx skills add libinyam/mathtranslations-skill
npx skills add libinyam/mathtranslations-skill -g
```

## 用 git 安装

要把**整个仓库**放到客户端的技能目录，目录里必须能看到根 `SKILL.md`。只 clone 到普通工作目录，客户端不会发现它。

| 客户端 | 用户目录 | 项目目录 | 调用 |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills/mathtranslations` | `.claude/skills/mathtranslations` | `/mathtranslations` |
| Codex CLI / IDE | `~/.agents/skills/mathtranslations` | `.agents/skills/mathtranslations` | `$mathtranslations`，或从 `/skills` 里选 |

```bash
# Claude Code
git clone https://github.com/libinyam/mathtranslations-skill.git ~/.claude/skills/mathtranslations
# Codex
git clone https://github.com/libinyam/mathtranslations-skill.git ~/.agents/skills/mathtranslations
```

- Codex 的项目目录，是从当前工作目录向上直到仓库根的 `.agents/skills`。旧路径 `~/.codex/skills`（以及设置了 `CODEX_HOME` 时的 `$CODEX_HOME/skills`）是早期名称，现在推荐 `~/.agents/skills`。
- Claude Code 个人目录里的技能不会进入 Cowork 或云端会话。

## 其他 Agent

能读 Markdown、访问项目文件并运行命令就可以用。不支持技能点名时，要求它先阅读 `SKILL.md`，并按其中的工作流执行。`agents/openai.yaml` 只是部分客户端的可选界面元数据。

## 12 个专项技能

它们在 `skills/` 下的子目录里，由根技能在对应任务中去读，平时不用单独安装。

- 2027-01-02 在 Claude Code 2.1.358 里看过技能列表：装好整个仓库后，只列出根技能 `mathtranslations`，不列出这 12 个。
- Codex 的官方说明没有写会不会登记嵌套的技能，这里也没有实测。
- 想单独调用其中一个，把它的目录再放到客户端的技能目录下，或直接让 Agent 阅读它的 `SKILL.md`。
- 用 npx 时加 `--full-depth`，可以列出并选择这 12 个。

## 依据

[Claude Code 技能文档](https://code.claude.com/docs/en/skills)、[Codex 技能文档](https://learn.chatgpt.com/docs/build-skills)、[Codex 定制说明](https://learn.chatgpt.com/docs/customization/overview)、[Claude Agent Skills 概述](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)。
