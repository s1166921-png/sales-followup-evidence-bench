# Webhook timed out ≠ customer message failed
## CRM integration regression example / AI 销售接入示例

A gateway delivers a fictional sales message and reports delivery. Its separate webhook response arrives too late. If the CRM integration converts that transport timeout into a message-delivery failure, a correctly delivered message may be flagged for unnecessary review or a human may resend it.

**Run from a clone of this repository (Python 3.10+, no dependencies):**

```sh
python examples/transport-timeout/replay.py
```

Expected last line: `Correct: naive 7/10, typed 10/10`.

Both views use this repository's actual `evidence.evaluate` policy. The only difference in the authored inputs is whether a **known transport-only timeout** is mistakenly encoded as a delivery receipt. For a message with an independently verified delivery and substantive review the mistaken mapping returns `needs_review`; the typed evidence returns `verified`. Without delivery evidence, timeout alone never makes a follow-up verified. A genuine contradictory provider receipt still returns `needs_review`. Unknown failure provenance also stays in review; do not silently discard it.

| Fictional cases | Correct state |
|---|---|
| Delivered and reviewed, known transport timeout before/after delivery | verified |
| Timeout alone; provider failure alone; delivery evidence after cutoff; no substantive review | not_verified |
| Conflicting provider receipts or unresolved failure provenance with delivery | needs_review |
| Timeout for a different message or recorded after cutoff | verified (given independent scoped evidence) |

The accompanying ten hand-authored controls include repeated normalized shapes and reverse-order checks, not ten independent real-world events. This example does not implement a provider parser, receipt authentication, send/retry decisions, or any live workflow; it does not erase transport diagnostics. The two views are authored from known fictional origins, not an inferred classification from arbitrary status text. No automatic resend. Source clocks, scope, coverage and trust must be established separately.

中文：同一条消息已送达，但 Webhook 响应超时，并不等于客户没收到。只有可证明为传输层超时的信号才与送达证据分开；真正的送达矛盾或无法判清来源仍须复核。这里验证的是截至报表时间的跟进证据，不是客户回复或成交。

## Why this example exists

A developer reported this scenario in [Chatwoot #16415](https://github.com/chatwoot/chatwoot/issues/16415) on v4.19.1; [proposed fix #16431](https://github.com/chatwoot/chatwoot/pull/16431) was open when checked on Dec 23, 2026. The latest official [v4.21.0 release](https://github.com/chatwoot/chatwoot/releases/tag/v4.21.0) and its [webhook status path](https://github.com/chatwoot/chatwoot/blob/v4.21.0/lib/webhooks/trigger.rb) / [status transition service](https://github.com/chatwoot/chatwoot/blob/v4.21.0/app/services/messages/status_update_service.rb) were inspected. The source still contains a path that converts failures into a message status update, and allows a transition to failed. This is a source inspection, not a live test of Chatwoot v4.21.0 or an assessment of whether a particular installation is affected. The independent replay checks our own normalized input boundary, not Chatwoot or its proposed fix.
