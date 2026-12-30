---
name: review
description: '审查代码或设计中的实质问题，以及测试冗余与测试对实现的不当约束。用于用户请求 review、测试资产审查，或变更风险需要设计检查时。'
---

# Review

先看变更、相关实现、契约、consumer 与回归证据，按 [principles](../principles/SKILL.md) 判断设计。只深入本次命中的风险，格式与 lint 交给工具。

## 审查方法

- 沿构造、复制、恢复与写入路径追踪不变量，检查伪有效默认值、语义转换、隐藏 I/O 和状态变化。
- 从真实调用方检查规则归属、依赖契约与表示泄漏。Rust 统一入口、阶段组合与异步协调选型还要核对 [Rust 设计约定](../rust-principles/SKILL.md#设计约定)。
- 核对公开 API、implementor、旧输入、配置、存储格式与工具链的行为变化，以及必要迁移。
- 有并发或资源风险时追踪状态 owner、取消、等待、timeout 与失败传播，指出具体错误路径。
- 涉及测试或验收时同时核对相关旧测试与生产实现；预期应来自真实契约，现有测试和实现均不能自证。

规则归属有疑点时读取[小领域模型判据](../principles/references/domain-modeling.md)；Rust 的 crate、公共 API、标准 trait、框架或迁移问题按需核对 [Rust 工程参考](../rust-principles/references/engineering.md)，建模取舍可参考 [Rust 案例](../rust-ddd/references/modeling-examples.md)。

用户要求清理测试，或怀疑冗余、自证、过时断言与测试扭曲设计时，读取[测试质量与双向审查](references/test-quality.md)，不自动扩大为全库审计。

涉及跨边界影响、关键安全假设或用户要求反例时，按[影响分析与反例验证](references/impact-analysis.md)追踪下游并验证关键前提。

## 报告与验证

- 先给结论，按严重性报告有证据的问题；每项说明位置、触发条件、实际影响和最小修复。
- 区分语言/安全契约、项目约定和工程偏好。来源支持判断，不能代替因果证据；有意设计仍需核对实际影响。
- 复用已有验证，按风险选择工具与范围，明确影响结论的证据缺口；不默认启动全仓/all-features 或外部环境。
- 无实质问题即可收口，不凑发现数量或固定章节。协作与授权沿用 [principles](../principles/SKILL.md#协作约定)。
