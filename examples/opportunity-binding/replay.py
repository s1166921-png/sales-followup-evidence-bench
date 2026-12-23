"""Two fictional opportunities, one delivered message, one late explicit binding."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evidence import evaluate
from opportunity_binding import evaluate_for_opportunity

scope = ["crm", "account", "inbox", "customer-1", "recipient-1"]
events = [
    dict(scope=scope, event_id=eid, message="m1", kind=kind, value=value,
         at=at, recorded=at)
    for eid, kind, value, at in [
        ("e1", "message", "human_outbound", 13),
        ("e2", "receipt", "delivered", 14),
        ("e3", "review", "substantive", 15),
    ]
]
bindings = [dict(scope=scope, message="m1", opportunity="A", recorded=27)]

if __name__ == "__main__":
    for cutoff in (24, 29):
        for opportunity, opened in (("A", 8), ("B", 12)):
            case = dict(scope=scope, opened=opened, cutoff=cutoff,
                        covered=True, events=events)
            result = evaluate_for_opportunity(case, opportunity, bindings)
            print(json.dumps(dict(cutoff=cutoff, opportunity=opportunity,
                unscoped=evaluate(case)["state"], scoped=result["state"],
                routing_reason=result["routing_reason"],
                evidence_ready_at=result["evidence_ready_at"])))
