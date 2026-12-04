"""Synthetic adversarial tests for isolated CMRG VCF record primitives."""

import unittest

from analysis.cmrg_vcf_primitives import (
    genotype_deletion_presence,
    parse_literal_deletions,
)


class LiteralDeletionParsingTests(unittest.TestCase):
    def test_anchored_deletion_uses_zero_based_half_open_coordinates(self):
        result = parse_literal_deletions(
            11,
            "ACGT",
            "A",
            "".join("N" for _ in range(10)) + "ACGT" + "N",
        )[0]

        self.assertEqual(result.status, "deletion")
        self.assertEqual(result.interval, (11, 14))
        self.assertEqual(result.deleted_sequence, "CGT")

    def test_reference_window_offset_maps_interval_to_contig_coordinates(self):
        result = parse_literal_deletions(
            105, "ACGT", "AGT", "GGACGTAA", reference_offset=102
        )[0]

        self.assertEqual(result.status, "deletion")
        self.assertEqual(result.interval, (105, 106))
        self.assertEqual(result.deleted_sequence, "C")

    def test_multiallelic_results_keep_vcf_alt_indexes(self):
        results = parse_literal_deletions(
            21, "ACGT", "A,ACGTT,ATT", "N" * 20 + "ACGT"
        )

        self.assertEqual([item.allele_index for item in results], [1, 2, 3])
        self.assertEqual([item.status for item in results], [
            "deletion", "not_deletion", "unknown"
        ])
        self.assertEqual(results[0].interval, (21, 24))
        self.assertEqual(results[1].reason, "insertion")
        self.assertEqual(results[2].reason, "complex_allele")

    def test_single_substitution_and_reference_allele_are_not_deletions(self):
        results = parse_literal_deletions(
            3, "A", ["T", "A"], "NNAN"
        )

        self.assertEqual([item.status for item in results], [
            "not_deletion", "not_deletion"
        ])
        self.assertEqual(results[0].reason, "single_base_substitution")
        self.assertEqual(results[1].reason, "no_sequence_change")

    def test_multibase_replacement_is_unknown_even_with_one_mismatch(self):
        result = parse_literal_deletions(1, "ACG", "ATG", "ACG")[0]

        self.assertEqual(result.status, "unknown")
        self.assertEqual(result.reason, "complex_allele")

    def test_complex_and_nonliteral_alts_stay_unknown(self):
        results = parse_literal_deletions(
            2,
            "ACG",
            "<DEL>,*,A]chr1:20],AT,NNG",
            "NACG",
        )

        self.assertEqual([item.status for item in results], ["unknown"] * 5)
        self.assertEqual(results[0].reason, "symbolic_alt")
        self.assertEqual(results[1].reason, "spanning_deletion_alt")
        self.assertEqual(results[2].reason, "symbolic_alt")
        self.assertEqual(results[3].reason, "complex_allele")
        self.assertEqual(results[4].reason, "ambiguous_alt")

    def test_right_padded_deletion_is_unknown_away_from_contig_start(self):
        invalid = parse_literal_deletions(2, "AC", "C", "TAC")[0]
        valid_at_start = parse_literal_deletions(1, "AC", "C", "AC")[0]

        self.assertEqual(invalid.status, "unknown")
        self.assertEqual(invalid.reason, "invalid_deletion_padding")
        self.assertEqual(valid_at_start.status, "deletion")
        self.assertEqual(valid_at_start.interval, (0, 1))

    def test_right_padded_insertion_is_unknown_away_from_contig_start(self):
        invalid = parse_literal_deletions(2, "A", "CA", "TAC")[0]
        valid_at_start = parse_literal_deletions(1, "A", "CA", "A")[0]

        self.assertEqual(invalid.status, "unknown")
        self.assertEqual(invalid.reason, "invalid_insertion_padding")
        self.assertEqual(valid_at_start.status, "not_deletion")
        self.assertEqual(valid_at_start.reason, "insertion")

    def test_malformed_multiallelic_alt_field_makes_every_alt_unknown(self):
        for alt_field in ("A,,T", "A,."):
            with self.subTest(alt_field=alt_field):
                results = parse_literal_deletions(1, "A", alt_field, "A")
                self.assertEqual([item.status for item in results], [
                    "unknown"
                ] * len(results))
                self.assertTrue(all(
                    item.reason == "malformed_alt_field" for item in results
                ))

    def test_malformed_alt_field_stays_unknown_for_an_uncalled_target(self):
        malformed = parse_literal_deletions(1, "A", "A,,T", "A")
        result = genotype_deletion_presence(
            "0/2", malformed, target_allele_index=1
        )

        self.assertEqual(result.presence, "unknown")
        self.assertEqual(result.reason, "malformed_alt_field")

    def test_unavailable_ambiguous_mismatched_and_cropped_ref_are_unknown(self):
        scenarios = (
            ("AC", "C", None, None, "reference_unavailable"),
            (None, "C", "AC", None, "ref_unavailable"),
            ("AN", "A", "AN", None, "ambiguous_ref"),
            ("AC", "A", "AT", None, "reference_mismatch"),
            ("AC", "A", "C", None, "reference_out_of_bounds"),
            ("AC", "A", "AN", None, "ambiguous_reference"),
        )
        for ref, alt, sequence, offset, expected_reason in scenarios:
            with self.subTest(expected_reason=expected_reason):
                kwargs = {} if offset is None else {"reference_offset": offset}
                result = parse_literal_deletions(
                    1, ref, alt, sequence, **kwargs
                )[0]
                self.assertEqual(result.status, "unknown")
                self.assertIsNone(result.interval)
                self.assertEqual(result.reason, expected_reason)

    def test_no_alt_field_returns_no_alt_assessments(self):
        self.assertEqual(parse_literal_deletions(1, "A", ".", "A"), ())
        self.assertEqual(parse_literal_deletions(1, "A", None, "A"), ())

    def test_bad_positions_and_offsets_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "1-based"):
            parse_literal_deletions(0, "A", "C", "A")
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            parse_literal_deletions(1, "A", "C", "A", reference_offset=-1)


class GenotypeDeletionPresenceTests(unittest.TestCase):
    def setUp(self):
        self.alleles = parse_literal_deletions(
            10, "ACGT", "A,ACGTT,ATT", "N" * 9 + "ACGT"
        )

    def test_phased_and_unphased_gt_select_the_matching_alt(self):
        phased = genotype_deletion_presence(
            "0|1", self.alleles, target_allele_index=1
        )
        unphased = genotype_deletion_presence(
            "2/1", self.alleles, target_allele_index=1
        )

        self.assertEqual(phased.presence, "present")
        self.assertEqual(phased.target_allele_index, 1)
        self.assertTrue(phased.phased)
        self.assertEqual(unphased.presence, "present")
        self.assertFalse(unphased.phased)

    def test_complete_genotype_without_deletion_is_absent(self):
        result = genotype_deletion_presence(
            "0/2", self.alleles, target_allele_index=1
        )

        self.assertEqual(result.presence, "absent")
        self.assertEqual(result.allele_indices, (0, 2))

    def test_missing_allele_is_unknown_unless_a_deletion_is_already_called(self):
        partial_without_deletion = genotype_deletion_presence(
            "0|.", self.alleles, target_allele_index=1
        )
        partial_with_deletion = genotype_deletion_presence(
            "1|.", self.alleles, target_allele_index=1
        )

        self.assertEqual(partial_without_deletion.presence, "unknown")
        self.assertEqual(partial_without_deletion.reason, "partial_gt")
        self.assertEqual(partial_with_deletion.presence, "present")

    def test_missing_gt_and_out_of_range_alt_are_unknown(self):
        missing = genotype_deletion_presence(
            "./.", self.alleles, target_allele_index=1
        )
        out_of_range = genotype_deletion_presence(
            "0/4", self.alleles, target_allele_index=1
        )

        self.assertEqual(missing.presence, "unknown")
        self.assertEqual(missing.reason, "gt_missing")
        self.assertEqual(out_of_range.presence, "unknown")
        self.assertEqual(out_of_range.reason, "allele_index_out_of_range")

    def test_called_unknown_alt_is_not_silently_absent(self):
        complex_alleles = parse_literal_deletions(
            1, "ACG", "ATG", "ACG"
        )
        result = genotype_deletion_presence(
            "0/1", complex_alleles, target_allele_index=1
        )

        self.assertEqual(result.presence, "unknown")
        self.assertEqual(result.reason, "called_target_alt_unknown")

    def test_symbolic_alt_with_reference_only_gt_does_not_claim_deletion(self):
        symbolic = parse_literal_deletions(1, "A", "<DEL>", "A")

        self.assertEqual(genotype_deletion_presence(
            "0/0", symbolic, target_allele_index=1
        ).presence, "absent")
        self.assertEqual(genotype_deletion_presence(
            "0/1", symbolic, target_allele_index=1
        ).presence, "unknown")

    def test_target_alt_is_independent_of_another_called_deletion(self):
        two_deletions = parse_literal_deletions(
            1, "ACGT", "A,AGT", "ACGT"
        )
        self.assertEqual([item.status for item in two_deletions], [
            "deletion", "deletion"
        ])

        target_two_absent = genotype_deletion_presence(
            "0/1", two_deletions, target_allele_index=2
        )
        target_two_present = genotype_deletion_presence(
            "2|0", two_deletions, target_allele_index=2
        )

        self.assertEqual(target_two_absent.presence, "absent")
        self.assertEqual(target_two_absent.target_allele_index, 2)
        self.assertEqual(target_two_present.presence, "present")

    def test_haploid_and_malformed_gt_are_handled_conservatively(self):
        haploid = genotype_deletion_presence(
            "1", self.alleles, target_allele_index=1
        )
        missing = genotype_deletion_presence(
            None, self.alleles, target_allele_index=1
        )
        mixed = genotype_deletion_presence(
            "0/1|2", self.alleles, target_allele_index=1
        )
        malformed = genotype_deletion_presence(
            "0/x", self.alleles, target_allele_index=1
        )

        self.assertEqual(haploid.presence, "present")
        self.assertIsNone(haploid.phased)
        self.assertEqual(missing.presence, "unknown")
        self.assertEqual(mixed.reason, "mixed_phase_separators")
        self.assertEqual(malformed.reason, "malformed_gt")


if __name__ == "__main__":
    unittest.main()
