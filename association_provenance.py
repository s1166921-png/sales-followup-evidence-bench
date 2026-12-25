"""Read-only gate for caller-classified CRM association evidence.

Source classification is a prerequisite, not a result of the gate.
Only an independently authorized, verified immutable message-to-single-deal
assertion may be labeled trusted_single; an arbitrary CRM link (including a
manual link) does not prove attribution. The gate never authenticates origins.
"""
from evidence import identifier, scope_tuple
from opportunity_binding import evaluate_for_opportunity


def evaluate_associations(case, opportunity, rows):
    """Filter typed association rows as of the same reporting cutoff.

    Each row carries scope, message, opportunity, recorded, origin. Unknown
    origins are non-evidence. A visible trusted_multi assertion suppresses
    single-deal bindings for that message: the downstream single-deal contract
    then requires review rather than choosing a deal. Keep original rows for
    audit; this function does not change records, delivery, or send anything.
    """
    if not isinstance(rows, list):
        raise ValueError("expected association rows")
    scope = scope_tuple(case["scope"])
    cutoff = case["cutoff"]
    claims, multi = [], set()
    for row in rows:
        if scope_tuple(row["scope"]) != scope:
            continue
        recorded = row["recorded"]
        if type(recorded) is not int:
            raise ValueError("association recorded must be an integer")
        if recorded > cutoff:
            continue
        origin = row.get("origin")
        if origin not in ("trusted_single", "trusted_multi"):
            continue
        mid, op = row["message"], row["opportunity"]
        if not identifier(mid) or not identifier(op):
            raise ValueError("invalid association message or opportunity ID")
        if origin == "trusted_multi":
            multi.add(mid)
        else:
            claims.append(dict(scope=row["scope"], message=mid,
                               opportunity=op, recorded=recorded))
    return evaluate_for_opportunity(
        case, opportunity, [row for row in claims if row["message"] not in multi])
