# One customer, two opportunities: which follow-up counts?
## 同一客户、两个商机，别把一条跟进重复算两次

A customer has two open opportunities, A (hour 8) and B (hour 12). One fictional human message is sent at hour 13, delivered at 14 and substantively reviewed at 15. The trusted association to opportunity A is recorded at hour 27. A conversation-and-time filter would treat both opportunities as followed up. This independent adapter implements the association requirement identified in [the original study](../../STUDY.md#follow-up-evidence-and-reporting-cutoffs).

**Try from the repository root, Python 3.10+, no dependencies:**

```sh
python examples/opportunity-binding/replay.py
python -m unittest -v
```

The first command prints four JSON lines:

| Cutoff | Opportunity | Conversation + opening time only | Explicit binding |
| --- | --- | --- | --- |
| 24 | A | verified | needs_review: missing_binding |
| 24 | B | verified | needs_review: missing_binding |
| 29 | A | verified | verified; evidence_ready_at = 27 |
| 29 | B | verified | not_verified |

The same message is no longer attributed twice. Missing association is **unknown**, not a failed contact. This is a designed four-view replay of one message, not a measurement of duplicate counting, business performance or model accuracy.

## Reuse the policy

```python
from opportunity_binding import evaluate_for_opportunity

# case: the original evidence.py input, using the selected opportunity's opening.
# Each binding is a trusted, explicit message-membership assertion.
bindings = [{
    "scope": case["scope"],
    "message": "m1",
    "opportunity": "A",
    "recorded": 27,
}]
result = evaluate_for_opportunity(case, "A", bindings)
```

The scope is the existing five-part source/account/inbox/conversation/recipient key; the message and opportunity IDs must be stable within that scope. Use the target opportunity's correct opening time and authorized complete source evidence. Bindings available only after the cutoff cannot confirm the earlier view. Repeated identical associations are deduplicated, conflicting distinct opportunities go to review. For a verified result the reported evidence time is the maximum of the selected message's evidence clock and the earliest association availability for each current candidate; this is a conservative readiness clock for the current view, **not** the historical first-verification instant or proof that all source events were available then.

This is deliberately conservative: any potentially eligible human message with a missing or conflicting association blocks attribution, even when another message has an explicit binding. An unresolved contradiction from the original conversation-level evidence checker also blocks attribution; independent scoped evidence and an explicit source correction policy are future integration work. A message that legitimately covers multiple opportunities, superseding corrections, association authenticity, source completeness and tenant permissions are outside this policy. The helper cannot infer ownership from customer identity, time, or AI confidence, and does not send messages or write CRM milestones.

中文：两个并行商机都在同一客户会话里。只有明确且在报表截止时间前可用的商机关联，才允许把送达证据归给对应商机；归属不明或冲突时人工复核。不能把一条消息算成两次跟进，也不能把未知算成未送达。

16 new tests plus the original 5 passed on fictional inputs, including late and conflicting bindings, different accounts, pre-opening messages, missing coverage, contradictory delivery, reverse ordering and the command-line demo. The original 30-case benchmark remains unchanged.
