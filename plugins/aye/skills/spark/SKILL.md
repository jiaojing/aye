---
name: spark
description: '保存、探索和承接尚未承诺的想法，或按请求汇总已完成 feature。用于记一下、brainstorm、可行性或 proposal 请求；已决定做的需求由 feature 或当前任务承接。'
---

# Spark

按请求保存或探索，沿用项目已有 backlog 与文档位置；推荐不代表实施承诺。

## 保存与探索

- **暂存**：默认在 `docs/inbox.md` 的 `## Inbox` 追加一句话 raw bullet，保留来源与约束，可带 tag；不附加验收、任务、优先级或 active focus。
- **探索**：普通讨论直接对话。需要 proposal、存档或跨 session 复用时更新已有文档；新提案默认 `docs/sparks/<YYYY-MM-DD>-<slug>.md`，记录事实、候选、推荐依据、未决项与决定。
- 保存请求不自动启动探索；提案与推荐不自动转成已承诺的任务。

## 承接与清理

- 用户决定做时由 `feature` 或现有任务承接；下游已记录目标与必要来源后，再移除原 inbox 条目。
- 探索结论不触发删除；用户要求删除时只处理指定条目或提案。
- 按请求回顾已完成 feature 时保留来源；retrospective epic 默认写 `docs/epic-<slug>.md`，索引放入 `docs/inbox.md` 的 `## Epics`，不自动按数量创建。
