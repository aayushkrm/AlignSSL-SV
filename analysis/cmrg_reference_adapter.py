"""Adaptive genomic-coordinate adapter for CMRG deletion primitives.

Annotation intervals supplied here use 0-based, half-open contig coordinates.
Each non-``None`` track must describe its complete contig track. The adapter
clips those intervals to each fetched window and translates them to
window-relative coordinates before calling the pure eligibility primitives.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from typing import Optional

from analysis.cmrg_deletion_primitives import (
    MAX_DELETION_LENGTH,
    MIN_DELETION_LENGTH,
    DeletionEvaluation,
    DeletionValidation,
    Interval,
    Intervals,
    enumerate_sequence_equivalent_deletions,
    evaluate_deletion_eligibility,
)


ReferenceFetch = Callable[[str, int, int], str]


@dataclass(frozen=True)
class AdaptiveReferenceResult:
    """Eligibility result and genomic coordinates for the final fetch."""

    contig: str
    deletion_interval: Interval
    window_interval: Optional[Interval]
    evaluation: DeletionEvaluation
    fetch_count: int
    uncertainty: tuple[str, ...]

    @property
    def eligible(self) -> Optional[bool]:
        return self.evaluation.eligible

    @property
    def genomic_placements(self) -> tuple[Interval, ...]:
        """Return assessed placements in contig coordinates."""
        if self.window_interval is None:
            return ()
        offset = self.window_interval[0]
        return tuple(
            (assessment.interval[0] + offset, assessment.interval[1] + offset)
            for assessment in self.evaluation.placements
        )


def _require_int(value: object, name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an integer")
    return value


def _normalize_track(
    intervals: Intervals, contig_length: int, name: str
) -> Intervals:
    if intervals is None:
        return None
    result: list[Interval] = []
    for interval in intervals:
        try:
            start, end = interval
        except (TypeError, ValueError) as error:
            raise ValueError(f"each {name} interval must contain start and end") from error
        start = _require_int(start, f"{name} start")
        end = _require_int(end, f"{name} end")
        if start < 0 or start >= end or end > contig_length:
            raise ValueError(
                f"{name} intervals must satisfy 0 <= start < end <= contig_length"
            )
        result.append((start, end))
    return tuple(result)


def _clip_track(
    intervals: Intervals, window_start: int, window_end: int, contig_length: int
) -> Intervals:
    """Clip a genomic track and shift it into the fetched window.

    Include the base at ``window_end`` when it exists. This lets a cut exactly
    at the cropped right edge retain a known positive track hit.
    """
    if intervals is None:
        return None
    clip_end = min(contig_length, window_end + 1)
    clipped: list[Interval] = []
    for start, end in intervals:
        local_start = max(start, window_start)
        local_end = min(end, clip_end)
        if local_start < local_end:
            clipped.append((local_start - window_start, local_end - window_start))
    return tuple(clipped)


def _allocate_growth(
    wanted_left: int,
    wanted_right: int,
    available: int,
    prefer_left: bool,
) -> tuple[int, int]:
    """Split a fetch budget across unresolved sides, then use any spare room."""
    left_quota = available // 2 + (available % 2 if prefer_left else 0)
    right_quota = available - left_quota
    left = min(wanted_left, left_quota)
    right = min(wanted_right, right_quota)
    spare = available - left - right
    order = ("left", "right") if prefer_left else ("right", "left")
    for side in order:
        if side == "left":
            extra = min(wanted_left - left, spare)
            left += extra
        else:
            extra = min(wanted_right - right, spare)
            right += extra
        spare -= extra
    return left, right


def _unknown_evaluation(reason: str, deletion_length: int) -> DeletionEvaluation:
    validation = DeletionValidation(None, reason, deletion_length, None)
    return DeletionEvaluation(validation, None, (), None)


def evaluate_deletion_with_adaptive_reference(
    fetch: ReferenceFetch,
    contig: str,
    contig_length: int,
    start: int,
    end: int,
    *,
    mask_a: Intervals,
    mask_b: Intervals,
    gene_intervals: Intervals,
    tandem_repeat_intervals: Intervals,
    segmental_duplication_intervals: Intervals,
    initial_flank_bases: int = 1_024,
    max_fetch_bases: int = 1_000_000,
) -> AdaptiveReferenceResult:
    """Fetch and grow a reference window until both shift directions resolve.

    ``fetch`` is called as ``fetch(contig, start, end)`` with half-open genomic
    coordinates and must return exactly ``end - start`` bases. Growth is
    limited by ``max_fetch_bases``, the maximum width of any one fetched
    window. A mismatch between canonical bases or a true contig edge resolves
    a shift direction. An ambiguous shift base, an ambiguous deleted base, or
    a cropped edge left unresolved at the fetch limit keeps eligibility
    unknown.

    Non-``None`` annotation tracks are complete, contig-coordinate interval
    lists. ``None`` means that track is unavailable. An empty list means the
    complete track has no intervals on the contig.
    """
    if not callable(fetch):
        raise TypeError("fetch must be callable")
    if not isinstance(contig, str) or not contig:
        raise ValueError("contig must be a non-empty string")
    contig_length = _require_int(contig_length, "contig_length")
    start = _require_int(start, "start")
    end = _require_int(end, "end")
    initial_flank_bases = _require_int(initial_flank_bases, "initial_flank_bases")
    max_fetch_bases = _require_int(max_fetch_bases, "max_fetch_bases")
    if contig_length <= 0:
        raise ValueError("contig_length must be positive")
    if start < 0 or start >= end or end > contig_length:
        raise ValueError("deletion must satisfy 0 <= start < end <= contig_length")
    if initial_flank_bases < 0:
        raise ValueError("initial_flank_bases must be non-negative")
    if max_fetch_bases <= 0:
        raise ValueError("max_fetch_bases must be positive")

    deletion_length = end - start
    if deletion_length < MIN_DELETION_LENGTH:
        validation = DeletionValidation(False, "deletion_too_short", deletion_length, None)
        evaluation = DeletionEvaluation(validation, None, (), False)
        return AdaptiveReferenceResult(
            contig, (start, end), None, evaluation, 0, ("deletion_too_short",)
        )
    if deletion_length > MAX_DELETION_LENGTH:
        validation = DeletionValidation(False, "deletion_too_long", deletion_length, None)
        evaluation = DeletionEvaluation(validation, None, (), False)
        return AdaptiveReferenceResult(
            contig, (start, end), None, evaluation, 0, ("deletion_too_long",)
        )
    tracks = tuple(
        _normalize_track(track, contig_length, name)
        for track, name in (
            (mask_a, "mask_a"),
            (mask_b, "mask_b"),
            (gene_intervals, "gene_intervals"),
            (tandem_repeat_intervals, "tandem_repeat_intervals"),
            (segmental_duplication_intervals, "segmental_duplication_intervals"),
        )
    )
    globally_impossible = (
        tracks[0] == () or tracks[1] == () or tracks[2] == ()
        or (tracks[3] == () and tracks[4] == ())
    )
    if max_fetch_bases < deletion_length:
        reason = "maximum_fetch_bases_exhausted"
        evaluation = _unknown_evaluation(reason, deletion_length)
        if globally_impossible:
            evaluation = replace(evaluation, eligible=False)
        return AdaptiveReferenceResult(
            contig, (start, end), None, evaluation, 0, (reason,)
        )

    flank_budget = max_fetch_bases - deletion_length
    wanted_left = min(start, initial_flank_bases)
    wanted_right = min(contig_length - end, initial_flank_bases)
    left_extent, right_extent = _allocate_growth(
        wanted_left, wanted_right, flank_budget, prefer_left=True
    )
    window_start = start - left_extent
    window_end = end + right_extent
    fetch_count = 0
    prefer_left = True

    while True:
        reference = fetch(contig, window_start, window_end)
        fetch_count += 1
        if not isinstance(reference, str):
            raise TypeError("fetch must return a string")
        if len(reference) != window_end - window_start:
            raise ValueError("fetch returned a sequence with the wrong length")

        local_start = start - window_start
        local_end = end - window_start
        shifts = enumerate_sequence_equivalent_deletions(
            reference,
            local_start,
            local_end,
            left_complete=(window_start == 0),
            right_complete=(window_end == contig_length),
        )
        need_left = "cropped_left_reference_boundary" in shifts.uncertainty
        need_right = "cropped_right_reference_boundary" in shifts.uncertainty
        # All potential equivalent placements need their full 200-base flanks.
        # A true contig edge cannot be expanded and is handled by the primitive.
        if shifts.placements:
            need_left |= window_start > 0 and min(a for a, _ in shifts.placements) < 200
            need_right |= window_end < contig_length and max(b for _, b in shifts.placements) + 200 > len(reference)
        if not need_left and not need_right:
            break

        current_width = window_end - window_start
        if current_width >= max_fetch_bases:
            break
        available = max_fetch_bases - current_width
        next_left = min(start, max(left_extent * 2, left_extent + 1)) if need_left else left_extent
        next_right = (
            min(contig_length - end, max(right_extent * 2, right_extent + 1))
            if need_right
            else right_extent
        )
        growth_left, growth_right = _allocate_growth(
            next_left - left_extent,
            next_right - right_extent,
            available,
            prefer_left,
        )
        if growth_left == 0 and growth_right == 0:
            break
        left_extent += growth_left
        right_extent += growth_right
        window_start = start - left_extent
        window_end = end + right_extent
        prefer_left = not prefer_left

    clipped_tracks = tuple(
        _clip_track(track, window_start, window_end, contig_length) for track in tracks
    )
    complete_contig = window_start == 0 and window_end == contig_length
    evaluation = evaluate_deletion_eligibility(
        reference,
        start - window_start,
        end - window_start,
        mask_a=clipped_tracks[0],
        mask_b=clipped_tracks[1],
        gene_intervals=clipped_tracks[2],
        tandem_repeat_intervals=clipped_tracks[3],
        segmental_duplication_intervals=clipped_tracks[4],
        left_complete=(window_start == 0),
        right_complete=(window_end == contig_length),
        annotations_complete=complete_contig,
    )

    uncertainty = list(evaluation.shift_enumeration.uncertainty if evaluation.shift_enumeration else ())
    ambiguous_shift = any(reason.startswith("ambiguous_") for reason in uncertainty)
    cropped_shift = any(reason.startswith("cropped_") for reason in uncertainty)
    flank_window_incomplete = bool(shifts.placements) and (
        (window_start > 0 and min(a for a, _ in shifts.placements) < 200)
        or (window_end < contig_length and max(b for _, b in shifts.placements) + 200 > len(reference))
    )
    if (cropped_shift or flank_window_incomplete) and window_end - window_start >= max_fetch_bases:
        uncertainty.append("maximum_fetch_bases_exhausted")
    # The input tracks cover the entire contig, so a known empty necessary
    # track proves failure even when reference bases or unseen shifts are unknown.
    globally_impossible = (
        tracks[0] == () or tracks[1] == () or tracks[2] == ()
        or (tracks[3] == () and tracks[4] == ())
    )
    if globally_impossible:
        evaluation = replace(evaluation, eligible=False)
    elif ambiguous_shift or cropped_shift:
        # Unresolved shift boundaries require the conservative adapter contract.
        evaluation = replace(evaluation, eligible=None)

    return AdaptiveReferenceResult(
        contig=contig,
        deletion_interval=(start, end),
        window_interval=(window_start, window_end),
        evaluation=evaluation,
        fetch_count=fetch_count,
        uncertainty=tuple(dict.fromkeys(uncertainty)),
    )
