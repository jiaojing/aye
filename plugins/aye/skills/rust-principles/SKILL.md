---
name: rust-principles
description: 'Rust 设计、实现、迁移与审查中的类型、模块、API、错误和并发契约。统一执行入口或组合阶段采用 Operation/Request + Service + Layer/Pipeline。异步协调选型先核对 Asyncband。'
---

# Rust Principles

通用设计见 [principles](../principles/SKILL.md)。需要确定业务状态、决策归属或提交边界时使用 [rust-ddd](../rust-ddd/SKILL.md)。

## 设计约定

- 统一执行入口或组合处理阶段时，必须用 [Operation/Request + Service + Layer/Pipeline](operation-dsl.md) 组织设计与实现。Operation/Request 表达意图，Service 执行，Layer 包装服务，Pipeline 传递阶段结果。按职责选择组合方式，审查时沿实际调用链核对。
- 新增或重设异步协调机制时，必须先核对 [Asyncband](asyncband.md) 原语和项目既有方案，再按交付、取消、背压与关闭语义选型。局部修复不自动迁移依赖。

## 默认取向

- 应用数据优先 owned，库 API、临时视图与零拷贝路径按需要借用；Clone/Arc 表达实际复制或共享语义，避免无谓的 lifetime 扩散。
- 独立状态类型可以直接成立；需要闭合选择或统一消费时再用 enum，确需编译期限制调用顺序时考虑 typestate。
- 构造、恢复与写入维护有效性；`Default` 应代表真实有效状态，不能用空 ID、凭据或未连接 client 伪造初始化。
- 优先小而内聚的 crate 与完整叶模块，先评估 API 是否需要同处一个 crate。同一抽象的类型、行为、错误与局部测试集中表达，不按 type/trait/impl 机械拆文件，也不从目录结构自动推导拆包。
- 业务模块拥有统一 `Error` / `Result<T>` 契约；默认 `thiserror`，需分类时用小 enum，只需诊断时可隐藏表示。调用方先做业务决策，编排再用 `anyhow` 添加上下文并保留 cause；已有等价模式可沿用。
- 错误粒度按 consumer 的处理动作确定，在引入新业务信息的边界补上下文，避免逐 helper 包装与重复 log。仅对已证明不可能失败的位置使用 `expect`。
- `From`、`PartialEq`、`Iterator` 等标准 trait 遵守自身语义契约；行为依赖的设计不套用于所有 trait，泛型与 `dyn` 按实际组装和性能需求选择。
- 公开 trait、enum、错误与所有权签名变化检查 consumer/implementor；配置、持久化格式与 MSRV 也属于契约，API 以项目版本与 features 为准。

## 资源与并发

- 明确任务与资源 owner、取消、等待和回收策略；外部 I/O 与 shutdown 有合适 deadline，清理不复用已取消的工作 token。
- 同步锁 guard 避免跨 `.await`；异步锁按真实需求持有，并检查竞争与取消语义。资源预算覆盖等待、排队和执行，异步测试用显式同步或受控时间。
- timeout/取消可能留下部分进度或未知结果；重试需要幂等性、预算与恢复依据。unsafe 检查实际安全不变量，性能判断需要代表性测量。

## 按需参考

只读取当前问题对应部分；示例与运行命令由参考文件维护。

| 当前问题 | 参考 |
|---|---|
| crate/模块、公共 API、标准 trait、lint/文档、框架或语言迁移 | [工程参考](references/engineering.md) |
| 错误、领域提交、取消/关闭、unsafe/FFI 或性能 | [语义与边界参考](reference.md) |
| 值语义、事实与策略、规则归属或泛型取舍的真实实现 | [Jiff 案例](references/jiff-examples.md) |
