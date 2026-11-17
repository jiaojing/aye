# 规划与设计记录

## Feature 记录

新 feature 默认放在 `docs/features/<YYYY-MM>-<kebab-slug>/feature.md`，已有项目格式优先，按需要取舍：

```markdown
# <feature 名>

## Feature
<当前问题、影响、目标、使用者、范围与约束；未决项按需列出>

## Acceptance
- [ ] <场景与预期行为> | 验证：<测试、command 或操作>

## Tasks
- [ ] <可独立验收和 review 的交付>

## Notes
<关键事实和决策，链接相关设计>
```

## 技术设计

需要重要技术决策或跨 session 复用时使用。先检查规则归属、公开契约、真实 consumer、依赖方向、接线、持久化约束与项目版本，优先利用现有能力与模式。

说明问题、约束、选择和依据；有真实替代方案时比较收益与代价。关键未决项在实施前解决，普通实现选择不单独创建 ADR。

优先更新现有 design/ADR；新文档默认位于相关 feature 目录的 `design.md`。按需要使用以下结构：

```markdown
# Design: <交付>

## 问题与约束
<需要技术决策的原因，链接已有目标与验收>

## 决策
<选择、理由、真实替代方案、假设与未决项>

## 实施
<规则归属、契约、依赖、数据流/状态转换与验证>

## 风险与恢复
<实际风险、迁移或回滚方式>
```

## 条件化判据

| 场景 | 需要决定 |
|---|---|
| 新建/调整领域边界 | 职责、业务语言、规则 owner、公开契约、依赖方向与语义转换 |
| 跨边界写入 | 事务/聚合边界、协调责任、部分失败与恢复 |
| 后台任务/并发 | 状态与生命周期 owner、启动/取消/等待、timeout 和失败传播 |
| 外部 I/O | timeout、重试与幂等性、错误映射和 shutdown |
| 框架接入 | adapter 与进入核心的领域输入 |
| 重要 API/协议变化 | consumer/implementor 兼容策略、验证与迁移 |
| 持久化/schema | 旧数据、migration、回填、回滚 |
| 缓存 | freshness、失效与一致性 |

详细契约或 schema 可拆到 `contracts.md` / `schema.md` 并链接；同一事实只保留一个维护来源。领域设计判据沿用 [principles](../../principles/SKILL.md)，Rust 模型落实到代码使用 [rust-ddd](../../rust-ddd/SKILL.md)。
