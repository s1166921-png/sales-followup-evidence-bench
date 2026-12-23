"""Fictional integration replay: transport errors are not delivery receipts.
Run from the repo root: python examples/transport-timeout/replay.py
No network, CRM writes, provider SDK, or real user data.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evidence import evaluate

scope = ["demo-source", "demo-account", "demo-inbox", "demo-thread", "demo-recipient"]
def ev(i, kind, value, at, recorded=None, message="demo-message"):
    return dict(event_id=i, scope=scope, message=message, kind=kind,
                value=value, at=at, recorded=at if recorded is None else recorded)
base = [ev("msg","message","human_outbound",10), ev("review","review","substantive",11)]
delivered = ev("delivered","receipt","delivered",12)
transport_mislabeled = ev("timeout","receipt","failed",15)
failed = ev("provider-failed","receipt","failed",15)
late_delivery = ev("delivered","receipt","delivered",12,21)
late_timeout = ev("timeout","receipt","failed",15,21)
other_timeout = ev("timeout","receipt","failed",15,message="another-message")

# The second view is hand-authored from the same fictional, known signal origins.
# It keeps a proven transport-only timeout outside message-delivery evidence;
# genuine or unresolved receipt contradictions remain in evidence for review.
# No actual provider payload parser or automatic retry decision is implemented.
# Each row: ID, naive events, properly scoped delivery evidence, expected state.
cases = [
    ("delivery-before-transport-timeout", base+[delivered,transport_mislabeled],base+[delivered],"verified"),
    ("timeout-before-delivery", base+[ev("timeout","receipt","failed",11),delivered],base+[delivered],"verified"),
    ("timeout-only",base+[transport_mislabeled],base,"not_verified"),
    ("independent-provider-failure",base+[failed],base+[failed],"not_verified"),
    ("conflicting-provider-receipts",base+[delivered,failed],base+[delivered,failed],"needs_review"),
    ("timeout-after-cutoff",base+[delivered,late_timeout],base+[delivered],"verified"),
    ("delivery-visible-after-cutoff",base+[late_delivery,transport_mislabeled],base+[late_delivery],"not_verified"),
    ("timeout-other-message",base+[delivered,other_timeout],base+[delivered],"verified"),
    ("unresolved-failure-provenance",base+[delivered,failed],base+[delivered,failed],"needs_review"),
    ("no-substantive-review",base[:1]+[delivered,transport_mislabeled],base[:1]+[delivered],"not_verified"),
]
def replay(events):
    return evaluate(dict(scope=scope,opened=0,cutoff=20,covered=True,events=events))["state"]

matches = [0,0]
for name, naive, typed, expected in cases:
    n, t = replay(naive), replay(typed)
    assert replay(list(reversed(naive))) == n
    assert replay(list(reversed(typed))) == t
    print(f"{name:34s} {n:16s} {t:16s} expected={expected}")
    matches[0] += n == expected
    matches[1] += t == expected
    assert t == expected, name
print(f"Correct: naive {matches[0]}/{len(cases)}, typed {matches[1]}/{len(cases)}")
