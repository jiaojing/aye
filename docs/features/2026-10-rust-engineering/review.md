# aye skill 审查与 BeautifulRust 采纳

状态：2026-10-28，源仓库原工作区干净；实施与定向验证完成。用户已追加授权本轮 commit + push；交付提交见本文件 Git 历史，结果以 Git 回执为准。安装缓存未刷新。
基线：a942af7；BeautifulRust 固定 58757ee890da9b3c8d5b785adc7a8d53cce27307（1.4.0）。

## 实际审查范围

- 全读 14 个 SKILL.md：flow、spark、feature、scope、acceptance、design、commit-gate、handoff、
  cross-review、pua、principles、review、rust-principles、kotlin-principles。
- 深读 rust-principles/reference.md、principles/references/domain-modeling.md、
  review/references/test-quality.md 与 kotlin-principles/reference.md，检查 README、双 manifest 和 marketplace 指向。
- BeautifulRust 三份 skill、lint 配置与检查脚本用于对照；语义按 Google/Rust 官方依据核对。
- 未逐行复审 Operation/Asyncband/生命周期所有示例实现，未运行全部示例或独立模型盲测；
  结构检查与下列走查不能证明实际客户端自动命中/行为质量。

## 按优先级的结果

未发现阻断性的流程/授权缺陷；以下是有证据的指导缺口，不冒称生产代码 bug。

### R1 · P2 · 代码组织默认取向不完整（已修正）

位置：原 rust-principles/SKILL.md“类型、行为与封装”末项，
reference.md“文件模块与目录模块”中“实现增多时，目录入口…”。
两处解释了加目录，却没有先评估 crate 边界的正向默认；新增独立职责时可能持续扩展大包。
修正：入口明确优先小 crate/完整叶模块，详细判据归 engineering.md §1；
保留源码/错误映射 showcase，但不把它的分文件粒度当统一模板。
验收：小而独立的单 consumer 能力可拆；同一抽象加测试子模块不强制拆；coherence/状态封装可保留内聚。

### R2 · P2 · Rust 公共 API / trait / lint 缺少可定位的工程分支（已补齐）

位置：原 rust-principles/SKILL.md“按需深入”“Public API”，reference.md“错误与恢复责任”。
已有领域与资源语义，但缺少系统的公共构造/标准 trait/工程验证判据；
模块 Error 默认 enum 也未明确只传播诊断时的隐藏表示选择。
修正：工程内容归新 reference，入口只路由；错误契约由调用动作决定。
验收：检查实际 Eq/Ord/Hash 关系而非 derive 形式，公共 NonZero/bool/Arc 不是自动缺陷，
不为内部 crate 强制制造对外 SDK 演进层。

### 采纳护栏 · review 与既有流程保持一致

review 原来已要求位置、触发、影响与最小修复。本轮只明确规则来源不能替代因果证据，
工程偏好不自动升级为阻断；按风险复用工具，不引入固定全库审查或发现数量。
其余 12 个 skill 的职责与授权未发现需要修改的实质问题，保持原样，不为“每个模块都改一点”凑项。

## 明确保留

- flow 的按需导航、feature/spark 的承诺边界，以及 scope/design 的复用既有决定。
- acceptance/review 对测试与实现的双向审查，不把旧断言、当前实现或同源输出当独立权威。
- commit-gate 的 commit/push 分别授权、handoff 按请求、cross-review 仅管理已要求的轮次。
- 原 Rust/Kotlin 的取消、错误、unsafe 与项目规范协作；不复制成第二套长入口。
- 原可运行示例与其真实行为测试，不因新增小 crate 默认而重写为机械目录模板。

## 场景走查

以下为源码/规则走查，不是独立模型评测：

| 场景 | 应作判断 |
|---|---|
| 单 consumer 的协议解析有独立依赖/可见性边界 | 可以拆小 crate，不要求对外发布 |
| 主体实现仅增加 tests 子模块 | 不迫使实现搬层或拆包 |
| period 用公开 NonZero、明确的 set_enabled(bool) | 无额外语义问题时保留 |
| 手写 Ord 与 derive Eq/Hash 使用相同字段 | 不仅因混用判错；核对 PartialOrd |
| 比较忽略 revision，而相等包含 revision | 指出具体语义不一致及集合 consumer 风险 |
| 纯文档 review、用户未授权实现 | 不运行 Rust 全仓，不修改被审代码，不 commit/push |
| 只有资源停止请求，没有等待完成证据 | 不能宣称已回收；沿原生命周期参考核对 |

## 实际验证与未验证

已执行：

- skill-creator 自带 quick_validate.py：14/14 入口通过。系统 Python 缺 PyYAML，改用本机已缓存的
  `uv run --offline --with pyyaml python .../quick_validate.py <skill-directory>`，未给 aye 添加依赖。
- 24 份活跃 Markdown（README、skill/参考与本轮文档）：53 条本地引用、5 处本地 Markdown anchor 检查通过。
  两份 plugin manifest 同为 0.14.0，两份 marketplace 仍指向 plugins/aye；14 个 skill 名称不变。
- rustc 1.99.1，临时 self-contained 检查以 `--edition 2021 --test -D warnings` 编译，3/3 通过：
  自定义 Ord 与 derive Eq/Hash 可一致、忽略 revision 的比较可以违反相等关系、
  返回 guard 的丢弃/命名绑定与已有 guard 的通配模式具有不同存活行为。
  刻意验证的下划线锁写法在测试局部带理由 allow，未改变源项目 lint 或语义规则。
- 同一 rustc 以 `--crate-type lib -D warnings` 验证 #[expect]：
  确实触发 unused_variables 的正控编译通过；已无违规的负控以 unfulfilled_lint_expectations 非零退出。
  后者是预期拒绝，不是 aye 构建失败。
- 逐项检查本轮 diff、入口/详细参考的 owner 与条件路由；`git diff --check` 通过。
  示例 Rust 源码、Cargo manifests/lock、其他 12 个入口和客户端缓存均未改动。

上述临时语义检查验证 Rust 规则，不冒充 aye 的自动路由或实际模型行为评测。
未跑全部 Rust/Kotlin 示例、未执行第三方付费 eval、未启动独立 agent/客户端加载测试；
没有引入评测平台或移植 lint 配置。源仓库更新不等于当前会话已载入 0.14.0。
