# Rust 领域建模案例

按当前问题读取相应案例。重点是从行为确定规则归属、公开操作和调用关系；状态类型与签名是局部设计示意，时间窗口给出完整的小值模型，不作为通用领域框架。

## 预约：从规则推导模型与提交

设普通读者同时最多预约 5 本书，研究员适用不同限制；预约还取决于书籍类别、期限和读者在相应分馆的逾期情况。

直接在用例中读取读者字段、数预约、比较类别、计算期限再写多张表，容易使判断散落。把这些步骤各拆成一个 helper，或为每个结果增加 struct，仍需要检查规则由谁负责。

先划清以下职责：

| 概念或边界 | 拥有的含义与责任 | 真实 consumer |
|---|---|---|
| Patron | 读者类别、有效预约与相关逾期事实；判断读者能否发起预约 | 预约用例 |
| AvailableBook | 一次读取中处于可用状态的副本及必要信息 | 预约决策 |
| HoldDuration | 有限期/无限期及起止约束 | 预约决策和后续过期处理 |
| HoldDecision / HoldRejection | 产生的业务事实或明确拒绝 | 提交与结果处理 |
| 仓储或提交单元 | 保护决策所依据的版本，保存状态与必要的待发送事件 | 预约用例 |

Patron 的公开操作可以是 `decide_hold(&self, book, duration, now)`。应用层读取事实并调用它，不重新数预约并判断资格。操作时间作为本次事实提供；是否还需要事件标识，按实际事件契约确定。

一条完整的调用链应能解释：

```text
加载读者状态及其版本、书籍可用事实
    → Patron 判断资格，产生决策或拒绝
    → 提交单元保护读者决策前提与书籍竞争条件
    → 保存结果，按契约返回或传播事件
```

读者上限与书籍独占预约是不同的约束，需要分别明确保护方式。若业务要求立即独占，可以使用适当事务或条件更新；若业务允许先接受请求再补偿，应说明临时状态、冲突与恢复责任。不能从“拆成两个聚合”推导出业务必然接受最终一致性。

读者已有 4 个预约时，两个请求都可能产生接纳决策。第二次提交若遇版本冲突，应重新加载并判断；仅换用新版本保存旧决策会使上限检查失效。聚合返回事件不自动提供原子提交、可靠投递或事件溯源。

对应证据应覆盖第 5 个被接纳、第 6 个被拒绝、取消后再次预约、其他读者类型，以及采用的并发保护。上层如果仍自行解释 `patron.holds.len()` 来决定是否放行，需再核对资格规则是否泄漏。

这个职责划分来自明确的不变量；不要求为其中每一项建立独立 trait、crate 或 Service。小范围变更可以沿现有模型增加行为。

## 独立状态类型与闭合选择

预约操作需要 AvailableBook，取消或借出操作需要 BookOnHold。它们可以独立存在，签名各自表达前提。

只有在确实需要表达“任意一种书籍状态”时，再考虑这样的类型形状：

```rust
enum LoadedBook {
    Available(AvailableBook),
    OnHold(BookOnHold),
    CheckedOut(CheckedOutBook),
}
```

例如，从数据库加载时状态尚未确定，`LoadedBook` 可以承载结果。后续流程已经确定为 AvailableBook 时，继续接收具体类型即可。enum 的闭合集合语义与类型是否共享方法无必然关系；集合的存在也不要求全部操作通过它分发。

反之，领域本身需要表达期限的两种合法选择时，enum 也适合存在于领域内部：

```rust
enum HoldEnd {
    OpenEnded,
    Until(Instant),
}
```

它可以与开始时间共同构成 HoldDuration，由受控入口维护关系约束。数据库、事件和恢复路径需要保留这种语义。将无限期在领域表示为空值、又在后续模型或表结构要求非空，会使合法业务状态无法完整通过系统。

“都提供 id()”不足以证明两个类型需要共同 trait；只有 consumer 实际需要一项共同能力且其语义一致时才抽象。需要复用的计算也可能属于一个普通领域函数或双方拥有的小值类型。

## 转换、视图与状态变化

| 场景 | 推导 |
|---|---|
| 读取已有值的部分信息 | 优先借用或提供明确视图，不必构造另一个完整领域对象 |
| 外部字段恢复为有效期限 | 使用校验构造或 TryFrom，拒绝非法组合 |
| 合法的状态值包入闭合结果 enum | 含义明确的无失败包装可以实现 From |
| AvailableBook 变成 BookOnHold | 有预约人、期限与业务前提，使用明确命名的业务操作 |
| A 想调用 B 的方法 | 先确认行为属于哪个概念；不能仅为调用方法把 A 解释成 B |

同一事实的不同表示通常容易形成自然转换，但这只是理解线索。同一实体的两个状态仍可能具有业务变化；错误封装或公开事件映射也可能是合理的值转换。具体标准契约由 [Rust 工程参考](../../rust-principles/references/engineering.md#2-公共-api-与构造) 维护。

## 时间窗口：小值模型拥有完整规则

通用语义与适用条件见[时间窗口判据](../../principles/references/domain-modeling.md#时间窗口模型承接规则而非只包装字段)。若项目规定 `[start, end)` 且 `start < end`，Rust 可以用私有字段与受控构造落实规则：

```rust
use std::time::SystemTime;

#[derive(Debug)]
pub struct TimeWindow {
    start: SystemTime,
    end: SystemTime,
}

#[derive(Debug, PartialEq, Eq)]
pub enum WindowError {
    EmptyOrReversed,
}

impl TimeWindow {
    pub fn try_new(start: SystemTime, end: SystemTime) -> Result<Self, WindowError> {
        if start >= end {
            return Err(WindowError::EmptyOrReversed);
        }
        Ok(Self { start, end })
    }

    pub fn contains(&self, at: SystemTime) -> bool {
        self.start <= at && at < self.end
    }
}
```

consumer 调用 `window.contains(at)`。增加恢复入口时仍经由受控构造，不能因字段私有就认为直接派生反序列化也已校验；有项目时间类型时沿用其语义。验证覆盖包含起点、排除终点、拒绝空窗口和反向窗口。仅传输两个时间点且没有这些规则时，普通数据结构可以直接使用。

## 多阶段处理：过程也要有模型

设系统按期间处理数据，并依质量策略接纳、部分接纳或拒绝。若编排自行分组、取第一条为基准、依数组位置配对、计算质量，再填入很多结果类型，关键概念仍可能隐藏在流程里。

应从具体规则检查：谁维护同期间输入与基准的对应关系，谁拥有计算，谁判断可接纳性，谁保留跨阶段对象身份与失败原因。既有领域模块可以承担这些责任；只在有效状态或规则归属确有改善时引入新类型。

一条 consumer 调用链应能表达“构造有效输入 → 计算事实 → 策略判断 → 提交或返回”，而不在每个阶段重新解释原始数组。阶段顺序和状态归属明确后，按 [Rust 设计约定](../../rust-principles/SKILL.md#设计约定)组合阶段。

通用判据及更多背景由[小领域模型参考](../../principles/references/domain-modeling.md)维护。重构验证需要检查调用关系和行为；私有 helper 数量或类型名称不能作为验收。

## 来源与采用边界

2026-11-15 静态分析 [ddd-by-examples/library 固定快照](https://github.com/ddd-by-examples/library/tree/5225ff7a0f0c1e0751b91cdd64f925cd001d7555)。借鉴其按复杂度选择局部架构、用预约场景推导规则、独立状态类型和领域/应用分工；本文的 Rust 形状与提交约束是进一步推导，不声称原项目完整实现了它们。

- [设计推导](https://github.com/ddd-by-examples/library/blob/5225ff7a0f0c1e0751b91cdd64f925cd001d7555/docs/design-level.md)：保留不变量与业务取舍的分析，不把规则数量作为聚合划分标准。
- [Patron](https://github.com/ddd-by-examples/library/blob/5225ff7a0f0c1e0751b91cdd64f925cd001d7555/src/main/java/io/pillopl/library/lending/patron/model/Patron.java)：保留决策归属；固定策略不要求逐条定义 Rust trait。
- [读者保存路径](https://github.com/ddd-by-examples/library/blob/5225ff7a0f0c1e0751b91cdd64f925cd001d7555/src/main/java/io/pillopl/library/lending/patron/infrastructure/PatronsDatabaseRepository.java)：单独检查决策版本与提交保护，不把同步事件处理当成原子性证据。
- [书籍乐观锁](https://github.com/ddd-by-examples/library/blob/5225ff7a0f0c1e0751b91cdd64f925cd001d7555/src/main/java/io/pillopl/library/lending/book/infrastructure/BookDatabaseRepository.java)：借鉴版本条件更新，不推断其他聚合已经获得同样保护。

语言语义参照 [Rust 枚举](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html)、[From](https://doc.rust-lang.org/std/convert/trait.From.html) 与 [TryFrom](https://doc.rust-lang.org/std/convert/trait.TryFrom.html)。
