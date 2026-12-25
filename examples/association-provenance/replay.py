"""One-command synthetic CRM provenance replay; no CRM or network calls."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from association_provenance import evaluate_associations
from opportunity_binding import evaluate_for_opportunity

scope = ["crm", "fictional-org", "inbox", "customer-1", "recipient-1"]
events = [
    dict(scope=scope,event_id="m1-"+kind,message="m1",kind=kind,value=value,
         at=hour,recorded=hour)
    for kind,value,hour in [("message","human_outbound",13),
                            ("receipt","delivered",14),("review","substantive",15)]
]

def link(op="A",origin="visibility",recorded=15):
    return dict(scope=scope,message="m1",opportunity=op,recorded=recorded,origin=origin)

auto = [link(),link("B")]
later = auto + [link(origin="trusted_single",recorded=27)]
multi = [link(origin="trusted_single"),link("B","trusted_multi")]
fixtures = [
    ("one visible deal", "A", 8, 24, [link()], "needs_review"),
    ("two visible deals", "A", 8, 24, auto, "needs_review"),
    ("explicit attribution not yet recorded", "A", 8, 24, later, "needs_review"),
    ("explicit attribution now recorded", "A", 8, 29, later, "verified"),
    ("other opportunity not credited", "B", 12, 29, later, "not_verified"),
    ("no opportunity link", "A", 8, 24, [], "needs_review"),
    ("deliberate multi-deal membership", "A", 8, 24, multi, "needs_review"),
    ("old message copied into newly opened deal", "A", 17, 24, [link(recorded=18)], "not_verified"),
]
baseline = actual = 0
for name,op,opened,cutoff,rows,expected in fixtures:
    c = dict(scope=scope,opened=opened,cutoff=cutoff,covered=True,events=events)
    raw = evaluate_for_opportunity(c,op,rows)["state"]
    result = evaluate_associations(c,op,rows)
    assert result["state"] == expected, name
    baseline += raw == expected
    actual += result["state"] == expected
    print(json.dumps(dict(case=name,cutoff=cutoff,opportunity=op,all_links_as_bindings=raw,
                          typed=result["state"],reason=result["routing_reason"],
                          evidence_ready_at=result["evidence_ready_at"])))
assert (baseline,actual)==(5,8)
print(json.dumps(dict(controls=len(fixtures),baseline_correct=baseline,typed_correct=actual)))
