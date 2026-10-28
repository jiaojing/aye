# Rust 工程参考与 aye skill 审查

## Feature

吸收 BeautifulRust 的有益工程指导，并核对 aye 14 个 skill 的职责、触发、引用、授权与验证边界。
使用现有 rust-principles/review；不并装第三方 skill，不把它的整套规则覆盖到业务项目。

### Scope

- 积极的小 crate / 完整叶模块默认取向，API/标准 trait、guard、文档与 lint 的条件化工程参考。
- 保留原错误/异步/unsafe 参考，收敛重复与旧示例的职责说明。
- 14 个入口与主要共用参考的静态审查；有证据的修正及有限场景走查。
- 两份 plugin manifest 同步至 0.14.0；不安装、不刷新当前缓存。2026-10-28 用户追加授权本轮 commit + push。
- 不重写示例、移植 lint 平台、引入 rust-port 或改变 Cauldron 的项目规则。

## Acceptance

- [x] Rust 工程内容有唯一参考 owner，短入口按具体任务路由，未扩大为“提到 Rust 全加载”。
- [x] 优先小 crate 不等于自动按目录拆分，也不要求多个消费者/公开 SDK；完整抽象不按类型种类拆散。
- [x] 区分语言硬契约、项目约定与工程默认；保留 bool、NonZero、Arc、opaque error 的合法使用。
- [x] 来源固定 revision 并说明采用/拒绝，14 个 skill 名称与授权语义保持。
- [x] frontmatter、本地链接、manifest 一致性、有限语义/场景验证及 diff 检查通过。

## Tasks

- [x] 盘点并审查 14 个入口及相关共用参考，核对 BeautifulRust 与一手依据。
- [x] 实施工程参考、入口路由、review 报告判据及版本/README 更新。
- [x] 定向验证与证据回写完成；交付提交见本文件 Git 历史，提交/推送结果以 Git 回执为准。未刷新客户端，不自动进入下一轮审计。

## Notes

判断与采纳正文：[Rust 工程参考](../../../plugins/aye/skills/rust-principles/references/engineering.md)。
审查结果与验证：[review.md](review.md)。已有业务项目约束不由本次插件更新替代；
源仓库的版本更新不等于当前客户端已发现、加载或执行新 skill。
