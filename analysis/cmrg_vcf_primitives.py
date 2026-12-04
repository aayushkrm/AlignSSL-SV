"""Small, conservative primitives for interpreting one VCF record.

This module handles literal REF/ALT alleles and a supplied reference string.
It does not read VCF files, normalize variants, use truth data, or score calls.
Deletion intervals use 0-based, half-open coordinates on the reference
contig. ``reference_offset`` gives the contig coordinate of the first base in
the supplied reference string. A trimmed interval describes this record's
representation. In repeats, it is not necessarily the unique biological
breakpoint.

Unsupported or unverifiable alleles remain explicitly unknown. In
particular, symbolic alleles, spanning-deletion stars, complex replacements,
and missing or ambiguous reference sequence are not treated as evidence of
absence.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal, Optional


Interval = tuple[int, int]
AlleleStatus = Literal["deletion", "not_deletion", "unknown"]
PresenceStatus = Literal["present", "absent", "unknown"]

_CANONICAL_BASES = frozenset("ACGT")


@dataclass(frozen=True)
class AlleleAssessment:
    """Interpretation of one ALT allele, with its VCF 1-based ALT index."""

    allele_index: int
    alt: str
    status: AlleleStatus
    interval: Optional[Interval] = None
    deleted_sequence: Optional[str] = None
    reason: Optional[str] = None


@dataclass(frozen=True)
class GenotypeAssessment:
    """Presence of one target ALT allele in a sample GT field."""

    presence: PresenceStatus
    target_allele_index: int
    allele_indices: Optional[tuple[Optional[int], ...]]
    phased: Optional[bool]
    reason: Optional[str] = None


def _require_int(value: object, name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an integer")
    return value


def _alts_from_field(alts: str | Sequence[str] | None) -> tuple[str, ...]:
    if alts is None or alts == ".":
        return ()
    if isinstance(alts, str):
        return tuple(alts.split(","))
    if not isinstance(alts, Sequence):
        raise TypeError("alts must be a comma-separated string or a sequence of strings")
    if any(not isinstance(alt, str) for alt in alts):
        raise TypeError("each ALT allele must be a string")
    return tuple(alts)


def _unknown_alleles(alts: tuple[str, ...], reason: str) -> tuple[AlleleAssessment, ...]:
    return tuple(
        AlleleAssessment(index, alt, "unknown", reason=reason)
        for index, alt in enumerate(alts, start=1)
    )


def _reference_status(
    pos: int,
    ref: str | None,
    reference_sequence: str | None,
    reference_offset: int,
) -> tuple[Optional[str], Optional[str]]:
    """Return the reason when REF cannot be verified, else ``(None, REF)``."""
    if ref is None or ref == "." or ref == "":
        return "ref_unavailable", None
    if not isinstance(ref, str):
        raise TypeError("ref must be a string or None")
    ref_upper = ref.upper()
    if any(base not in _CANONICAL_BASES for base in ref_upper):
        return "ambiguous_ref", None
    if reference_sequence is None:
        return "reference_unavailable", None
    if not isinstance(reference_sequence, str):
        raise TypeError("reference_sequence must be a string or None")

    record_start = pos - 1
    local_start = record_start - reference_offset
    local_end = local_start + len(ref)
    if local_start < 0 or local_end > len(reference_sequence):
        return "reference_out_of_bounds", None

    observed = reference_sequence[local_start:local_end].upper()
    if any(base not in _CANONICAL_BASES for base in observed):
        return "ambiguous_reference", None
    if observed != ref_upper:
        return "reference_mismatch", None
    return None, ref_upper


def _assess_literal_alt(
    *,
    allele_index: int,
    ref: str,
    alt: str,
    record_start: int,
    at_contig_start: bool,
) -> AlleleAssessment:
    if not alt or alt == ".":
        return AlleleAssessment(
            allele_index, alt, "unknown", reason="alt_unavailable"
        )
    if alt == "*":
        return AlleleAssessment(
            allele_index, alt, "unknown", reason="spanning_deletion_alt"
        )
    if alt.startswith("<") or alt.endswith(">") or "[" in alt or "]" in alt:
        return AlleleAssessment(allele_index, alt, "unknown", reason="symbolic_alt")

    alt_upper = alt.upper()
    if any(base not in _CANONICAL_BASES for base in alt_upper):
        return AlleleAssessment(allele_index, alt, "unknown", reason="ambiguous_alt")

    if ref == alt_upper:
        return AlleleAssessment(
            allele_index, alt, "not_deletion", reason="no_sequence_change"
        )

    if len(ref) == len(alt_upper):
        if len(ref) == 1:
            return AlleleAssessment(
                allele_index, alt, "not_deletion", reason="single_base_substitution"
            )
        return AlleleAssessment(allele_index, alt, "unknown", reason="complex_allele")

    prefix_length = 0
    shared_length = min(len(ref), len(alt_upper))
    while prefix_length < shared_length and ref[prefix_length] == alt_upper[prefix_length]:
        prefix_length += 1

    ref_end = len(ref)
    alt_end = len(alt_upper)
    while ref_end > prefix_length and alt_end > prefix_length:
        if ref[ref_end - 1] != alt_upper[alt_end - 1]:
            break
        ref_end -= 1
        alt_end -= 1

    ref_core = ref[prefix_length:ref_end]
    alt_core = alt_upper[prefix_length:alt_end]
    if ref_core and not alt_core:
        if prefix_length == 0 and not at_contig_start:
            return AlleleAssessment(
                allele_index,
                alt,
                "unknown",
                reason="invalid_deletion_padding",
            )
        start = record_start + prefix_length
        end = record_start + ref_end
        return AlleleAssessment(
            allele_index,
            alt,
            "deletion",
            interval=(start, end),
            deleted_sequence=ref_core,
        )
    if not ref_core and alt_core:
        if prefix_length == 0 and not at_contig_start:
            return AlleleAssessment(
                allele_index,
                alt,
                "unknown",
                reason="invalid_insertion_padding",
            )
        return AlleleAssessment(
            allele_index, alt, "not_deletion", reason="insertion"
        )
    if not ref_core and not alt_core:
        return AlleleAssessment(
            allele_index, alt, "not_deletion", reason="no_sequence_change"
        )
    return AlleleAssessment(allele_index, alt, "unknown", reason="complex_allele")


def parse_literal_deletions(
    pos: int,
    ref: str | None,
    alts: str | Sequence[str] | None,
    reference_sequence: str | None,
    *,
    reference_offset: int = 0,
) -> tuple[AlleleAssessment, ...]:
    """Assess each ALT as a literal zero-insertion deletion or not.

    ``pos`` is the 1-based VCF POS. A deletion result contains its 0-based,
    half-open interval on the contig. ``alts`` can be the VCF ALT field or a
    sequence of its alleles; indexes in returned results are 1-based as in GT.

    The supplied reference sequence must cover the REF span. If REF cannot be
    checked, each ALT is unknown. A pure insertion and a single-base
    substitution are known not to be deletions. Symbolic, ambiguous, and
    complex alleles remain unknown. The interval is the placement encoded by
    the record; repeat-equivalent placements may exist.
    """
    pos = _require_int(pos, "pos")
    reference_offset = _require_int(reference_offset, "reference_offset")
    if pos < 1:
        raise ValueError("pos must be a 1-based positive VCF coordinate")
    if reference_offset < 0:
        raise ValueError("reference_offset must be nonnegative")

    alt_values = _alts_from_field(alts)
    if not alt_values:
        return ()
    if any(alt in ("", ".") for alt in alt_values):
        return _unknown_alleles(alt_values, "malformed_alt_field")

    if ref is not None and not isinstance(ref, str):
        raise TypeError("ref must be a string or None")
    reason, ref_upper = _reference_status(
        pos, ref, reference_sequence, reference_offset
    )
    if reason is not None or ref_upper is None:
        return _unknown_alleles(alt_values, reason or "ref_unavailable")

    record_start = pos - 1
    return tuple(
        _assess_literal_alt(
            allele_index=index,
            ref=ref_upper,
            alt=alt,
            record_start=record_start,
            at_contig_start=(record_start == 0 and reference_offset == 0),
        )
        for index, alt in enumerate(alt_values, start=1)
    )


def genotype_deletion_presence(
    gt: str | None,
    alt_assessments: Sequence[AlleleAssessment],
    *,
    target_allele_index: int,
) -> GenotypeAssessment:
    """Return tri-state presence for one deletion ALT in a sample GT.

    ``target_allele_index`` is the 1-based VCF ALT index being evaluated.
    Other deletion ALT alleles do not make this target present. ``gt`` is the
    sample's GT subfield, such as ``0|1`` or ``1/2``. Either phase separator
    is supported. A called target deletion proves presence, even if another
    allele is missing. A missing allele can prevent an absent result. No
    ploidy is assumed.
    """
    target_allele_index = _require_int(target_allele_index, "target_allele_index")
    if target_allele_index < 1:
        raise ValueError("target_allele_index must be a positive 1-based ALT index")

    def result(
        presence: PresenceStatus,
        *,
        allele_indices: Optional[tuple[Optional[int], ...]] = None,
        phased: Optional[bool] = None,
        reason: Optional[str] = None,
    ) -> GenotypeAssessment:
        return GenotypeAssessment(
            presence,
            target_allele_index,
            allele_indices,
            phased,
            reason,
        )

    if gt is None or gt in ("", "."):
        return result("unknown", reason="gt_missing")
    if not isinstance(gt, str):
        raise TypeError("gt must be a string or None")

    has_slash = "/" in gt
    has_pipe = "|" in gt
    if has_slash and has_pipe:
        return result("unknown", reason="mixed_phase_separators")
    phased: Optional[bool] = True if has_pipe else False if has_slash else None
    separator = "|" if has_pipe else "/" if has_slash else None
    tokens = gt.split(separator) if separator is not None else [gt]
    if not tokens or any(token == "" for token in tokens):
        return result("unknown", phased=phased, reason="malformed_gt")

    parsed: list[Optional[int]] = []
    for token in tokens:
        if token == ".":
            parsed.append(None)
        elif token.isascii() and token.isdigit():
            parsed.append(int(token))
        else:
            return result("unknown", phased=phased, reason="malformed_gt")
    allele_indices = tuple(parsed)

    assessments_by_index: dict[int, AlleleAssessment] = {}
    for assessment in alt_assessments:
        if assessment.allele_index < 1 or assessment.allele_index in assessments_by_index:
            return result(
                "unknown",
                allele_indices=allele_indices,
                phased=phased,
                reason="invalid_alt_assessments",
            )
        assessments_by_index[assessment.allele_index] = assessment

    target_assessment = assessments_by_index.get(target_allele_index)
    if target_assessment is None:
        return result(
            "unknown",
            allele_indices=allele_indices,
            phased=phased,
            reason="target_allele_out_of_range",
        )
    if any(
        assessment.reason == "malformed_alt_field"
        for assessment in assessments_by_index.values()
    ):
        return result(
            "unknown",
            allele_indices=allele_indices,
            phased=phased,
            reason="malformed_alt_field",
        )

    for index in allele_indices:
        if index is None or index == 0:
            continue
        if index not in assessments_by_index:
            return result(
                "unknown",
                allele_indices=allele_indices,
                phased=phased,
                reason="allele_index_out_of_range",
            )

    if target_assessment.status == "not_deletion":
        return result("absent", allele_indices=allele_indices, phased=phased)
    if target_allele_index in allele_indices:
        if target_assessment.status == "deletion":
            return result("present", allele_indices=allele_indices, phased=phased)
        return result(
            "unknown",
            allele_indices=allele_indices,
            phased=phased,
            reason="called_target_alt_unknown",
        )
    if all(index is None for index in allele_indices):
        return result(
            "unknown", allele_indices=allele_indices, phased=phased, reason="gt_missing"
        )
    if any(index is None for index in allele_indices):
        return result(
            "unknown", allele_indices=allele_indices, phased=phased, reason="partial_gt"
        )
    return result("absent", allele_indices=allele_indices, phased=phased)
