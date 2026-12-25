"""Regression controls for independently classified association sources."""
import copy
import unittest

from association_provenance import evaluate_associations
from test_opportunity_binding import case, binding, message, SCOPE, OTHER


def relation(op="A", kind="visibility", recorded=15, scope=SCOPE, mid="m1"):
    return {**binding(mid, op, recorded, scope), "origin": kind}


class AssociationProvenanceTests(unittest.TestCase):
    def check(self, rows, state, op="A", c=None, reason=None):
        c = case() if c is None else c
        before = copy.deepcopy((c, rows))
        actual = evaluate_associations(c, op, rows)
        self.assertEqual(actual["state"], state)
        if reason is not None:
            self.assertEqual(actual["routing_reason"], reason)
        self.assertEqual(evaluate_associations(c, op, list(reversed(rows))), actual)
        self.assertEqual((c, rows), before)
        return actual

    def test_single_automatic_link_is_not_binding(self):
        self.check([relation()], "needs_review", reason="missing_binding")

    def test_multiple_automatic_links_are_not_bindings(self):
        for op in ["A","B"]:
            self.check([relation(), relation("B")], "needs_review", op,
                       reason="missing_binding")

    def test_unclassified_or_unknown_origin_is_not_binding(self):
        for kind in ["unclassified", "manual_link", None]:
            self.check([relation(kind=kind)], "needs_review", reason="missing_binding")
        row = relation()
        del row["origin"]
        self.check([row], "needs_review", reason="missing_binding")

    def test_explicit_single_overrides_visibility_not_business_conflict(self):
        rows = [relation(), relation("B"), relation(kind="trusted_single", recorded=27)]
        self.check(rows, "needs_review", c=case(cutoff=24))
        actual = self.check(rows, "verified", c=case(cutoff=29))
        self.assertEqual(actual["evidence_ready_at"], 27)
        self.check(rows, "not_verified", op="B", c=case(cutoff=29,opened=12))

    def test_no_links_does_not_mean_failed_delivery(self):
        self.check([], "needs_review", reason="missing_binding")

    def test_multimembership_cannot_be_promoted_by_single_assertion(self):
        rows = [relation(kind="trusted_single"), relation("B",kind="trusted_multi")]
        self.check(rows, "needs_review", reason="missing_binding")

    def test_multimembership_late_does_not_change_past_report(self):
        rows = [relation(kind="trusted_single"), relation("B",kind="trusted_multi",recorded=27)]
        self.check(rows, "verified", c=case(cutoff=24))
        self.check(rows, "needs_review", c=case(cutoff=29))

    def test_conflicting_trusted_single_stays_review(self):
        self.check([relation(kind="trusted_single"),relation("B",kind="trusted_single")],
                   "needs_review",reason="conflicting_binding")

    def test_preopen_copied_link_is_not_followup(self):
        self.check([relation(kind="visibility",recorded=18)],"not_verified",c=case(opened=17))

    def test_other_account_does_not_block_or_qualify(self):
        self.check([relation(kind="trusted_single",scope=OTHER)],"needs_review")
        self.check([relation(kind="trusted_single"),relation("B",kind="trusted_multi",scope=OTHER)],
                   "verified")

    def test_unavailable_coverage_is_not_promoted(self):
        self.check([relation(kind="trusted_single")],"coverage_unavailable",c=case(covered=False))

    def test_invalid_clock_in_own_scope_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_associations(case(),"A",[relation(kind="trusted_single",recorded=True)])

    def test_multimembership_for_non_candidate_does_not_block(self):
        self.check([relation(kind="trusted_single"),relation("B",kind="trusted_multi",mid="other")],
                   "verified")


if __name__=="__main__":
    unittest.main()
