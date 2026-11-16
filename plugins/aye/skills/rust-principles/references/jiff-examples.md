# Jiff 设计案例

这些案例说明 aye 已有原则如何落实到真实 Rust API。按当前问题选读，关注问题、实现及代价；不把 Jiff 的实现形式当成项目必须遵守的模板。

来源：[BurntSushi/jiff 固定快照](https://github.com/BurntSushi/jiff/tree/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee)，revision `3b1bdf9d787e23ae840cf32e765caac32b7ad8ee`，版本 `1.0.0`，MIT / Unlicense，2026-11-16 静态查阅。可用已有本地 checkout 按下列符号查找；路径与结论以该快照为准。

## 1. Span 与 SignedDuration：区分含义相近的值

**问题**：日历中的“一天”和固定的“24 小时”在夏令时切换附近可能得到不同结果；月份也没有固定秒数。

**实现**：`Span` 分别保留年月日等单位，`SignedDuration` 表达固定时长。`Span::total` 等操作在涉及非固定单位时要求参考日期；对于日与周，也可以由调用者明确选择一天固定为 24 小时的假设。类型与操作共同保留正确计算所需的含义和上下文。

**对应原则**：[领域模型的语义与规则归属](../../principles/references/domain-modeling.md#成立的判据)、[公共 API 的单位与约束](engineering.md#2-公共-api-与构造)。

**适用边界**：当相同数字在业务中具有不同计算规则时，考虑分别建模；仅有显示格式或字段名称不同，不足以要求增加类型。

源码：[两种 duration 的设计理由](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/DESIGN.md#why-are-there-two-duration-types)、[Span 的非固定单位与换算示例](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/crates/jiff/src/span.rs#L470)。

## 2. Span::fieldwise：让调用者明确选择比较语义

**问题**：`120.minutes()` 与 `2.hours()` 表示相同固定时长，却具有不同字段；涉及月份时，比较实际时长还需要参考日期。

**实现**：`Span` 不实现默认的 `PartialEq<Self>` / `Eq`。`Span::compare` 比较实际时长，允许提供必要上下文并返回错误；`fieldwise()` 返回实现字段相等语义的 `SpanFieldwise`，用于确实需要比较表示的场景。

```rust
assert_ne!(120.minutes().fieldwise(), 2.hours().fieldwise());
assert_eq!(120.minutes().compare(2.hours())?, Ordering::Equal);
```

**对应原则**：[标准 trait 是语义契约](engineering.md#3-标准-trait-是语义契约)。上例摘取调用形状，需导入 `jiff::ToSpan` 与 `std::cmp::Ordering`，并在可传播错误的上下文使用。

**适用边界**：当合理比较需要额外上下文或可能失败时，提供明确操作；已有自然且无歧义的相等关系时，正常实现标准 trait。

源码：[Span 的比较契约与示例](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/crates/jiff/src/span.rs#L287)。

## 3. AmbiguousOffset 与 Disambiguation：分开表达事实和策略

**问题**：本地时间可能落在时钟向前跳过的空档，也可能在时钟拨回时出现两次。检测到歧义还不能决定业务是否接受它。

**实现**：`AmbiguousOffset` 表达无歧义、`Gap` 和 `Fold`，保留转换前后的偏移。`AmbiguousTimestamp` 提供 `compatible()`、`earlier()`、`later()`、`unambiguous()` 等操作，`Disambiguation` 则让调用者把策略作为运行时配置传入。

**对应原则**：[计算事实与策略判断的职责](../../principles/references/domain-modeling.md#多组数据处理过程模型不能只靠结果类型)、[固定策略可以用函数或值表达](../../rust-ddd/SKILL.md#落实为-rust-模型)。

**适用边界**：当同一事实有多种合法处理策略时，保留事实有利于复用。业务已规定唯一处理方式时，可以由领域操作直接执行，不必为每种失败增加中间类型或策略 trait。

源码：[歧义类型与策略](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/crates/jiff/src/tz/ambiguous.rs#L80)、[compatible 的实现](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/crates/jiff/src/tz/ambiguous.rs#L486)。

## 4. ZonedDateTime::checked_add_span：公开操作拥有规则和顺序

**问题**：同时增加日历跨度与固定时间时，调用者若自行拼接日期计算、时区转换和消歧，很容易选错顺序或丢失上下文。

**实现**：`checked_add_span` 在存在日历部分时，先对 civil 日期计算日历部分，再结合时区消歧，最后增加固定时间部分。只有时间部分或只有日历部分时有相应快捷路径。公开的 `checked_add` 把这些规则封装在带时区的模型中。

**对应原则**：[模型拥有规则，consumer 表达意图](../../principles/references/domain-modeling.md#成立的判据)、[用真实调用验证规则归属](../../rust-ddd/SKILL.md#用实现验证模型)。

**适用边界**：复用的是“必要上下文和规则顺序有明确负责位置”。领域函数同样可以承担该职责；不能由此要求所有逻辑都成为成员方法或套入 Service/Pipeline。

源码：[checked_add 与 checked_add_span](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/crates/jiff/src/zoned.rs#L2317)。

## 5. ZonedDateTimeWith::build：在组合边界验证跨字段约束

**问题**：把 10 月 31 日改成 11 月 30 日，若每次修改都立即构造日期，先改月份就会遇到不存在的 11 月 31 日。合法的最终修改不应取决于先设置哪个字段。

**实现**：`with()` 返回修改配置，允许 `.month(11).day(30).build()`。最终在 `build` 中构造有效日期，再处理偏移冲突与时区歧义；尚未验证的修改配置与有效 `ZonedDateTime` 是不同类型。

**对应原则**：[构造维护不变量，Builder 服务真实组合约束](engineering.md#2-公共-api-与构造)。

**适用边界**：有跨字段约束或批量更新语义时，集中验证可以避免无效中间状态。参数多本身不要求 Builder；独立约束仍可在适当入口提前检查。

源码：[ZonedDateTimeWith 的使用示例](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/crates/jiff/src/zoned.rs#L5056)、[build 的实现](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/crates/jiff/src/zoned.rs#L5171)。

## 6. 具体类型 TimeZone：控制泛型向公共 API 的传播

**问题**：时区有固定偏移、POSIX 规则与 TZif 数据等不同表示。若把时区能力暴露为泛型，使用带时区日期的上层结构与函数也可能需要携带类型参数。

**实现**：`TimeZone` 是封装不同表示的具体类型，`ZonedDateTime` 持有它。调用者使用统一的值与操作，内部表示的选择不会传播到其类型签名。

**对应原则**：[公共 API 控制暴露范围与所有权](engineering.md#2-公共-api-与构造)、[按真实能力需求选择抽象](../../rust-ddd/SKILL.md#落实为-rust-模型)。

**适用边界**：Jiff 为简化使用付出了限制外部时区行为扩展、以及 `TimeZone` / `ZonedDateTime` 无法直接 `Copy` 等代价。当前 consumer 确需外部行为实现、借用或静态分发时，仍应考虑相应 trait 与泛型设计。

源码：[TimeZone trait 与 Copy 的设计取舍](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/DESIGN.md#why-isnt-there-a-timezone-trait)、[TimeZone 类型](https://github.com/BurntSushi/jiff/blob/3b1bdf9d787e23ae840cf32e765caac32b7ad8ee/crates/jiff/src/tz/timezone.rs#L260)。
