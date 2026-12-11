# Follow-up evidence and reporting cutoffs

A supplemental reproducibility study, same fictional cases; the 30-row dataset and its labels are unchanged.

```sh
python study_as_of.py
```

- **Cutoff stability:** 1,080 checks (36 cutoffs × 30 cases) compared replaying the full stream with replaying only the records actually available by each cutoff. Exact outputs agreed. All 1,034 fixture event permutations also reproduced the curated expected output.
- **Late evidence:** In a balanced 108-cell fictional grid, 72 deliveries occurred by illustrative hour 24; only **43** were verified from evidence available at hour 24. Looking back after all evidence arrived confirms **72** deliveries by that same hour. Meanwhile the sent-only baseline calls another **36** timely although delivery occurred after hour 24. The grid is designed to expose the difference, not estimate any company's latency or success rate.
- **Reopening:** If a new opportunity opens at hour 24, a send from hour 10 does not qualify. If two opportunities overlap, the same contact could qualify for both by time and conversation alone. Use an explicit opportunity/episode association before writing a customer's milestone. The reference program is intentionally a one-episode replay; its scope is passed in, not inferred.

The product implication is that a wait queue, a frozen management report, and a retrospective correction are different views. Keep the original cutoff and show later evidence as a labeled revision. Show the difference between the time a reply was delivered and when its evidence arrived; don't set a service-level target from this synthetic grid.

[Feast point-in-time joins](https://docs.feast.dev/getting-started/concepts/point-in-time-joins) is a precedent for referencing what was knowable at a given time, not a claim it handles this benchmark's two clocks. [Chatwoot's status service](https://github.com/chatwoot/chatwoot/blob/develop/app/services/messages/status_update_service.rb) illustrates that a live application's allowed status transitions are a separate policy: the source inspected accepted transitions to/from failure and rejected backwards normal statuses. The stricter conflicting-evidence action in this suite is intentional and is not a claim about Chatwoot's behavior on any deployment. See [Chatwoot webhooks](https://www.chatwoot.com/hc/user-guide/articles/1677693021-how-to-use-webhooks) for the source-side example.
