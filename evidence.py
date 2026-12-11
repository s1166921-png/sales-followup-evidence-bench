"""Replay fictional sales follow-up evidence, without outbound actions or network access."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

TYPES = {
    "message": {"human_outbound", "inbound", "private_note", "bot_outbound"},
    "receipt": {"sent", "server_accepted", "delivered", "read", "failed"},
    "review": {"substantive", "not_substantive"},
}

def identifier(v):
    return isinstance(v, str) and bool(v.strip())

def scope_tuple(v):
    if not isinstance(v, list) or len(v) != 5 or not all(map(identifier, v)):
        raise ValueError("scope requires source, account, inbox, conversation and recipient")
    return tuple(v)

def output(state, message=None, sent_at=None, delivered_at=None, evidence_ready_at=None):
    return dict(state=state, message=message, sent_at=sent_at, delivered_at=delivered_at,
                evidence_ready_at=evidence_ready_at)

def evaluate(case):
    scope = scope_tuple(case["scope"])
    opened, cutoff, covered = (case[k] for k in ("opened", "cutoff", "covered"))
    if type(opened) is not int or type(cutoff) is not int or opened > cutoff or type(covered) is not bool:
        raise ValueError("invalid case clocks or coverage")
    if not isinstance(case["events"], list):
        raise ValueError("events must be a list")
    event_ids = {}
    conflicting_ids = set()
    for e in case["events"]:
        if scope_tuple(e["scope"]) != scope:
            continue
        recorded = e["recorded"]
        if type(recorded) is not int:
            raise ValueError("recorded must be an integer")
        if recorded > cutoff:
            continue
        key, message, kind, value, at = (e[k] for k in ("event_id", "message", "kind", "value", "at"))
        if not identifier(key) or not identifier(message) or type(at) is not int or value not in TYPES.get(kind, ()):
            raise ValueError("invalid event ID, kind, value or clock")
        payload = (message, kind, value, at)
        old = event_ids.get(key)
        if old and old[0] != payload:
            conflicting_ids.add(key)
        elif old is None or old[1] > recorded:
            event_ids[key] = (payload, recorded)
    if not covered:
        return output("coverage_unavailable")
    if conflicting_ids:
        return output("needs_review")
    by_message = defaultdict(dict)
    for (message, kind, value, at), recorded in event_ids.values():
        items = by_message[message]
        key = (kind, value, at)
        items[key] = min(items.get(key, recorded), recorded)

    candidates = []
    conflict = False
    for message, evidence in by_message.items():
        headers = [(v, at, logged) for (kind, v, at), logged in evidence.items() if kind == "message"]
        if not headers:
            continue
        if len(headers) != 1:
            conflict = True
            continue
        kind, sent, registered = headers[0]
        if kind != "human_outbound" or sent < opened:
            continue
        relevant = {(k, v, at): logged for (k, v, at), logged in evidence.items()
                    if k == "review" or (k == "receipt" and v in {"delivered", "failed"})}
        if sent > registered or any(not sent <= at <= logged for (_, _, at), logged in relevant.items()):
            conflict = True
            continue
        delivery = [(at, logged) for (k, v, at), logged in relevant.items() if k == "receipt" and v == "delivered"]
        failed = any(k == "receipt" and v == "failed" for (k, v, _) in relevant)
        if delivery and failed:
            conflict = True
            continue
        reviews = [(at, v, logged) for (k, v, at), logged in relevant.items() if k == "review"]
        if not delivery or not reviews:
            continue
        last_review = max(at for at, _, _ in reviews)
        final = [(v, logged) for at, v, logged in reviews if at == last_review]
        if len(final) != 1:
            conflict = True
            continue
        if final[0][0] != "substantive":
            continue
        delivered, received = min(delivery)
        candidates.append((delivered, sent, message, max(registered, received, final[0][1])))
    # A conflicting candidate can be the true first touch; fail closed at episode level.
    if conflict:
        return output("needs_review")
    if not candidates:
        return output("not_verified")
    delivered, sent, message, known = min(candidates)
    return output("verified", message, sent, delivered, known)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cases", type=Path)
    args = ap.parse_args()
    try:
        cases = json.loads(args.cases.read_text(encoding="utf-8"))
        if not isinstance(cases, list) or not cases:
            raise ValueError("expected a nonempty array of cases")
        rows = []
        seen = set()
        for case in cases:
            cid = case["id"]
            if not identifier(cid) or cid in seen:
                raise ValueError("missing or duplicate case ID")
            seen.add(cid)
            rows.append({"id": cid, **evaluate(case["input"])})
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"input error: {e}", file=sys.stderr)
        return 2
    print(json.dumps(rows, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
