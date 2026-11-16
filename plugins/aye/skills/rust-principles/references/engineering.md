# Rust 工程参考

新增/调整 crate、模块、公共 API、标准 trait、lint 或文档，以及框架集成、语言迁移时读取相关节。
本页拥有工程默认取向；领域、错误/资源的详细语义仍归 [reference.md](../reference.md)，不复制执行协议。

默认取向应直接用于设计，例外说明具体约束与代价；不要把每条建议都弱化为“视情况”，
也不要让通用指南覆盖项目契约、消费者或工具链。一个内部 Cargo library target 不自动等于承诺长期兼容的对外 SDK。

## 1. crate 与模块边界

优先小而内聚的 crate。先问 API 是否确需同处一个 crate，再考虑用子模块收纳；
不必等到完整 bounded context、多个消费者或需要对外发布时才拆包。
拆 crate 是建立编译与依赖边界，不等于增加 trait、通用插件协议或新的 SDK。

- 一个完整抽象的类型、行为、相关错误和局部测试尽量集中；一个文件可以是合适的完整模块。
- 新增第二项职责、独立依赖/平台特性或可收紧的可见性边界时，积极评估拆 crate。
  即使代码很少、只有一个 consumer，也可以有真实收益；不为证明复用而添加第二个 consumer。
- 目录变深、跨模块频繁访问内部项、修改反复连锁，是重新评估边界的信号，不是按行数/目录数自动切分。
- 公共 facade 默认只组织清晰的公开路径，实质行为落在对应实现模块；少量必要接线可以留在入口。
  测试子模块不迫使主体实现再搬一层，不为了让入口只剩 re-export 而拆散同一抽象。
- 当拆包会形成循环、迫使公开私有状态、复制约束，或受 trait coherence 限制时，应保留必要内聚性。
  大型基础库可以有多文件/子模块，但需说明这些 API 为何共同维护；“都属于 runtime”本身不是充分理由。
- 拆分应减少无关依赖和修改影响；涉及编译收益时比较实际 Cargo target/cache，而非保证“包越多编译越快”。
  不为隔离一条 import 增加镜像 trait、转发包或 feature 开关。

Google 的单文件/平铺要求明确标记为 Chromium 规则，服务其细粒度构建目标。
采用“先评估小 crate、完整抽象集中”的方向，不把 Chrome 的文件布局或构建规则强加给 Cargo workspace。
family 分组目录不是 crate，保持项目已有的组织方式。

## 2. 公共 API 与构造

API 表达消费者要做的事，不暴露内部调用旅程。默认保持小 surface：
内部用私有/pub(crate)，真正需要外部消费才公开；doc(hidden) 不是访问控制。

- 构造与转换维护全部入口的不变量，包括字段写入、Default、serde/恢复和派生运算。
  有真实不变量时收紧入口；单纯的数据载体允许公开字段，不强制 getters/newtypes。
- 单位与约束优先类型化。公开 period/容量参数可用 NonZero 或领域类型，不能为“边界只用整数”丢掉约束；
  非零也不证明 fast < slow、单位正确或运算不溢出。
- 含义不明的 bool/同类型参数优先改为命名领域值或明确操作；语义清楚的二值输入不必造两项 enum。
  Builder 用于真实配置组合、关系校验与资源构造，不由参数数量自动生成。
- 所有权按行为表达：只读通常借用，确需保存/消费则接收 owned。
  库参数优先 &str、&[T] 等适当借用；并非每个输入都需泛化成 IntoIterator/AsRef。
  Arc/Box 等表示确有所有权或异构行为契约时可以公开，不为藏类型而创建无语义 wrapper。
- 复用 std 的转换与集合协议；成本/所有权含义保持 as_/to_/into_ 一致。
  项目刻意发布第三方类型时说明身份、版本和依赖，不误称 re-export 已实现隔离。
- `From` 的通常预期是无失败、语义无损、保留值含义且方式明确；可能失败的值转换使用 `TryFrom`。
  业务状态变化、外部动作或存在多种解释时使用明确命名的操作；不为调用另一类型的方法制造缺少语义的转换，同一实体身份也不足以证明状态变化属于 `From`。
- Debug 默认应有诊断价值并隐藏 secret；Default 必须是有效状态；
  Clone/Copy/Ord 等按真实值语义提供，不因字段支持就机械全部 derive。
- API 演进检查下游 implementor、匹配分支、构造方式及 feature/版本约定；
  non_exhaustive、sealed 或兼容 wrapper 是具体演进选择，不用于掩盖已知的闭合协议。

错误分支、opaque error、诊断 context、panic 与恢复的选择归 [错误与恢复责任](../reference.md#错误与恢复责任)。
公开 API 名字和形状整齐，不代表其契约正确。

转换语义依据：[From](https://doc.rust-lang.org/std/convert/trait.From.html#when-to-implement-from)、[TryFrom](https://doc.rust-lang.org/std/convert/trait.TryFrom.html)。

## 3. 标准 trait 是语义契约

检查实际比较/哈希的字段，而不只是“实现了这些 trait”：

- Eq/PartialEq 表达同一相等关系；Ord 的 Equal 与相等一致，PartialOrd 与 Ord 的顺序一致。
- 实现 Hash 时，相等值必须产生相同 hash；反过来不成立，hash 碰撞不是相等。
- 自定义 Ord 与 derive PartialEq 可以共存，只要语义一致。仅凭混用不能报告 bug。
  若排序只看 id，而相等还看 revision，须检查这种不一致；不能靠更换 derive 形式掩盖领域定义。
- 会改变相等/hash/order 的字段，不应在作为集合 key 时被修改到破坏集合契约。
- f64/NaN、大小写归一化、忽略字段和业务身份需要明确约定，不机械要求所有值实现 Eq/Ord。
- 实际手写 trait 或改变其语义时，复用有区分度的相等/排序/集合测试；不为每个普通 derive 另建套件。

违反这些关系通常是逻辑契约错误，不等同于出现 unsafe UB。
unsafe 实现不能把调用方 trait 的逻辑正确性当成内存安全证明。

## 4. guard、任务与失败后的资源

RAII 适合同步资源回收，但必须检查 guard 真正活多久：

- `let _ = acquire_guard()?;` 丢弃返回的 guard，不能让资源保持到作用域末尾；
  用 `let _guard = acquire_guard()?;` 或明确持有/释放。
  这与 `let _ = existing_guard;` 的通配模式不移动已有值不同，不能据此机械替换全部下划线绑定。
- 不能在持有内部锁时无条件调用用户回调；回调可能重入、阻塞或反向获取锁。
  能移出锁时先形成受控材料再调用；确需锁内回调的 API 要说明借用、重入与失败契约。
- Drop 不承接调用方必须获知结果的刷盘/停机；显式 close/shutdown/join 表达失败与等待，
  Drop 的兜底不等于已排空或已观察任务结束。关闭自身被取消后的责任也必须明确。
- 同步锁跨 await、spawn_blocking 的停止、部分 I/O 和预算选取沿 [异步、取消与关闭](../reference.md#异步取消与关闭) 检查，
  不把所有库强制改成同一种 executor 或固定微秒级 yield。

## 5. 文档、lint 与验证

文档解释签名表达不了的前提、单位、顺序、失败、所有权、资源与成本；
公开 fallible/unsafe API 应有实际适用的 Errors/Panics/Safety 说明，不以补空标题达标。
文档示例优先展示真实调用和错误传播，不为所有 getter 制造同义示例。

- 先采用项目既有 fmt、Clippy、doc 和 target/feature 约定，核对 edition/MSRV。
  无既有约定时可建议 lint 集中在 Cargo.toml/workspace 中维护，避免散落 crate 级绝对 deny(warnings)。
- unsafe_op_in_unsafe_fn、undocumented_unsafe_blocks、unreachable_pub 等可作为候选，
  但根据实际风险和生成代码诊断验证后才启用；注释存在不证明 soundness。
- 局部、有理由的 lint 例外优先用 #[expect(..., reason = "...")]，让不再触发的预期暴露；
  cfg/工具链、生成代码和长期条件允许等情况仍可使用带理由的 allow。保持最小作用域。
- 不复制整组 pedantic 或把 bool 参数阈值设为零来代替设计判断。
  新增重要配置/自定义 checker 时，用最小违规样例确认会触发，并检查合法反例不被错误拒绝；
  临时隔离验证通常足够，不默认移植新的 lint 测试平台。
- 修改代码时按风险选择相关 package/target，纯文档不启动 Rust 全量编译。
  review-only 时默认 fmt --check 等只检查模式，不因 skill 要求擅自改文件；
  不为每次交付跑所有 feature 组合、全仓、外部环境或工具目录的示例。
- 工具通过、公开 API 的实际 consumer、独立正确性与性能证据分别报告；
  历史结果、零测试、同源输出一致不替代本次风险的验证。

## 6. 框架调用契约

框架参与参数注入、调度或状态访问时，先核对项目 manifest、lockfile 与对应版本文档，
确认谁构造参数、谁调用函数、数据何时可见，再应用通用 API 与 lint 建议。

- 保留框架要求或文档推荐的合法形式。例如 Bevy 的 Res/Query 系统参数按值传递、框架 prelude 和复杂查询签名，
  不因通用借用或简化规则就修改签名、拆系统或增加包装。
- 普通组件/配置的数据字段可以公开；有需要维护的不变量时保护写入入口。
  不能因框架惯例就放松已有约束，也不为普通数据机械生成 getter 或会 panic 的构造器。
- 检查框架接线产生的实际风险。例如 Bevy 查询的访问冲突、系统依赖顺序、Commands 的生效时点，
  都需按项目版本和调度配置判断；编译通过或直接调用 helper 不足以证明系统运行正确。
  有相关风险时，复用实际调度/启动入口的测试，时间相关行为用受控时间验证。

## 7. 语言迁移与行为兼容

迁移前从公开契约、调用方、旧实现与测试确定有效输入域和可观察行为，按行为设计 Rust API。
重点核对结果顺序与并列处理、空值/缺值、文本编码与 Unicode、整数范围/溢出、错误语义和输出格式。

- 旧测试是兼容性证据；复用有效用例，缺口补少量特征测试，必要时对代表性输入和边界输入做新旧实现对照。
  有限样例全部通过不能单独证明行为等价；旧实现或旧断言也不天然定义正确需求。
- 输入域内的差异按既有兼容性约定与授权处理；输入域未知时说明缺口，不能擅自把 Unicode、整数边界等归为“罕见输入”而改变行为。
  发现旧 bug 或歧义时，依据契约和本次目标决定修正或保留，并说明可观察差异。
- 保留所需行为，按 Rust 所有权与返回值重建实现；手动内存管理、out 参数等仅为源语言偶然结构时可移除，调用方缓冲区复用等真实契约仍需保留。
  需要交接时在项目现有文档记录关键 API/测试对应、保留的 quirks 和有意差异，不强制逐条复制测试或新建 PORTING.md。

## 8. 来源与采纳

2026-10-28 查阅 Morgan Linton 的 [BeautifulRust](https://github.com/morganlinton/BeautifulRust/tree/58757ee890da9b3c8d5b785adc7a8d53cce27307)，
固定 revision `58757ee890da9b3c8d5b785adc7a8d53cce27307`，manifest 版本 1.4.0，MIT。
2026-10-31 增量复核 [1.5.0 快照](https://github.com/morganlinton/BeautifulRust/tree/a9cdcfa94d1330c0d41c7f67764c5f7786fbb71d)，
固定 revision `a9cdcfa94d1330c0d41c7f67764c5f7786fbb71d`；本次补充框架调用契约与迁移兼容。
本页按 aye 的职责重新编写，不安装或原样复制三份 skill，也不复制五份摘要成为第二套规范。

| 查阅路径 | 采纳 | 转换/拒绝 |
|---|---|---|
| skills/rust-best-practices/SKILL.md §4、§9 | 完整抽象、小 crate、公共 API 与标准 trait 检查 | 保留工程默认与例外；不按目录自动拆包，不机械禁止公开 bool/NonZero/Arc |
| 同文件 §6–8、§10–11 | guard、unsafe、文档与显式资源边界 | 详细取消/错误沿用原 reference；不按每条语法规定重构或全量验证 |
| skills/rust-best-practices/references/bevy.md | 按框架版本与真实调用契约判断通用规则的适用性 | 抽取判据，以 Bevy 为例；不搬整份框架指南或全局放宽 lint |
| skills/rust-review/SKILL.md | 位置、规则依据、影响与最小修正 | 合入 review，不预设发现数或报告章节，不把风格偏离冒充阻断 |
| lints/lints.toml、lints/clippy.toml、scripts/check-lints.sh | 有理由的例外、配置与违规样例对应 | 按需选 lint，并验证合法反例；不整包覆盖、不建立新测试平台 |
| skills/rust-port/SKILL.md | 输入域、可观察行为与新旧实现对照 | 不新增 port skill；差异服从兼容契约，不默认舍弃“罕见输入”，不强制 PORTING.md |

具体 Rust 语义以一手依据核对：
[Google 小 crate 与 Chromium 布局](https://google.github.io/styleguide/rustguide.html#small-crates)（2026-10-28 查阅）、
[Rust API Guidelines](https://rust-lang.github.io/api-guidelines/)、
[Ord](https://doc.rust-lang.org/std/cmp/trait.Ord.html)、
[Hash](https://doc.rust-lang.org/std/hash/trait.Hash.html)、
[析构作用域](https://doc.rust-lang.org/reference/destructors.html#drop-scopes)、
[lint expectation](https://doc.rust-lang.org/reference/attributes/diagnostics.html#the-expect-attribute)、
[Bevy 系统参数](https://docs.rs/bevy_ecs/latest/bevy_ecs/system/trait.SystemParam.html)、
[Bevy 查询冲突 B0001](https://bevy.org/learn/errors/b0001/)、
[ApplyDeferred](https://docs.rs/bevy_ecs/latest/bevy_ecs/schedule/struct.ApplyDeferred.html)（2026-10-31 查阅；使用时匹配项目版本）。
