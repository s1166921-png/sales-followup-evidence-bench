# AI 销售交接：CRM 最新记录，不一定是现在该接手的人

*AI sales research note · 2026-12-20 · `2026-12-20-ai-sales-owner-handoff`*

转派在第 15 小时登记，第 30 小时才生效。第 24 小时问“此刻该谁跟进？”，仍应显示原负责人。反过来，第 28 小时才补录的事实，也不能假装第 24 小时已经知道。

## 一条命令复现 / Reproduce

在仓库根目录运行（Node.js，无额外依赖）：

```sh
node research/ai-sales/2026-12-20-owner-handoff/replay.mjs
```

| 规则 | 原顺序（11 个虚构案例） | 位置排列（37 次回放） |
| --- | ---: | ---: |
| 直接取最新登记 | 4/11 | 12/37 |
| 限定同一机会，只看登记时间 | 8/11 | 23/37 |
| 限定机会，同时核对生效时间和证据可见时间 | 11/11 | 37/37 |

37 是排列回放次数，重复载荷按位置计算；按各案例内序列去重是 34，不是 37 个新案例。证据冲突时标为人工复核；没有证据和明确取消分配是不同状态。

**English summary.** A transfer logged at hour 15 but effective at hour 30 does not change the owner at hour 24. In 11 deliberately constructed fictional cases, a two-clock, opportunity-scoped rule matched all expected labels. This is an offline replay, not a model or production routing benchmark.

本期只研究“现在该谁接手”，不是现有 30 条跟进证据数据的更新。没有接入 CRM、自动转派或对外触达，也没有测量模型表现或真实工时。两种时间不能替代真实的来源、纠错规则或权限校验。

概念参考：[Martin Fowler，Bitemporal History](https://martinfowler.com/articles/bitemporal-history.html)。选题检查：[Hugging Face Daily Papers](https://huggingface.co/papers/date/2026-12-18)，发布检查时最新可见为 12 月 18 日；本期是原创规则回放，不是论文复现。
