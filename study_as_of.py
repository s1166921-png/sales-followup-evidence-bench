"""Controlled as-of and episode-boundary probes; no customer data or external calls."""
from collections import Counter
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path

from evidence import evaluate
from compare import sent_only

ROOT = Path(__file__).resolve().parent

def test_cutoffs(catalog):
    # Compare the original implementation on the full stored stream against a
    # separately pre-truncated stream. An old report must not see a future event.
    checked = 0
    for row in catalog:
        for cutoff in range(36):
            original = deepcopy(row["input"])
            original["cutoff"] = cutoff
            prefix = deepcopy(original)
            prefix["events"] = [e for e in original["events"] if e["recorded"] <= cutoff]
            assert evaluate(original) == evaluate(prefix), (row["id"], cutoff)
            checked += 1
    return checked

def exhaust_orders(catalog):
    checked = 0
    for row in catalog:
        data = row["input"]
        for order in permutations(data["events"]):
            assert evaluate({**data, "events": list(order)}) == row["expected"], row["id"]
            checked += 1
    return checked

def followup_episodes(first):
    # Same customer and conversation can be used in both opportunities.
    # The boundary prevents older sends from automatically completing a new one.
    first_episode = {**first, "opened": 0}
    disjoint_reopen = {**first, "opened": 24}
    overlapping_unlinked = {**first, "opened": 5}
    observed = [evaluate(k)["state"] for k in
                [first_episode, disjoint_reopen, overlapping_unlinked]]
    assert observed == ["verified", "not_verified", "verified"]
    return dict(first=observed[0], disjoint_reopen=observed[1],
                overlapping_unlinked=observed[2],
                production_boundary="Overlapping opportunities require explicit episode linkage; time and conversation are not enough.")

def late_receipt_grid(first):
    # Each combination is deliberately assigned equal weight; this is not a
    # distribution of production behavior. Treat hour 24 as an illustrative budget.
    counts = Counter()
    for sent in (4, 12, 23):
        for transit in (1, 4, 18):
            delivered = sent + transit
            for delay in (0, 2, 8, 24):
                receipt_ingest = delivered + delay
                for review_delay in (0, 2, 8):
                    review = sent + review_delay
                    inputs = {**first, "events": [
                        {**first["events"][0], "at": sent, "recorded": sent},
                        {**first["events"][1], "at": delivered, "recorded": receipt_ingest},
                        {**first["events"][2], "at": review, "recorded": review},
                    ]}
                    at_cutoff = {**inputs, "cutoff": 24}
                    at_retro = {**inputs, "cutoff": 100}
                    immediate, retrospective = evaluate(at_cutoff), evaluate(at_retro)
                    counts["cells"] += 1
                    if delivered <= 24:
                        counts["delivered_by_24"] += 1
                    if immediate["state"] == "verified":
                        counts["verified_as_of_24"] += 1
                        assert delivered <= 24 and immediate["evidence_ready_at"] <= 24
                    if retrospective["state"] == "verified" and retrospective["delivered_at"] <= 24:
                        counts["verified_retro_delivered_by_24"] += 1
                    if sent_only(at_cutoff) and delivered > 24:
                        counts["sent_only_calls_late_delivery_timely"] += 1
    assert counts["delivered_by_24"] == counts["verified_retro_delivered_by_24"]
    assert counts["verified_as_of_24"] < counts["delivered_by_24"]
    return dict(counts)

def run():
    catalog = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
    first = catalog[0]["input"]
    return dict(cutoff_prefix_checks=test_cutoffs(catalog),
                exhaustive_fixture_permutations=exhaust_orders(catalog),
                episode_boundary=followup_episodes(first),
                late_receipt_grid=late_receipt_grid(first))

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
