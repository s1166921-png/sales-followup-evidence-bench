"""Read-only, explicit opportunity binding before follow-up evidence replay.

Bindings are trusted assertions of immutable *message* membership in one
opportunity. The caller supplies the correct opportunity opening and complete
authorized conversation evidence. This helper cannot establish either.
"""
from collections import defaultdict

from evidence import evaluate, identifier, output, scope_tuple


def evaluate_for_opportunity(case, opportunity, bindings):
    """Return the usual evidence result plus a machine-readable routing reason.

    Scope and recorded cutoff apply to both event and binding streams.
    Missing or conflicting associations do not allow automatic attribution.
    Corrections, multi-opportunity messages and association authentication
    require a separate source contract; do not infer any of them here.
    """
    if not identifier(opportunity) or not isinstance(bindings, list):
        raise ValueError("expected opportunity ID and list of bindings")
    scope = scope_tuple(case["scope"])
    # Validate the original evidence and preserve conservative source decisions.
    source = evaluate(case)
    if source["state"] in {"coverage_unavailable", "needs_review"}:
        return {**source, "routing_reason": "source_" + source["state"]}
    cutoff, opened = case["cutoff"], case["opened"]
    visible = [e for e in case["events"]
               if scope_tuple(e["scope"]) == scope and e["recorded"] <= cutoff]
    candidates = {e["message"] for e in visible if e["kind"] == "message"
                  and e["value"] == "human_outbound" and e["at"] >= opened}

    # Each message maps to one or more asserted opportunity IDs. Duplicate
    # identical associations preserve earliest availability.
    by_message = defaultdict(dict)
    for row in bindings:
        if scope_tuple(row["scope"]) != scope:
            continue
        recorded = row["recorded"]
        if type(recorded) is not int:
            raise ValueError("binding recorded must be an integer")
        if recorded > cutoff:
            continue
        mid, op = row["message"], row["opportunity"]
        if not identifier(mid) or not identifier(op):
            raise ValueError("invalid binding message or opportunity ID")
        if mid not in candidates:
            continue
        claims = by_message[mid]
        claims[op] = min(recorded, claims.get(op, recorded))

    def review(reason):
        return {**output("needs_review"), "routing_reason": reason}

    if any(len(by_message[mid]) > 1 for mid in candidates):
        return review("conflicting_binding")
    if any(not by_message[mid] for mid in candidates):
        return review("missing_binding")

    selected = {mid for mid in candidates if opportunity in by_message[mid]}
    scoped = {**case, "events": [e for e in visible if e["message"] in selected]}
    result = evaluate(scoped)
    if result["state"] == "verified":
        # Every current candidate's association is required by this policy.
        # Report readiness for this view, not a historical first-verification
        # instant: later candidates can increase the recorded evidence time.
        binding_ready = max(next(iter(by_message[mid].values())) for mid in candidates)
        result["evidence_ready_at"] = max(result["evidence_ready_at"], binding_ready)
    return {**result, "routing_reason": "explicit_scope"}
