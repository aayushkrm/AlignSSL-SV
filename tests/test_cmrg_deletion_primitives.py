"""Synthetic tests for the standalone CMRG deletion primitives."""

import unittest

from analysis.cmrg_deletion_primitives import (
    both_masks_contain_full_flanks,
    enumerate_sequence_equivalent_deletions,
    evaluate_deletion_eligibility,
    gene_anchors_in_union,
    interval_is_covered,
    repeat_or_segdup_cut_in_track,
    validate_simple_deletion,
)


class SimpleDeletionValidationTests(unittest.TestCase):
    def test_inclusive_size_bounds_and_zero_insertion(self):
        at_minimum = validate_simple_deletion("A" * 50, 0, 50)
        at_maximum = validate_simple_deletion("A" * 2000, 0, 2000)

        self.assertTrue(at_minimum.valid)
        self.assertEqual(at_minimum.length, 50)
        self.assertTrue(at_maximum.valid)
        self.assertEqual(at_maximum.length, 2000)

    def test_rejects_sizes_outside_bounds_and_insertions(self):
        too_short = validate_simple_deletion("A" * 49, 0, 49)
        too_long = validate_simple_deletion("A" * 2001, 0, 2001)
        inserted = validate_simple_deletion("A" * 50, 0, 50, "C")

        self.assertFalse(too_short.valid)
        self.assertEqual(too_short.reason, "deletion_too_short")
        self.assertFalse(too_long.valid)
        self.assertEqual(too_long.reason, "deletion_too_long")
        self.assertFalse(inserted.valid)
        self.assertEqual(inserted.reason, "insertion_present")

    def test_preserves_unknown_insertion_status_and_rejects_bad_coordinates(self):
        unknown = validate_simple_deletion("A" * 50, 0, 50, None)
        invalid = validate_simple_deletion("A" * 50, 1, 51)

        self.assertIsNone(unknown.valid)
        self.assertEqual(unknown.reason, "inserted_sequence_unknown")
        self.assertFalse(invalid.valid)
        self.assertEqual(invalid.reason, "invalid_interval")


class RepeatShiftTests(unittest.TestCase):
    def test_enumerates_homopolymer_shifts(self):
        result = enumerate_sequence_equivalent_deletions(
            "A" * 60, 5, 55, left_complete=True, right_complete=True
        )

        self.assertTrue(result.complete)
        self.assertEqual(result.placements, tuple((start, start + 50) for start in range(11)))

    def test_enumerates_periodic_tandem_repeat_shifts(self):
        result = enumerate_sequence_equivalent_deletions(
            "AC" * 30, 4, 54, left_complete=True, right_complete=True
        )

        self.assertTrue(result.complete)
        self.assertEqual(result.placements, tuple((start, start + 50) for start in range(11)))

    def test_stops_at_nonmatching_base_and_marks_ambiguous_boundary_unknown(self):
        no_shift = enumerate_sequence_equivalent_deletions(
            "A" * 50 + "C", 0, 50, left_complete=True
        )
        uncertain = enumerate_sequence_equivalent_deletions("N" + "A" * 50 + "G", 1, 51)

        self.assertEqual(no_shift.placements, ((0, 50),))
        self.assertTrue(no_shift.complete)
        self.assertEqual(uncertain.placements, ((1, 51),))
        self.assertFalse(uncertain.complete)
        self.assertIn("ambiguous_left_shift_boundary", uncertain.uncertainty)

    def test_cropped_edges_and_explicit_contig_edges_are_distinct(self):
        cropped = enumerate_sequence_equivalent_deletions("A" * 60, 5, 55)
        left_edge = enumerate_sequence_equivalent_deletions(
            "A" * 60, 5, 55, left_complete=True
        )
        self.assertEqual(cropped.placements, left_edge.placements)
        self.assertEqual(
            cropped.uncertainty,
            ("cropped_left_reference_boundary", "cropped_right_reference_boundary"),
        )
        self.assertEqual(left_edge.uncertainty, ("cropped_right_reference_boundary",))

    def test_mismatch_inside_window_proves_shift_stopped(self):
        result = enumerate_sequence_equivalent_deletions("C" + "A" * 50 + "G", 1, 51)
        self.assertTrue(result.complete)
        self.assertEqual(result.placements, ((1, 51),))


class IntervalAndAnnotationTests(unittest.TestCase):
    def test_interval_coverage_uses_the_union_of_adjacent_intervals(self):
        self.assertTrue(interval_is_covered(0, 31, [(0, 10), (10, 20), (20, 31)]))
        self.assertFalse(interval_is_covered(0, 31, [(0, 10), (11, 31)]))
        self.assertIsNone(interval_is_covered(0, 31, None))

    def test_full_flanks_must_fit_both_masks(self):
        reference = "A" * 700
        split_mask = [(50, 250), (250, 500)]

        self.assertTrue(
            both_masks_contain_full_flanks(reference, 250, 300, split_mask, [(50, 500)])
        )
        self.assertFalse(
            both_masks_contain_full_flanks(reference, 250, 300, split_mask, [(50, 499)])
        )
        self.assertIsNone(
            both_masks_contain_full_flanks(reference, 250, 300, split_mask, None)
        )

    def test_gene_anchors_use_union_without_requiring_deleted_body(self):
        reference = "A" * 300
        genes = [(69, 80), (80, 100), (150, 181)]

        self.assertTrue(gene_anchors_in_union(reference, 100, 150, genes))
        self.assertFalse(
            gene_anchors_in_union(reference, 100, 150, [(69, 80), (81, 100), (150, 181)])
        )
        self.assertIsNone(gene_anchors_in_union(reference, 100, 150, None))

    def test_repeat_and_segdup_checks_apply_to_cut_boundaries(self):
        self.assertTrue(repeat_or_segdup_cut_in_track(10, 60, [(10, 11)], []))
        self.assertTrue(repeat_or_segdup_cut_in_track(10, 60, [], [(60, 61)]))
        self.assertFalse(repeat_or_segdup_cut_in_track(10, 60, [(30, 31)], []))
        self.assertFalse(repeat_or_segdup_cut_in_track(10, 60, [(9, 10)], []))
        self.assertIsNone(repeat_or_segdup_cut_in_track(10, 60, None, []))
        self.assertFalse(repeat_or_segdup_cut_in_track(10, 60, [(9, 10), (59, 60)], []))
        self.assertTrue(repeat_or_segdup_cut_in_track(10, 60, [(60, 61)], []))

    def test_flanks_and_anchors_at_cropped_and_complete_edges(self):
        reference = "A" * 100
        covering = [(0, 100)]
        self.assertIsNone(both_masks_contain_full_flanks(reference, 10, 60, covering, covering))
        self.assertFalse(both_masks_contain_full_flanks(
            reference, 10, 60, covering, covering, left_complete=True
        ))
        self.assertIsNone(gene_anchors_in_union(reference, 10, 60, covering))
        self.assertFalse(gene_anchors_in_union(
            reference, 10, 60, covering, left_complete=True
        ))
        self.assertFalse(gene_anchors_in_union(reference, 10, 60, []))
        self.assertIsNone(gene_anchors_in_union(reference, 0, 50, [(50, 81)]))


class CombinedEvaluatorTests(unittest.TestCase):
    def test_empty_clipped_tracks_do_not_exclude_eligible_shift_outside_window(self):
        full = evaluate_deletion_eligibility(
            "A" * 1500, 650, 700, left_complete=True, right_complete=True,
            mask_a=[(0, 450)], mask_b=[(0, 450)],
            gene_intervals=[(169, 200), (250, 281)],
            tandem_repeat_intervals=[(200, 201)], segmental_duplication_intervals=[],
        )
        cropped = evaluate_deletion_eligibility(
            "A" * 400, 100, 150, mask_a=[], mask_b=[], gene_intervals=[],
            tandem_repeat_intervals=[], segmental_duplication_intervals=[],
        )
        self.assertIs(full.eligible, True)
        self.assertIsNone(cropped.eligible)
        self.assertIn("cropped_left_reference_boundary", cropped.shift_enumeration.uncertainty)

    def test_empty_tracks_are_decisive_only_when_global_or_shifts_are_bounded(self):
        arguments = dict(mask_a=[], mask_b=None, gene_intervals=None,
                         tandem_repeat_intervals=None, segmental_duplication_intervals=None)
        cropped = evaluate_deletion_eligibility("A" * 500, 225, 275, **arguments)
        full_contig = evaluate_deletion_eligibility(
            "A" * 500, 225, 275, left_complete=True, right_complete=True,
            annotations_complete=True, **arguments
        )
        bounded = evaluate_deletion_eligibility(
            "C" * 220 + "A" * 50 + "G" * 220, 220, 270, **arguments
        )
        self.assertIsNone(cropped.eligible)
        self.assertIs(full_contig.eligible, False)
        self.assertIs(bounded.eligible, False)

    def test_global_annotation_claim_rejects_each_cropped_boundary(self):
        arguments = dict(mask_a=[], mask_b=[], gene_intervals=[],
                         tandem_repeat_intervals=[], segmental_duplication_intervals=[],
                         annotations_complete=True)
        for left_complete, right_complete in ((False, False), (True, False), (False, True)):
            with self.subTest(left_complete=left_complete, right_complete=right_complete):
                with self.assertRaisesRegex(ValueError, "both reference edges"):
                    evaluate_deletion_eligibility(
                        "A" * 400, 100, 150, left_complete=left_complete,
                        right_complete=right_complete, **arguments
                    )

    def test_cut_on_cropped_right_edge_has_unknown_track_membership(self):
        result = evaluate_deletion_eligibility(
            "C" * 220 + "A" * 50, 220, 270,
            mask_a=[(0, 270)], mask_b=[(0, 270)], gene_intervals=[(189, 220)],
            tandem_repeat_intervals=[], segmental_duplication_intervals=[],
        )
        placement = next(item for item in result.placements if item.interval == (220, 270))
        self.assertIsNone(placement.repeat_or_segdup_cut)
        self.assertIsNone(placement.gene_anchors_in_union)

    def test_cropped_reference_cannot_prove_absence_of_an_unseen_shift(self):
        reference = "A" * 500
        arguments = dict(mask_a=[(0, 500)], mask_b=[(0, 500)],
                         gene_intervals=[(0, 500)], tandem_repeat_intervals=[(0, 1)],
                         segmental_duplication_intervals=[])
        cropped = evaluate_deletion_eligibility(reference, 225, 275, **arguments)
        complete = evaluate_deletion_eligibility(
            reference, 225, 275, left_complete=True, right_complete=True, **arguments
        )
        expanded = evaluate_deletion_eligibility(
            "A" * 800, 525, 575, left_complete=True, right_complete=True,
            mask_a=[(0, 800)], mask_b=[(0, 800)], gene_intervals=[(0, 800)],
            tandem_repeat_intervals=[(300, 301)], segmental_duplication_intervals=[],
        )
        self.assertIsNone(cropped.eligible)
        self.assertFalse(complete.eligible)
        self.assertTrue(expanded.eligible)

    def test_empty_gate_proves_impossible_despite_ambiguous_sequence(self):
        reference = "N" * 500
        defaults = dict(mask_a=[(0, 500)], mask_b=[(0, 500)],
                        gene_intervals=[(0, 500)], tandem_repeat_intervals=None,
                        segmental_duplication_intervals=None)
        for gate, value in (("mask_a", []), ("mask_b", []), ("gene_intervals", [])):
            with self.subTest(gate=gate):
                arguments = dict(defaults, **{gate: value})
                result = evaluate_deletion_eligibility(
                    reference, 225, 275, left_complete=True, right_complete=True, **arguments
                )
                self.assertIs(result.eligible, False)
        result = evaluate_deletion_eligibility(
            reference, 225, 275, left_complete=True, right_complete=True,
            **dict(defaults, tandem_repeat_intervals=[],
                                        segmental_duplication_intervals=[])
        )
        self.assertIs(result.eligible, False)
        self.assertIsNone(evaluate_deletion_eligibility(reference, 225, 275, **defaults).eligible)

    def test_incomplete_insertion_status_can_still_be_ruled_out(self):
        result = evaluate_deletion_eligibility(
            "A" * 500, 225, 275, inserted_sequence=None,
            left_complete=True, right_complete=True,
            mask_a=[], mask_b=None,
            gene_intervals=None, tandem_repeat_intervals=None,
            segmental_duplication_intervals=None,
        )
        self.assertIsNone(result.validation.valid)
        self.assertIs(result.eligible, False)

    def test_ambiguous_deleted_base_with_definite_failures_is_false(self):
        reference = "C" * 220 + "A" * 25 + "N" + "A" * 24 + "G" * 220
        result = evaluate_deletion_eligibility(
            reference, 220, 270, mask_a=[(0, 490)], mask_b=[(0, 490)],
            gene_intervals=[(0, 490)], tandem_repeat_intervals=[(100, 101)],
            segmental_duplication_intervals=[],
        )
        self.assertIs(result.eligible, False)

    def test_repeat_shift_is_applied_before_all_eligibility_checks(self):
        reference = "C" * 220 + "A" * 51 + "G" * 220
        result = evaluate_deletion_eligibility(
            reference,
            221,
            271,
            mask_a=[(0, len(reference))],
            mask_b=[(0, len(reference))],
            gene_intervals=[(189, 220), (270, 301)],
            tandem_repeat_intervals=[(220, 221)],
            segmental_duplication_intervals=[],
        )

        self.assertTrue(result.validation.valid)
        self.assertEqual(
            result.shift_enumeration.placements,
            ((220, 270), (221, 271)),
        )
        self.assertEqual([item.eligible for item in result.placements], [True, False])
        self.assertTrue(result.eligible)

    def test_missing_annotation_data_returns_unknown_when_it_can_change_result(self):
        reference = "C" * 220 + "A" * 50 + "G" * 220
        result = evaluate_deletion_eligibility(
            reference,
            220,
            270,
            mask_a=[(0, len(reference))],
            mask_b=None,
            gene_intervals=[(189, 220), (270, 301)],
            tandem_repeat_intervals=[(220, 221)],
            segmental_duplication_intervals=[],
        )

        self.assertIsNone(result.eligible)
        self.assertIsNone(result.placements[0].both_masks_contain_flanks)
        self.assertIsNone(result.placements[0].eligible)


if __name__ == "__main__":
    unittest.main()
