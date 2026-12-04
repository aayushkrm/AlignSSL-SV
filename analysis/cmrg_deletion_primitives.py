"""Pure primitives for a narrow, sequence-based deletion screen.

Coordinates are 0-based and half-open. The functions operate on a literal
reference string and explicit intervals. They do not parse VCF, reconstruct
symbolic alleles, inspect genotypes, or establish truth-set presence.

Missing annotation intervals are represented by ``None``. Provided intervals
are complete within the supplied reference window, in window-relative
coordinates; an empty collection has no covered bases in that window. It does
not establish that the annotation is empty outside a cropped window.
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Optional


Interval = tuple[int, int]
Intervals = Optional[Sequence[Interval]]
TriState = Optional[bool]

MIN_DELETION_LENGTH = 50
MAX_DELETION_LENGTH = 2_000
FLANK_LENGTH = 200
GENE_ANCHOR_LENGTH = 31
_CANONICAL_BASES = frozenset("ACGT")


@dataclass(frozen=True)
class DeletionValidation:
    """Result of checking a literal, zero-insertion deletion interval."""

    valid: TriState
    reason: Optional[str]
    length: Optional[int]
    deleted_sequence: Optional[str]


@dataclass(frozen=True)
class ShiftEnumeration:
    """Equivalent placements found in the supplied reference string.

    ``complete`` is false when ambiguous bases or a cropped reference edge
    prevent deciding whether further shifts are equivalent. Placements reached
    through canonical, matching boundary bases remain listed.
    """

    placements: tuple[Interval, ...]
    complete: bool
    uncertainty: tuple[str, ...]


@dataclass(frozen=True)
class PlacementAssessment:
    """Three independent checks for one sequence-equivalent placement."""

    interval: Interval
    both_masks_contain_flanks: TriState
    gene_anchors_in_union: TriState
    repeat_or_segdup_cut: TriState

    @property
    def eligible(self) -> TriState:
        checks = (
            self.both_masks_contain_flanks,
            self.gene_anchors_in_union,
            self.repeat_or_segdup_cut,
        )
        if any(value is False for value in checks):
            return False
        if all(value is True for value in checks):
            return True
        return None


@dataclass(frozen=True)
class DeletionEvaluation:
    """Combined result over every enumerated equivalent placement."""

    validation: DeletionValidation
    shift_enumeration: Optional[ShiftEnumeration]
    placements: tuple[PlacementAssessment, ...]
    eligible: TriState


def _require_int(value: object, name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an integer")
    return value


def _require_reference(reference: object) -> str:
    if not isinstance(reference, str):
        raise TypeError("reference must be a string")
    return reference


def _valid_reference_interval(reference: str, start: int, end: int) -> bool:
    return 0 <= start < end <= len(reference)


def _require_reference_interval(reference: str, start: int, end: int) -> None:
    if not _valid_reference_interval(reference, start, end):
        raise ValueError("interval must satisfy 0 <= start < end <= len(reference)")


def validate_simple_deletion(
    reference: str,
    start: int,
    end: int,
    inserted_sequence: Optional[str] = "",
) -> DeletionValidation:
    """Validate a 50–2,000-base deletion with no inserted sequence.

    A ``None`` inserted sequence means that insertion status is unknown. The
    bounds are inclusive. This checks interval shape and size against the
    supplied string; it does not validate a VCF REF/ALT representation.
    """

    reference = _require_reference(reference)
    start = _require_int(start, "start")
    end = _require_int(end, "end")

    if not _valid_reference_interval(reference, start, end):
        return DeletionValidation(False, "invalid_interval", None, None)

    length = end - start
    deleted_sequence = reference[start:end]
    if length < MIN_DELETION_LENGTH:
        return DeletionValidation(False, "deletion_too_short", length, deleted_sequence)
    if length > MAX_DELETION_LENGTH:
        return DeletionValidation(False, "deletion_too_long", length, deleted_sequence)
    if inserted_sequence is None:
        return DeletionValidation(None, "inserted_sequence_unknown", length, deleted_sequence)
    if not isinstance(inserted_sequence, str):
        raise TypeError("inserted_sequence must be a string or None")
    if inserted_sequence:
        return DeletionValidation(False, "insertion_present", length, deleted_sequence)
    return DeletionValidation(True, None, length, deleted_sequence)


def _compare_shift_bases(
    reference: str,
    first_index: int,
    second_index: int,
    direction: str,
) -> tuple[TriState, Optional[str]]:
    first = reference[first_index].upper()
    second = reference[second_index].upper()
    if first not in _CANONICAL_BASES or second not in _CANONICAL_BASES:
        return None, f"ambiguous_{direction}_shift_boundary"
    return first == second, None


def enumerate_sequence_equivalent_deletions(
    reference: str,
    start: int,
    end: int,
    *,
    left_complete: bool = False,
    right_complete: bool = False,
) -> ShiftEnumeration:
    """Enumerate literal sequence-equivalent placements of a simple deletion.

    A one-base shift is accepted only when the exchanged reference bases are
    the same canonical base (case-insensitive). Ambiguous symbols do not prove
    equivalence. The returned placements include the input interval. Set each
    completeness flag only when that string edge is the actual contig edge.
    Coordinates, including annotations, are relative to the supplied string.
    """

    validation = validate_simple_deletion(reference, start, end)
    if validation.valid is not True:
        raise ValueError(
            "repeat-shift enumeration requires a valid 50–2,000-base deletion"
        )

    _require_boundary_flags(left_complete, right_complete)
    size = end - start
    leftmost = start
    rightmost = start
    uncertainty: list[str] = []

    deleted_sequence = reference[start:end]
    deleted_has_ambiguity = any(base.upper() not in _CANONICAL_BASES for base in deleted_sequence)
    if deleted_has_ambiguity:
        uncertainty.append("ambiguous_base_in_deleted_interval")

    while leftmost > 0:
        is_equal, reason = _compare_shift_bases(
            reference, leftmost - 1, leftmost + size - 1, "left"
        )
        if reason is not None:
            uncertainty.append(reason)
            break
        if not is_equal:
            break
        leftmost -= 1

    while rightmost + size < len(reference):
        is_equal, reason = _compare_shift_bases(
            reference, rightmost, rightmost + size, "right"
        )
        if reason is not None:
            uncertainty.append(reason)
            break
        if not is_equal:
            break
        rightmost += 1

    if leftmost == 0 and not left_complete:
        uncertainty.append("cropped_left_reference_boundary")
    if rightmost + size == len(reference) and not right_complete:
        uncertainty.append("cropped_right_reference_boundary")

    placements = tuple((offset, offset + size) for offset in range(leftmost, rightmost + 1))
    return ShiftEnumeration(
        placements=placements,
        complete=not uncertainty,
        uncertainty=tuple(dict.fromkeys(uncertainty)),
    )


def _validated_intervals(intervals: Sequence[Interval]) -> tuple[Interval, ...]:
    normalized: list[Interval] = []
    for interval in intervals:
        try:
            start, end = interval
        except (TypeError, ValueError) as error:
            raise ValueError("each annotation interval must contain start and end") from error
        start = _require_int(start, "interval start")
        end = _require_int(end, "interval end")
        if start < 0 or start >= end:
            raise ValueError("annotation intervals must satisfy 0 <= start < end")
        normalized.append((start, end))
    return tuple(sorted(normalized))


def _prepare_intervals(intervals: Intervals) -> Intervals:
    """Validate and merge intervals once for binary-search queries."""
    if intervals is None:
        return None
    merged: list[Interval] = []
    for start, end in _validated_intervals(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return tuple(merged)


def _covered(start: int, end: int, intervals: Intervals) -> TriState:
    if intervals is None:
        return None
    index = bisect_right(intervals, (start, float("inf"))) - 1
    return index >= 0 and intervals[index][1] >= end


def _all_checks(*checks: TriState) -> TriState:
    if any(check is False for check in checks):
        return False
    return True if all(check is True for check in checks) else None


def _require_boundary_flags(left_complete: bool, right_complete: bool) -> None:
    if not isinstance(left_complete, bool) or not isinstance(right_complete, bool):
        raise TypeError("reference boundary completeness flags must be bool")


def interval_is_covered(start: int, end: int, intervals: Intervals) -> TriState:
    """Check coverage by an interval union; None means missing annotations."""
    start = _require_int(start, "start")
    end = _require_int(end, "end")
    if start < 0 or start >= end:
        raise ValueError("query interval must satisfy 0 <= start < end")
    return _covered(start, end, _prepare_intervals(intervals))


def _window_coverage(
    start: int, end: int, length: int, intervals: Intervals,
    left_complete: bool, right_complete: bool,
) -> TriState:
    """Check visible coverage and conservatively handle missing sequence."""
    if (start < 0 and left_complete) or (end > length and right_complete):
        return False
    visible_start, visible_end = max(0, start), min(length, end)
    if visible_start < visible_end:
        visible = _covered(visible_start, visible_end, intervals)
        if visible is False:
            return False
    else:
        visible = True
    if start < 0 or end > length:
        return None
    return visible


def _flanks(reference: str, start: int, end: int, mask_a: Intervals,
            mask_b: Intervals, left_complete: bool, right_complete: bool) -> TriState:
    return _all_checks(*(
        _window_coverage(start - FLANK_LENGTH, end + FLANK_LENGTH, len(reference),
                         mask, left_complete, right_complete)
        for mask in (mask_a, mask_b)
    ))


def both_masks_contain_full_flanks(
    reference: str, start: int, end: int, mask_a: Intervals, mask_b: Intervals,
    *, left_complete: bool = False, right_complete: bool = False,
) -> TriState:
    """Check full 200-base flanks in each mask; cropped edges are unknown."""
    reference = _require_reference(reference)
    start = _require_int(start, "start")
    end = _require_int(end, "end")
    _require_reference_interval(reference, start, end)
    _require_boundary_flags(left_complete, right_complete)
    return _flanks(reference, start, end, _prepare_intervals(mask_a),
                   _prepare_intervals(mask_b), left_complete, right_complete)


def _anchors(reference: str, start: int, end: int, genes: Intervals,
             left_complete: bool, right_complete: bool) -> TriState:
    return _all_checks(
        _window_coverage(start - GENE_ANCHOR_LENGTH, start, len(reference), genes,
                         left_complete, right_complete),
        _window_coverage(end, end + GENE_ANCHOR_LENGTH, len(reference), genes,
                         left_complete, right_complete),
    )


def gene_anchors_in_union(
    reference: str, start: int, end: int, gene_intervals: Intervals,
    *, left_complete: bool = False, right_complete: bool = False,
) -> TriState:
    """Check adjacent 31-base anchors in the gene union, with cropped edges unknown."""
    reference = _require_reference(reference)
    start = _require_int(start, "start")
    end = _require_int(end, "end")
    _require_reference_interval(reference, start, end)
    _require_boundary_flags(left_complete, right_complete)
    return _anchors(reference, start, end, _prepare_intervals(gene_intervals),
                    left_complete, right_complete)


def _cut_in_intervals(cut: int, intervals: Intervals) -> TriState:
    if intervals is None:
        return None
    index = bisect_right(intervals, (cut, float("inf"))) - 1
    return index >= 0 and intervals[index][0] <= cut < intervals[index][1]


def _repeat_or_segdup_cut(start: int, end: int, repeats: Intervals,
                          segdups: Intervals, *, right_edge: Optional[int] = None,
                          right_complete: bool = True) -> TriState:
    checks = []
    for track in (repeats, segdups):
        for cut in (start, end):
            hit = _cut_in_intervals(cut, track)
            if hit is False and cut == right_edge and not right_complete:
                hit = None
            checks.append(hit)
    if any(check is True for check in checks):
        return True
    return False if all(check is False for check in checks) else None


def repeat_or_segdup_cut_in_track(
    start: int, end: int, tandem_repeat_intervals: Intervals,
    segmental_duplication_intervals: Intervals,
) -> TriState:
    """A cut c lies in a track interval [a, b) exactly when a <= c < b."""
    start = _require_int(start, "start")
    end = _require_int(end, "end")
    if start < 0 or start >= end:
        raise ValueError("deletion interval must satisfy 0 <= start < end")
    return _repeat_or_segdup_cut(start, end, _prepare_intervals(tandem_repeat_intervals),
                                 _prepare_intervals(segmental_duplication_intervals))


def evaluate_deletion_eligibility(
    reference: str,
    start: int,
    end: int,
    *,
    inserted_sequence: Optional[str] = "",
    mask_a: Intervals,
    mask_b: Intervals,
    gene_intervals: Intervals,
    tandem_repeat_intervals: Intervals,
    segmental_duplication_intervals: Intervals,
    left_complete: bool = False,
    right_complete: bool = False,
    annotations_complete: bool = False,
) -> DeletionEvaluation:
    """Evaluate every sequence-equivalent placement against the requested gates.

    Annotation checks run after repeat-shift enumeration. ``eligible`` is
    unknown when missing annotations or ambiguous reference symbols could
    change the answer. All supplied tracks must be complete within the supplied
    reference window. ``annotations_complete=True`` requires both reference
    edges to be complete; it is rejected for cropped windows. On a complete
    contig, supplied tracks cover the entire contig and empty tracks can prove
    a gate impossible. Conservative unknowns can increase the upper bound.
    A positive means at least one known placement passes all three checks on
    the supplied literal reference string.
    """

    _require_boundary_flags(left_complete, right_complete)
    if not isinstance(annotations_complete, bool):
        raise TypeError("annotations_complete must be bool")
    if annotations_complete and not (left_complete and right_complete):
        raise ValueError("annotations_complete requires both reference edges to be complete")

    validation = validate_simple_deletion(reference, start, end, inserted_sequence)
    if validation.valid is False:
        return DeletionEvaluation(validation, None, (), validation.valid)
    shifts = enumerate_sequence_equivalent_deletions(
        reference, start, end, left_complete=left_complete, right_complete=right_complete
    )
    prepared_mask_a, prepared_mask_b, prepared_genes, prepared_repeats, prepared_segdups = (
        _prepare_intervals(track) for track in
        (mask_a, mask_b, gene_intervals, tandem_repeat_intervals, segmental_duplication_intervals)
    )
    assessments = tuple(
        PlacementAssessment(
            interval=placement,
            both_masks_contain_flanks=_flanks(
                reference, *placement, prepared_mask_a, prepared_mask_b, left_complete, right_complete
            ),
            gene_anchors_in_union=_anchors(
                reference, *placement, prepared_genes, left_complete, right_complete
            ),
            repeat_or_segdup_cut=_repeat_or_segdup_cut(
                *placement, prepared_repeats, prepared_segdups,
                right_edge=len(reference), right_complete=right_complete,
            ),
        )
        for placement in shifts.placements
    )

    deleted_sequence_is_ambiguous = "ambiguous_base_in_deleted_interval" in shifts.uncertainty
    annotations_global = left_complete and right_complete
    impossible_gate = annotations_global and (
        prepared_mask_a == () or prepared_mask_b == () or prepared_genes == ()
        or (prepared_repeats == () and prepared_segdups == ())
    )
    possible_unseen_shift = any(
        reason != "ambiguous_base_in_deleted_interval" for reason in shifts.uncertainty
    )
    if impossible_gate:
        eligible: TriState = False
    elif any(assessment.eligible is True for assessment in assessments):
        eligible = None if validation.valid is None or deleted_sequence_is_ambiguous else True
    elif possible_unseen_shift or any(item.eligible is None for item in assessments):
        eligible = None
    else:
        eligible = False

    return DeletionEvaluation(validation, shifts, assessments, eligible)
