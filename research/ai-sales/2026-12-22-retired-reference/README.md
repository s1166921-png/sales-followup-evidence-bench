# 查得到旧编号，不等于还能用旧编号

**AI 销售研究 · 2026-12-22** · `2026-12-22-ai-sales-retired-reference`

客户用旧编号 A 来找同一件事。说「再加一个 B」，当前显示 A 和 B；说「把 A 换成 B」，仍可用 A 找到这件事，但当前只显示 B。若两条更新都要替换已经停用的 A，交给人工复核，不按最新一条猜。

## 直接复现

下载同目录的 [replay.mjs](./replay.mjs)，用 Node.js 运行，不用安装依赖：

```sh
node replay.mjs
```

最后一行应为 `Correct out of 10: 5 / 8 / 10`。

| 规则 | 判对 |
| --- | ---: |
| 查到历史 A，就把 A 当作当前值 | 5/10 |
| 查到 A 的历史后，只取最后一条可见更新的值 | 8/10 |
| 保留 A 供查找，按明确的新增、替换、停用逐条更新当前集合 | 10/10 |

三条规则共用同一案例范围、业务生效时点和记录可见时点。十个案例是手工构造的，覆盖另案同号、提前登记、迟登记、两次相继替换、冲突和停用。把这十组输入逐组倒序再跑，结果不变；这**不**覆盖同一生效时点的冲突。例如在同一时刻既把 A 换成 B 又新增 A，没有可信处理顺序就不能从行顺序判断当前答案。

## 来源与边界

腾讯论文 [Remembering What Still Holds, arXiv v1 §3.1–3.2](https://arxiv.org/html/2612.30884v1) 讨论如何在广告主支持里分别处理新增与替换，并让旧记录仍可被查到。该论文出现在 [12 月 21 日 Hugging Face Daily Papers](https://huggingface.co/papers/date/2026-12-21)。

本页只借鉴这一设计，用十个虚构案例重放手写规则。没有运行论文系统、MemJev 或其他模型；不评估自然语言抽取、权限、证据真假、真实节省时间或生产效果。旧编号只用于当前授权范围内的查找，不代表可以跨客户、跨商机复用资料，更不授权改 CRM 或发送消息。

**English summary:** An old reference can locate a handoff without being valid for the next step. “Add B” leaves A and B current; “replace A with B” does not. The three toy policies score 5/10, 8/10, and 10/10 on authored cases, not on real CRM data.
