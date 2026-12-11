"""Compare the declared sales benchmark policies on the frozen fictional cases."""
import json
from pathlib import Path
from evidence import evaluate

def sent_only(case):
    return any(e["scope"] == case["scope"] and e["kind"] == "message"
               and e["value"] == "human_outbound" and case["opened"] <= e["at"]
               and e["at"] <= e["recorded"] <= case["cutoff"] for e in case["events"])

def run(cases):
    false_confirmed = []
    missed = []
    incorrect = []
    for c in cases:
        wanted = c["expected"]["state"] == "verified"
        baseline = sent_only(c["input"])
        if baseline and not wanted:
            false_confirmed.append(c["id"])
        if wanted and not baseline:
            missed.append(c["id"])
        if evaluate(c["input"]) != c["expected"]:
            incorrect.append(c["id"])
    return dict(cases=len(cases), sent_only_false_confirmations=false_confirmed,
                sent_only_missed_confirmations=missed, reference_mismatches=incorrect)

if __name__ == "__main__":
    print(json.dumps(run(json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))), indent=2))
