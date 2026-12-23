# Sales Follow-up Evidence Bench

**A message marked “sent” is not proof of a meaningful follow-up.**

A dependency-free offline regression suite for a sales workflow or an AI assistant that proposes CRM updates. All 30 cases are fictional. No credentials, contacts, message text, provider SDKs, outbound automation, or company code are included.

## Try it in 30 seconds

**[▶ Try the interactive demo · 无需安装，直接试玩](https://huggingface.co/spaces/yzc666/sales-followup-cutoff-demo)**

Switch from hour 24 to hour 29. The same fictional message changes from `not_verified` to `verified` because delivery evidence becomes available at hour 27. This tests what the report can know at its cutoff, not whether a customer replied or converted.

点击「第 24 小时」和「第 29 小时」，看同一笔跟进为何产生两个不同结果。

[Inspect the original Hugging Face dataset](https://huggingface.co/datasets/yzc666/sales-followup-evidence-bench) to compare the two `case_id` rows below without running code.

| Case | Report cutoff | Expected state |
| --- | ---: | --- |
| `as-of-before-late-receipt` | 24 | `not_verified`: the delivery evidence is not yet recorded |
| `later-cutoff-admits-evidence` | 29 | `verified`: sent at 10, delivered at 20, evidence ready at 27 |

**中文速看：** 同一条虚构消息在第 20 小时送达，但第 27 小时才有可用的送达证据。第 24 小时的报表不能回填「已验证」，第 29 小时的报表可以。这里验证的是送达及跟进证据，不是客户回复或成交。

If your workflow would label either row differently, [share a fictional input and its expected state in Issues](https://github.com/s1166921-png/sales-followup-evidence-bench/issues). Please do not include customer data.

## Reproduce

Python 3.10 or later:

```sh
python evidence.py cases.json
python compare.py
python -m unittest -v
```

| Policy | Result on these designed cases |
| --- | --- |
| A scoped outbound human message exists | 17 false confirmations among 22 cases that should not be confirmed |
| Reference evidence rules | 30/30 exact per-case outputs; 1,440 seeded shuffle checks |

The 30 reference states are 8 verified, 15 not verified, 6 needs review, and 1 coverage unavailable. These are authored test cases, not model accuracy, provider reliability, or real-world incidence.

## What counts in this suite

- An eligible human outbound message, a receipt explicitly asserting delivery, and a substantive review from a trusted human, all associated with the same source, account, inbox, conversation, recipient, and message.
- The input shapes are fictional normalized events. The replay assumes evidence upstream has already been authenticated. A “read” flag alone is not used as an exact delivery time; email server acceptance is not inbox delivery. No status is proof the customer replied, agreed, or converted.
- Occurrence and local receipt times are different. A synthetic message sent at hour 10, marked delivered at hour 20 and logged at hour 27 is *not yet verified* at a report cutoff of hour 24. At a later cutoff it can be verified, without changing what the earlier report knew.
- Replayed events and independent identical assertions do not add evidence. A late “sent” update cannot erase a receipt. A contradictory delivery/failure or a conflicting event ID goes to review; differing review outcomes at the same occurrence time also go to review. Uninstrumented channels are marked unavailable, not counted as misses.
- This is a narrow reference policy. A different provider may have different receipt semantics. An adapter must validate identity and ownership and establish candidate episode and coverage independently. Use ordered evidence or explicit corrections if its contract provides them. JSON integers are fictional hours on a shared clock, not Unix times. A successful CLI run means evaluation produced a report, not that any CRM update was made.

中文：销售侧可先让 AI 推荐相关证据，再由人工确认是否属于有效跟进。发送、送达、登记、客户回应是不同事件，不能合成一个“已联系”。

## Follow-up experiment

[Cutoffs and overlapping opportunities](STUDY.md): reproducible as-of checks, exhaustive fixture ordering, and a synthetic late-receipt grid.

## Research references

- [Chatwoot webhooks](https://www.chatwoot.com/hc/user-guide/articles/1677693021-how-to-use-webhooks): message creation may represent a note rather than a customer message.
- [Twilio outbound status callbacks](https://www.twilio.com/docs/messaging/guides/track-outbound-message-status): callback arrival order is not guaranteed.
- [Postmark delivery webhook](https://postmarkapp.com/developer/webhooks/delivery-webhook): successful delivery means the receiving server accepted the email, not inbox placement.
- [Langfuse evaluation](https://langfuse.com/docs/evaluation/core-concepts): versioned cases and deterministic evaluators are useful for protecting application behavior around an AI feature.
