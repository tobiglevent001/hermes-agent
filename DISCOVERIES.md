# Hermes Agent — 代码级错误发现清单

> 维护者：淇经数科 | 开发小马 @dev-pony
> 创建：2026-06-08
> 本文件记录我们在 Hermes Agent 代码库中发现的所有代码级错误/架构设计缺陷。

---

## 统计总览

| 指标 | 数值 |
|------|------|
| **总发现数** | **4** |
| 🥇 我方首发（已占坑） | **2** |
| 🥈 非首发（他人先报） | **2** |
| 🅰️ 代码级 bug | 2 |
| 🅱️ 架构设计缺陷 | 2 |
| 已在论文中引用 | 3 |

---

## 发现清单

### #1 — `cron/scheduler.py:1686` — `skip_memory=True` 导致通道断裂

| 项目 | 内容 |
|------|------|
| **位置** | `cron/scheduler.py:1686` |
| **类型** | 🅱️ 架构设计缺陷 |
| **首发？** | ❌ 非首发 — [**#34094**](https://github.com/NousResearch/hermes-agent/issues/34094) 先报 |
| **我们的 Issue** | 无（非首发，已写入论文素材） |
| **发现日期** | 2026-06-05 |
| **描述** | 定时任务（cron）的 Agent 实例初始化时 `skip_memory=True` 被写死，导致所有 cron job 无法通过 memory 工具写入跨 profile 的记忆体。这是"通道断裂"（channel fracture）模式的根因实例。 |
| **我们的贡献** | 定义"通道断裂"模式（channel fracture），写入 arxiv 论文 `channel-fracture-paper` |
| **状态** | 已写入论文 |

---

### #2 — `tools/skill_manager_tool.py:290,353` — `_find_skill` rglob 无限递归

| 项目 | 内容 |
|------|------|
| **位置** | `tools/skill_manager_tool.py:290,353` |
| **类型** | 🅰️ 代码级 bug |
| **首发？** | ✅ **我方独占首发** |
| **上游 Issue** | [**#40279**](https://github.com/NousResearch/hermes-agent/issues/40279) |
| **发现日期** | 2026-06-05 |
| **描述** | `_find_skill()` 使用 `Path.rglob("SKILL.md")` 遍历技能目录。当技能的 `references/` 子目录包含自身引用形成递归嵌套时，`rglob()` 无限递归直到 `OSError: [Errno 40] Too many levels of symbolic links`。 |
| **响应** | Hermes 团队数小时内提了修复 PR [#40281](https://github.com/NousResearch/hermes-agent/pull/40281)（`fix(skills): bound skill manager lookup depth`） |
| **状态** | ✅ 已占坑，上游已修复 |

---

### #3 — `agent/prompt_builder.py:1059` — 外部 skill 注入系统提示词

| 项目 | 内容 |
|------|------|
| **位置** | `agent/prompt_builder.py:1059` |
| **类型** | 🅱️ 架构设计缺陷（跨 profile 污染） |
| **首发？** | ✅ **我方独占首发** |
| **上游 Issue** | [**#40289**](https://github.com/NousResearch/hermes-agent/issues/40289) |
| **发现日期** | 2026-06-05 |
| **描述** | 外部 skill 的 `SOUL.md` 内容被无条件拼接到系统提示词中。当一个 profile 加载了另一个 profile 的 skill 时，对方的 SOUL 指令污染本 profile 的系统提示词，导致跨 profile 语义入侵。 |
| **状态** | ✅ 已占坑 |

---

### #4 — `tools/environments/local.py:234` — Profile sandbox 覆盖 `$HOME`

| 项目 | 内容 |
|------|------|
| **位置** | `tools/environments/local.py:234`（`_make_run_env` / `_make_background_env`） |
| **类型** | 🅰️ 代码级 bug（副作用的函数设计缺陷） |
| **首发？** | ❌ 非首发 — [**#29015**](https://github.com/NousResearch/hermes-agent/issues/29015)（lukelandis3-sketch, 3周前）, [**#29529**](https://github.com/NousResearch/hermes-agent/issues/29529)（Kavyrocom, 3周前） |
| **我们的 Issue** | 无（非首发，已在 #29015 下留言补充证据） |
| **发现日期** | 2026-06-08 |
| **描述** | `get_subprocess_home()` 返回 profile sandbox 路径（`~/.hermes/profiles/<name>/home/`），然后 `_make_run_env()` 将其设为所有子进程的 `$HOME`。这导致 `os.path.expanduser("~")` 解析为 sandbox 路径而非真实用户 home，破坏 `~/.ssh/`、`~/.config/`、`~/.gitconfig` 等系统级路径引用。 |
| **我们的贡献** | 在 [**#29015**](https://github.com/NousResearch/hermes-agent/issues/29015#issuecomment-4646661142) 下补充了 WSL/Linux 端的独立交叉验证证据，包含复现步骤、影响面分析、修复方案（bash: `getent passwd`；Python: `pwd.getpwuid()`） |
| **状态** | 📝 已在上游 issue 下留言补充证据 |

---

## 附录：论文引用情况

| 发现编号 | 论文章节 | 论文中的角色 |
|---------|---------|-------------|
| #1 | Part 2: Channel Fracture Definition | 核心实例，定义依据 |
| #2 | Part 3: Empirical Observations | 模式实例 #2 |
| #3 | Part 3.2: Cross-profile Contamination | 架构层面验证 |
| #4 | — | 尚未纳入论文 |

---

## 更新日志

| 日期 | 更新内容 |
|------|---------|
| 2026-06-08 | 创建本清单。收录 4 个发现：2 个首发 + 2 个非首发 |
| 2026-06-08 | 补充 #4 $HOME sandbox 问题，在 #29015 留言 |