# CRM activity visible on a deal ≠ verified follow-up on that deal

**Try it** (Python 3.10+, standard library, repository root):

```sh
python examples/association-provenance/replay.py
python -m unittest discover -q
```

A single automatically linked email can look exactly like an explicit deal membership in a CRM export. Treating every link as a trusted assertion can credit the wrong deal; treating multiple automatic links as conflicting business assertions can also block valid evidence.

The [HubSpot activity-association guide](https://knowledge.hubspot.com/records/associate-activities-with-records) (updated September 21, 2026) documents automatic timeline links to recent open deals, channel-specific exceptions, and copying prior activities into a new deal. It illustrates the distinction between visibility and business attribution. This example is vendor-neutral; it does **not** establish whether an export exposes the required provenance and is not a HubSpot connector.

The new `association_provenance.evaluate_associations(case, opportunity, rows)` wrapper leaves the existing opportunity-binding evaluator untouched. Each association row has scope, message ID, opportunity ID, recorded time, and caller-classified origin:

- `trusted_single`: independently authenticated single-opportunity assertion of immutable message membership; **not** an ordinary manually attached timeline record.
- `trusted_multi`: independently established multi-opportunity membership, outside the single-deal contract. Suppresses candidate single bindings so the underlying evaluator routes to review; does not assert the source was wrong.
- `visibility`, missing, or any other origin: never promoted to a trusted assertion.

Only in-scope rows observed on or before cutoff enter the gate. The original evidence remains untouched, including delivery/review and historical timestamps. Late trusted evidence never rewrites the earlier cutoff. The downstream evaluator retains conservative review for missing or conflicting binding and unsupported coverage. A visible multi-deal marker with no eligible single claim is reported as `missing_binding` (no admissible single-deal assertion), not a delivery failure.

| Fictional case | All links as bindings | Typed-source gate |
|---|---|---|
| One automatic link A | verified | needs_review |
| Automatic links A/B | needs_review | needs_review |
| A/B + trusted A recorded h27, report h24 | needs_review | needs_review |
| Same, A at h29 | needs_review | verified (ready h27) |
| Same, B at h29 | needs_review | not_verified |
| No deal link | needs_review | needs_review |
| Deliberate multi-deal membership | needs_review | needs_review |
| Pre-opening activity copied to new deal | not_verified | not_verified |

Eight independently authored expected state labels: **5/8 vs 8/8**. The first baseline intentionally violates the existing helper's trusted-input contract, illustrating why a provenance gate is needed upstream. It is not a vendor, model, or production benchmark. The 13 new tests also cover unknown origin, order independence, no mutation, scope, cutoff and unavailable evidence. No provider API or credentials used; no writes, resends, actual integration or automatic customer contacts.

Chinese: 同一条微信/邮件显示在某个商机的时间线，并不等于业务上归属于该商机。必须由可信来源确认单一归属；仅有链接、旧活动复制或合法多商机归属，不擅自算作跟进。无归属不代表发送失败。原始记录应保留以供复核。
