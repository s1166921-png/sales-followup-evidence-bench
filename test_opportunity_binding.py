import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from evidence import evaluate
from opportunity_binding import evaluate_for_opportunity

SCOPE = ["crm", "account", "inbox", "customer-1", "recipient-1"]
OTHER = ["crm", "other-account", "inbox", "customer-1", "recipient-1"]


def message(mid, sent, scope=SCOPE):
    return [
        dict(scope=scope, event_id=mid+"-sent", message=mid, kind="message",
             value="human_outbound", at=sent, recorded=sent),
        dict(scope=scope, event_id=mid+"-delivery", message=mid, kind="receipt",
             value="delivered", at=sent+1, recorded=sent+1),
        dict(scope=scope, event_id=mid+"-review", message=mid, kind="review",
             value="substantive", at=sent+2, recorded=sent+2),
    ]


def case(events=None, cutoff=24, opened=8, covered=True):
    return dict(scope=SCOPE, opened=opened, cutoff=cutoff, covered=covered,
                events=message("m1", 13) if events is None else events)


def binding(mid, opportunity, recorded=15, scope=SCOPE):
    return dict(scope=scope, message=mid, opportunity=opportunity, recorded=recorded)


class OpportunityBindingTests(unittest.TestCase):
    def check(self, c, op, bindings, state, msg=None, reason="explicit_scope"):
        actual = evaluate_for_opportunity(c, op, bindings)
        self.assertEqual((actual["state"], actual["message"], actual["routing_reason"]),
                         (state, msg, reason))
        self.assertEqual(evaluate_for_opportunity(
            {**c, "events": list(reversed(c["events"]))}, op,
            list(reversed(bindings))), actual)

    def test_overlap_does_not_confirm_both(self):
        a, b = case(opened=8), case(opened=12)
        self.assertEqual((evaluate(a)["state"], evaluate(b)["state"]), ("verified", "verified"))
        claims = [binding("m1", "A")]
        self.check(a, "A", claims, "verified", "m1")
        self.check(b, "B", claims, "not_verified")

    def test_two_messages_go_to_distinct_opportunities(self):
        c = case(message("m1", 13) + message("m2", 16))
        claims = [binding("m1", "A"), binding("m2", "B", 18)]
        self.check(c, "A", claims, "verified", "m1")
        self.check(c, "B", claims, "verified", "m2")

    def test_unbound_cannot_be_guessed_even_with_delivery(self):
        self.check(case(), "A", [], "needs_review", reason="missing_binding")

    def test_late_binding_does_not_rewrite_earlier_cutoff(self):
        claims = [binding("m1", "A", 27)]
        self.check(case(cutoff=24), "A", claims, "needs_review", reason="missing_binding")
        self.check(case(cutoff=29), "A", claims, "verified", "m1")
        actual = evaluate_for_opportunity(case(cutoff=29), "A", claims)
        self.assertEqual(actual["evidence_ready_at"], 27)

    def test_late_other_candidate_binding_is_needed_for_current_report(self):
        events = message("m1",13) + message("m2",16)
        claims = [binding("m1","A"), binding("m2","B",28)]
        self.check(case(events, cutoff=24), "A", claims,
                   "needs_review", reason="missing_binding")
        actual = evaluate_for_opportunity(case(events, cutoff=29), "A", claims)
        self.assertEqual((actual["state"], actual["message"], actual["evidence_ready_at"]),
                         ("verified", "m1", 28))

    def test_future_conflicting_binding_does_not_change_earlier_output(self):
        claims = [binding("m1","A"), binding("m1","B",28)]
        self.check(case(cutoff=24), "A", claims, "verified", "m1")
        self.check(case(cutoff=29), "A", claims, "needs_review", reason="conflicting_binding")

    def test_conflicting_bindings_require_review(self):
        claims = [binding("m1", "A"), binding("m1", "B", 16)]
        self.check(case(), "A", claims, "needs_review", reason="conflicting_binding")

    def test_other_account_binding_does_not_qualify(self):
        self.check(case(), "A", [binding("m1", "A", scope=OTHER)],
                   "needs_review", reason="missing_binding")

    def test_identical_bindings_do_not_conflict(self):
        claims = [binding("m1", "A", 17), binding("m1", "A", 15)]
        self.check(case(), "A", claims, "verified", "m1")
        self.assertEqual(evaluate_for_opportunity(case(), "A", claims)["evidence_ready_at"], 15)

    def test_preopen_message_is_not_an_eligible_candidate(self):
        self.check(case(opened=17), "A", [], "not_verified")

    def test_unavailable_source_remains_unavailable(self):
        self.check(case(covered=False), "A", [binding("m1","A")],
                   "coverage_unavailable", reason="source_coverage_unavailable")

    def test_contradictory_delivery_stays_review(self):
        events = message("m1", 13) + [dict(scope=SCOPE, event_id="fail", message="m1",
                    kind="receipt", value="failed", at=14, recorded=15)]
        self.check(case(events), "A", [binding("m1","A")],
                   "needs_review", reason="source_needs_review")

    def test_unbound_later_candidate_blocks_confirmation_conservatively(self):
        c = case(message("m1",13)+message("m2",16))
        self.check(c, "A", [binding("m1","A")], "needs_review", reason="missing_binding")

    def test_invalid_binding_clock_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_for_opportunity(case(), "A", [binding("m1", "A", True)])

    def test_demo_cli(self):
        root = Path(__file__).resolve().parent
        run = subprocess.check_output(
            [sys.executable, "examples/opportunity-binding/replay.py"],
            cwd=root, text=True)
        rows = [json.loads(line) for line in run.splitlines()]
        self.assertEqual([(r["cutoff"],r["opportunity"],r["unscoped"],r["scoped"],r["evidence_ready_at"])
                          for r in rows], [
            (24,"A","verified","needs_review",None),
            (24,"B","verified","needs_review",None),
            (29,"A","verified","verified",27),
            (29,"B","verified","not_verified",None),
        ])

    def test_no_mutation(self):
        c = case()
        claims = [binding("m1", "A")]
        before = copy.deepcopy((c,claims))
        evaluate_for_opportunity(c,"A",claims)
        self.assertEqual((c,claims),before)


if __name__ == "__main__":
    unittest.main()
