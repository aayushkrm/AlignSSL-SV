"""Synthetic-only tests for conservative CMRG deletion matching bounds."""

import unittest

from analysis.cmrg_matching_primitives import (
    DeletionCall,
    EvaluationGates,
    MatchEdge,
    TruthAllele,
    evaluate_deletion_group_bounds,
    maximum_cardinality_matching,
    one_to_one_matching,
)


def passing_gates(**overrides):
    values = dict(
        input_identity_pinned=True,
        truth_states_reconciled=True,
        caller_execution_complete=True,
        output_stages_reconciled=True,
        grouping_and_matcher_frozen=True,
        boundary_censoring_resolved=True,
        junction_positive_controls_passed=10,
        repeat_matched_reference_controls_passed=10,
    )
    values.update(overrides)
    return EvaluationGates(**values)


def call(call_id, *, candidate=True, scored=True, pass_nonref=True):
    return DeletionCall(call_id, candidate, scored, pass_nonref)


class OneToOneMatchingTests(unittest.TestCase):
    def test_one_call_cannot_cover_two_truth_alleles(self):
        edges = (
            MatchEdge("truth-a", "call-1", "exact"),
            MatchEdge("truth-b", "call-1", "possible"),
        )

        matching = one_to_one_matching(("truth-a", "truth-b"), ("call-1",), edges)

        self.assertEqual(len(matching), 1)
        self.assertEqual(len({edge.call_id for edge in matching}), len(matching))
        self.assertEqual(len({edge.truth_allele_id for edge in matching}), len(matching))

    def test_maximum_matching_can_reroute_to_cover_more_truth_alleles(self):
        edges = (
            MatchEdge("truth-a", "call-1", "exact"),
            MatchEdge("truth-a", "call-2", "possible"),
            MatchEdge("truth-b", "call-1", "exact"),
        )

        matching = one_to_one_matching(("truth-a", "truth-b"), ("call-1", "call-2"), edges)

        self.assertEqual(len(matching), 2)
        self.assertEqual({edge.call_id for edge in matching}, {"call-1", "call-2"})
        self.assertEqual({edge.truth_allele_id for edge in matching}, {"truth-a", "truth-b"})
        self.assertEqual(sum(edge.certainty == "exact" for edge in matching), 1)
        exact_assignment = next(edge for edge in matching if edge.certainty == "exact")
        self.assertEqual(exact_assignment.truth_allele_id, "truth-b")

    def test_exact_edge_beats_conflicting_possible_edge_even_with_later_id(self):
        matching = one_to_one_matching(
            ("a-possible", "z-exact"),
            ("call-1",),
            (
                MatchEdge("a-possible", "call-1", "possible"),
                MatchEdge("z-exact", "call-1", "exact"),
            ),
        )

        self.assertEqual(len(matching), 1)
        self.assertEqual(matching[0].truth_allele_id, "z-exact")
        self.assertEqual(matching[0].certainty, "exact")

    def test_one_call_with_multiple_exact_edges_is_still_one_to_one(self):
        matching = one_to_one_matching(
            ("truth-a", "truth-b"),
            ("call-1",),
            (
                MatchEdge("truth-a", "call-1", "exact"),
                MatchEdge("truth-b", "call-1", "exact"),
            ),
        )

        self.assertEqual(len(matching), 1)
        self.assertEqual(len({edge.call_id for edge in matching}), 1)

    def test_maximum_cardinality_can_use_possible_edge_over_exact_priority(self):
        truths = ("truth-a", "truth-b")
        calls = ("call-1", "call-2")
        edges = (
            MatchEdge("truth-a", "call-1", "exact"),
            MatchEdge("truth-a", "call-2", "possible"),
            MatchEdge("truth-b", "call-1", "possible"),
        )

        exact_first = one_to_one_matching(truths, calls, edges)
        maximum_cardinality = maximum_cardinality_matching(truths, calls, edges)

        self.assertEqual(len(exact_first), 1)
        self.assertEqual(len(maximum_cardinality), 2)

    def test_rejects_duplicate_or_unknown_edges(self):
        with self.assertRaisesRegex(ValueError, "duplicate edge"):
            one_to_one_matching(
                ("truth-a",),
                ("call-1",),
                (
                    MatchEdge("truth-a", "call-1", "exact"),
                    MatchEdge("truth-a", "call-1", "possible"),
                ),
            )
        with self.assertRaisesRegex(ValueError, "unknown call"):
            one_to_one_matching(
                ("truth-a",), ("call-1",), (MatchEdge("truth-a", "other", "exact"),)
            )


class GroupBoundsTests(unittest.TestCase):
    def test_exact_edges_reduce_both_bounds_and_cover_truths_one_to_one(self):
        truths = (TruthAllele("truth-a", "group-1"), TruthAllele("truth-b", "group-1"))
        calls = (call("call-a"), call("call-b"))
        edges = (
            MatchEdge("truth-a", "call-a", "exact"),
            MatchEdge("truth-b", "call-b", "exact"),
        )

        result = evaluate_deletion_group_bounds(
            truths, calls, edges, stage="candidate", gates=passing_gates()
        )

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (0, 0))
        self.assertEqual(result.decision, "stop_opportunity")

    def test_possible_edge_keeps_a_plausible_miss_in_upper_bound(self):
        truths = tuple(
            TruthAllele(f"truth-{index}", f"group-{index}") for index in range(3)
        )
        calls = tuple(call(f"call-{index}") for index in range(3))
        edges = tuple(
            MatchEdge(f"truth-{index}", f"call-{index}", "possible")
            for index in range(3)
        )
        result = evaluate_deletion_group_bounds(
            truths,
            calls,
            edges,
            stage="candidate",
            gates=passing_gates(),
        )

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (0, 3))
        self.assertTrue(all(group.upper_missed for group in result.groups))
        self.assertEqual(result.decision, "inconclusive")

    def test_one_call_to_two_truth_alleles_leaves_a_group_miss(self):
        truths = (TruthAllele("truth-a", "group-1"), TruthAllele("truth-b", "group-1"))
        result = evaluate_deletion_group_bounds(
            truths,
            (call("call-a"),),
            (
                MatchEdge("truth-a", "call-a", "exact"),
                MatchEdge("truth-b", "call-a", "possible"),
            ),
            stage="candidate",
            gates=passing_gates(),
        )

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (1, 1))
        self.assertTrue(result.groups[0].lower_missed)
        self.assertTrue(result.groups[0].upper_missed)

    def test_cross_group_possible_edge_keeps_lower_bound_conservative(self):
        truths = (TruthAllele("truth-a", "group-a"), TruthAllele("truth-b", "group-b"))
        calls = (call("call-1"),)
        edges = (
            MatchEdge("truth-a", "call-1", "exact"),
            MatchEdge("truth-b", "call-1", "possible"),
        )

        result = evaluate_deletion_group_bounds(
            truths, calls, edges, stage="candidate", gates=passing_gates()
        )

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (0, 1))
        self.assertFalse(result.groups[1].lower_missed)
        self.assertTrue(result.groups[1].upper_missed)

    def test_three_group_possible_matching_keeps_lower_at_zero(self):
        truths = []
        calls = []
        edges = []
        for index in range(3):
            truth_a = f"a-{index}"
            truth_b = f"b-{index}"
            call_1 = f"c1-{index}"
            call_2 = f"c2-{index}"
            truths.extend(
                (TruthAllele(truth_a, f"group-{index}"),
                 TruthAllele(truth_b, f"group-{index}"))
            )
            calls.extend((call(call_1), call(call_2)))
            edges.extend(
                (
                    MatchEdge(truth_a, call_1, "exact"),
                    MatchEdge(truth_a, call_2, "possible"),
                    MatchEdge(truth_b, call_1, "possible"),
                )
            )

        result = evaluate_deletion_group_bounds(
            tuple(truths), tuple(calls), tuple(edges),
            stage="candidate", gates=passing_gates(),
        )
        exact_first = one_to_one_matching(
            (truth.allele_id for truth in truths),
            (item.call_id for item in calls),
            tuple(edges),
        )
        matching = maximum_cardinality_matching(
            (truth.allele_id for truth in truths),
            (item.call_id for item in calls),
            tuple(edges),
        )

        self.assertEqual(len(exact_first), 3)
        self.assertEqual(len(matching), 6)
        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (0, 3))
        self.assertEqual(result.decision, "inconclusive")

    def test_unresolved_eligibility_enters_only_the_upper_bound(self):
        result = evaluate_deletion_group_bounds(
            (TruthAllele("truth-a", "group-1", eligible=None),),
            (),
            (),
            stage="candidate",
            gates=passing_gates(),
        )

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (0, 1))
        self.assertEqual(result.groups[0].definitely_eligible_truth_ids, ())
        self.assertEqual(result.groups[0].possibly_eligible_truth_ids, ("truth-a",))

    def test_definitely_ineligible_truth_is_not_counted(self):
        result = evaluate_deletion_group_bounds(
            (TruthAllele("truth-a", "group-1", eligible=False),),
            (),
            (),
            stage="candidate",
            gates=passing_gates(),
        )

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (0, 0))

    def test_candidate_scored_and_pass_nonref_stages_are_separate(self):
        truth = (TruthAllele("truth-a", "group-1"),)
        calls = (call("candidate-only", candidate=True, scored=False, pass_nonref=False),)
        edges = (MatchEdge("truth-a", "candidate-only", "exact"),)

        candidate = evaluate_deletion_group_bounds(
            truth, calls, edges, stage="candidate", gates=passing_gates()
        )
        scored = evaluate_deletion_group_bounds(
            truth, calls, edges, stage="scored", gates=passing_gates()
        )
        pass_nonref = evaluate_deletion_group_bounds(
            truth, calls, edges, stage="pass_nonref", gates=passing_gates()
        )

        self.assertEqual(candidate.upper_missed_groups, 0)
        self.assertEqual(scored.lower_missed_groups, 1)
        self.assertEqual(scored.upper_missed_groups, 1)
        self.assertEqual(pass_nonref.lower_missed_groups, 1)


class GateAndDecisionTests(unittest.TestCase):
    def _no_match_result(self, group_count, gates):
        truths = tuple(
            TruthAllele(f"truth-{index}", f"group-{index}")
            for index in range(group_count)
        )
        return evaluate_deletion_group_bounds(
            truths, (), (), stage="candidate", gates=gates
        )

    def test_three_definite_missed_groups_allow_comparator_only_after_gates(self):
        result = self._no_match_result(3, passing_gates())

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (3, 3))
        self.assertEqual(result.decision, "advance_to_comparator")

    def test_upper_bound_below_three_allows_stop_after_gates(self):
        result = self._no_match_result(2, passing_gates())

        self.assertEqual(result.upper_missed_groups, 2)
        self.assertEqual(result.decision, "stop_opportunity")

    def test_two_possible_groups_below_threshold_allow_stop(self):
        truths = (TruthAllele("truth-a", "group-a"), TruthAllele("truth-b", "group-b"))
        calls = (call("call-a"), call("call-b"))
        edges = (
            MatchEdge("truth-a", "call-a", "possible"),
            MatchEdge("truth-b", "call-b", "possible"),
        )

        result = evaluate_deletion_group_bounds(
            truths, calls, edges, stage="candidate", gates=passing_gates()
        )

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (0, 2))
        self.assertEqual(result.decision, "stop_opportunity")

    def test_failed_control_or_integration_gate_forces_inconclusive(self):
        result = self._no_match_result(
            2,
            passing_gates(
                boundary_censoring_resolved=False,
                output_stages_reconciled=False,
                junction_positive_controls_passed=9,
                repeat_matched_reference_controls_passed=9,
            ),
        )

        self.assertEqual(result.upper_missed_groups, 2)
        self.assertFalse(result.gates_passed)
        self.assertIn("boundary_censoring_resolved", result.gate_failures)
        self.assertIn("output_stages_reconciled", result.gate_failures)
        self.assertIn("junction_positive_controls_passed<10", result.gate_failures)
        self.assertIn("repeat_matched_reference_controls_passed<10", result.gate_failures)
        self.assertEqual(result.decision, "inconclusive")

    def test_scored_only_call_needs_stage_reconciliation(self):
        result = evaluate_deletion_group_bounds(
            (TruthAllele("truth-a", "group-a"),),
            (call("scored-only", candidate=False, scored=True, pass_nonref=True),),
            (MatchEdge("truth-a", "scored-only", "exact"),),
            stage="scored",
            gates=passing_gates(output_stages_reconciled=False),
        )

        self.assertEqual((result.lower_missed_groups, result.upper_missed_groups), (0, 0))
        self.assertIn("output_stages_reconciled", result.gate_failures)
        self.assertEqual(result.decision, "inconclusive")

    def test_bounds_straddling_three_are_inconclusive(self):
        truths = tuple(
            TruthAllele(f"truth-{index}", f"group-{index}") for index in range(4)
        )
        calls = (call("call-0"), call("call-1"))
        edges = (
            MatchEdge("truth-0", "call-0", "exact"),
            MatchEdge("truth-1", "call-1", "possible"),
        )

        result = evaluate_deletion_group_bounds(
            truths, calls, edges, stage="candidate", gates=passing_gates()
        )

        self.assertLess(result.lower_missed_groups, 3)
        self.assertGreaterEqual(result.upper_missed_groups, 3)
        self.assertEqual(result.decision, "inconclusive")


if __name__ == "__main__":
    unittest.main()
