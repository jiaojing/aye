# aye

> *aye aye, captain. ⚓*

Lightweight AI-pair engineering skills for Claude Code and Codex.

Designed for **solo dev + AI pair programming**. Aye focuses on decisions and evidence that make a delivery reviewable:

- **scope and authorization** — clarify real ambiguity, reuse decisions and authorization, then complete the necessary work.
- **domain boundaries** — make business rules, state ownership and cross-context contracts explicit.
- **acceptance evidence** — define observable results and verify the risks that matter.
- **delivery rhythm** — keep changes understandable and avoid unrelated work.

## Skills

11 个 skill，保留工程判据、领域参考和项目记录协议。目标与方案明确时直接实施，需要规划、建模、审查或交接时使用相应能力。

| 类型 | Skill | 职责 |
|---|---|---|
| Planning | `feature` | 按缺口补充目标、范围、验收、技术决策与交付任务 |
| Modeling | `rust-ddd` | 从业务场景推导 Rust 领域模型，落实到实现与重构 |
| Git | `commit-gate` | 准备可 review 的结果并执行已授权的 commit/push |
| Exploration | `spark` | 未承诺想法的保存、探索与承接；按需记录 proposal |
| On request | `handoff` | 暂停/接力时保存事实、已有决策与恢复位置 |
| On request | `pua` | 明确点名后以领域证据校正方向 |
| Reference | `principles` | 工程取舍、模块能力与依赖契约、bounded context、数据/行为与资源所有权 |
| Reference | `review` | 类型、构造、领域边界、兼容性及测试与实现的双向审查 |
| On request | `axiomatic-review` | 用 FR/DP 矩阵专项分析功能耦合 |
| Reference | `rust-principles` | Rust 类型、crate/模块、API、资源与 unsafe；细节按需读取 |
| Reference | `kotlin-principles` | Kotlin 类型、协程、值语义与 API 兼容 |

## Workflow

按当前请求选择能力，流程说明集中在这里：

```text
想法 → spark（按请求保存或探索）
需要澄清或重要技术决策 → feature（只补缺口）
目标与方案明确 → implementation ↔ review（按风险）
               → 验收结果与交付说明

请求 commit / push → commit-gate
请求暂停 / 接力    → handoff
```

范围、验收和设计由 `feature` 按需要处理，不分设流程入口。协作与授权集中在 [principles](plugins/aye/skills/principles/SKILL.md#协作约定)，Git 操作细节见 [commit-gate](plugins/aye/skills/commit-gate/SKILL.md)。

Rust 业务规则与状态变化使用 `rust-ddd`。统一执行入口和阶段组合遵循 [Rust 设计约定](plugins/aye/skills/rust-principles/SKILL.md#设计约定)，采用 Operation/Request + Service + Layer/Pipeline。新增或重设异步协调机制时先核对 Asyncband。

恢复任务时核对相关任务、最新 handoff 与工作区。历史记录不替代当前请求。

## Usage

### Natural language

Skills 的 description 描述能力与适用情境；按请求语义选择，不依赖长关键词列表。例如：

- “修复这个明确的错误” → 直接定位、实施与验证；缺少关键事实时再对齐。
- “想加搜索功能，先明确目标” → `feature`。
- “记一下，以后再做” → `spark` 保存；“这个想法值不值得做” → `spark` 探索，可以直接对话。
- “先比较计费和支付的职责划分方案” → `feature`，记录重要取舍。
- “给 Rust 预约流程增加读者限制”或“整理这段规则散落的 Rust 流程” → `rust-ddd`，复用或调整模型并完成已授权实现。
- “检查测试是否膨胀，是否反过来扭曲实现” → `review`，按测试质量判据检查受影响的测试组合。
- “提取功能需求，用公理设计检查当前架构能否形成下三角矩阵” → `axiomatic-review`，按证据区分当前矩阵、目标与未知项。
- “测试绿了” → 报告结果；“检查并 commit + push” → `commit-gate`。
- “今天到这，留个接力点” → `handoff`。

### Explicit invocation

Claude Code 使用 `/aye:<skill>`；Codex 可说 `use aye <skill>` 或“用 aye 的 <skill>”。例如 `use aye feature`、`use aye review`、`use aye handoff`。

从 0.16 起，移除 `flow`、`scope`、`acceptance`、`design` 和 `cross-review` 五个独立入口。范围、验收与技术方案统一使用 `feature`；流程导航见本 README。项目已有的 feature、design/ADR、审查记录和 handoff 继续使用，审查轮次不再规定统一文件协议。

从 0.13 起，`/aye:inbox` 并入 `/aye:spark`（Codex 使用 `use aye spark`），保存和探索按请求分别处理；独立的 `/aye:pick` 命令移除，直接在当前任务中要求出选项或拍板。已有 `docs/inbox.md` 和提案文档继续复用。

## Install

### Claude Code

Repo must be public, then:

```
/plugin marketplace add jiaojing/aye
/plugin install aye@dongbai
```

- `jiaojing/aye` is the GitHub repo path (where the marketplace lives).
- `dongbai` is the marketplace name — author/brand namespace, can host multiple plugins in the future.
- `aye` is the plugin name within the marketplace.

### Codex

Repo must be public, then:

```bash
codex plugin marketplace add jiaojing/aye
codex plugin add aye@dongbai
```

For local development:

```bash
codex plugin marketplace add /path/to/aye
codex plugin add aye@dongbai
```

Both marketplaces point at `plugins/aye/`. Codex reads `.agents/plugins/marketplace.json` plus `plugins/aye/.codex-plugin/plugin.json`; Claude Code reads `.claude-plugin/marketplace.json` plus `plugins/aye/.claude-plugin/plugin.json`. Both hosts share the same `plugins/aye/skills/` directory.

## For maintainers

When changing plugin skills or supporting references, bump `version` in both `plugins/aye/.claude-plugin/plugin.json` and `plugins/aye/.codex-plugin/plugin.json` (semver). Commit/push according to the user's authorization when publishing the update. A version bump helps marketplace clients discover a changed plugin snapshot.

Claude Code users must run BOTH `/plugin update aye` AND `/reload-plugins` to switch their running cache to the new version. `/plugin update` alone fetches the new manifest but doesn't reload skills already loaded in the current Claude Code session.

Codex users can refresh the marketplace snapshot and reinstall/update the plugin with:

```bash
codex plugin marketplace upgrade dongbai
codex plugin add aye@dongbai
```

维护者回归场景和本地验证命令见 [evals](evals/README.md)。

## Verify

After Claude Code install, `/plugin` should list `aye` as enabled. Then try:

```
/aye:feature 先规划搜索功能的目标、范围和验收
```

After Codex install, try:

```text
use aye feature，先规划搜索功能的目标、范围和验收
```

The agent should produce a plan for the requested stage. Also check that a concrete bug fix can proceed directly, while a request to compare important technical approaches can use `feature` without repeating settled requirements.

版本变更见 [CHANGELOG](CHANGELOG.md)。

## License

MIT
