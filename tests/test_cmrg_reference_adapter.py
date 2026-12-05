"""Synthetic boundary tests for adaptive reference fetching."""
from analysis.cmrg_reference_adapter import evaluate_deletion_with_adaptive_reference as evaluate


def tracks(n):
    return dict(mask_a=[(0, n)], mask_b=[(0, n)], gene_intervals=[(0, n)],
                tandem_repeat_intervals=[(0, n)], segmental_duplication_intervals=[])


def test_adaptive_shift_uses_genomic_coordinates():
    ref = 'C' * 300 + 'A' * 80 + 'G' * 300
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 310, 360,
                      initial_flank_bases=10, max_fetch_bases=680, **tracks(len(ref)))
    assert result.eligible is True
    assert (300, 350) in result.genomic_placements
    assert (330, 380) in result.genomic_placements
    assert result.fetch_count > 1


def test_fetch_limit_is_unknown_not_false():
    ref = 'A' * 1000
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 400, 450,
                      initial_flank_bases=10, max_fetch_bases=100, **tracks(len(ref)))
    assert result.eligible is None
    assert 'maximum_fetch_bases_exhausted' in result.uncertainty


def test_bad_fetch_length_fails_closed():
    ref = 'A' * 500
    try:
        evaluate(lambda c, s, e: ref[s:e-1], 'chr1', len(ref), 200, 250, **tracks(len(ref)))
    except ValueError as error:
        assert 'wrong length' in str(error)
    else:
        raise AssertionError('short reference fetch accepted')


def test_missing_track_is_unknown():
    ref = 'C' * 300 + 'A' * 50 + 'G' * 300
    data = tracks(len(ref)); data['mask_a'] = None
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 300, 350, **data)
    assert result.eligible is None


def test_flank_fetch_exhaustion_is_explained():
    ref = 'C' * 300 + 'A' * 50 + 'G' * 300
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 300, 350,
                      initial_flank_bases=10, max_fetch_bases=100, **tracks(len(ref)))
    assert result.eligible is None
    assert 'maximum_fetch_bases_exhausted' in result.uncertainty


def test_empty_complete_mask_proves_failure_despite_ambiguous_sequence():
    ref = 'C' * 300 + 'A' * 25 + 'N' + 'A' * 24 + 'G' * 300
    data = tracks(len(ref)); data['mask_a'] = []
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 300, 350, **data)
    assert result.eligible is False


def test_proven_placement_survives_other_flank_exhaustion():
    ref = 'C' * 300 + 'A' * 80 + 'G' * 300
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 310, 360,
                      max_fetch_bases=450, **tracks(len(ref)))
    assert result.eligible is True
    assert 'maximum_fetch_bases_exhausted' in result.uncertainty


def test_empty_mask_proves_failure_before_too_small_fetch():
    ref = 'C' * 300 + 'A' * 80 + 'G' * 300
    data = tracks(len(ref)); data['mask_a'] = []
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 310, 360,
                      max_fetch_bases=49, **data)
    assert result.eligible is False


def test_unresolved_shift_boundary_remains_unknown():
    ref = 'C' * 300 + 'A' * 50 + 'N' + 'G' * 299
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 300, 350, **tracks(len(ref)))
    assert result.eligible is None
    assert 'ambiguous_right_shift_boundary' in result.uncertainty


def test_cropped_shift_remains_unknown_despite_a_passing_placement():
    ref = 'A' * 1000
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 400, 450,
                      max_fetch_bases=450, **tracks(len(ref)))
    assert result.eligible is None


def test_flank_limit_preserves_definite_other_gate_failure():
    ref = 'C' * 300 + 'A' * 50 + 'G' * 300
    data = tracks(len(ref)); data['tandem_repeat_intervals'] = [(0, 1)]
    result = evaluate(lambda c, s, e: ref[s:e], 'chr1', len(ref), 300, 350,
                      max_fetch_bases=100, **data)
    assert result.eligible is False
