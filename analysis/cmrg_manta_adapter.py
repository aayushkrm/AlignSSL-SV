"""Bounded, fail-closed adapter from Manta VCF rows to CMRG match primitives.

This module parses candidate/scored Manta VCF stages, verifies supported
deletions against a supplied reference, and emits allele-level
``DeletionCall`` values plus exact/possible ``MatchEdge`` values. It supports
single-ALT, simple deletions in left-anchored literal form and precise
symbolic ``<DEL>`` records that can be reconstructed from ``END``, ``SVLEN``
and the reference. Imprecise, malformed, contradictory, or unsupported
records stay unknown. They can create possible edges, never exact edges.

Exact matching uses the existing adaptive reference adapter to enumerate
repeat-equivalent placements. Exact edges require complete, reference-backed
normalization for both the truth and the call. The result is only an adapter
output. It does not evaluate CMRG eligibility, validate truth provenance,
check external gates, or make a STOP/advance decision.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, Optional

from analysis.cmrg_deletion_primitives import (
    MAX_DELETION_LENGTH,
    MIN_DELETION_LENGTH,
    Interval,
    validate_simple_deletion,
)
from analysis.cmrg_matching_primitives import DeletionCall, MatchEdge
from analysis.cmrg_reference_adapter import evaluate_deletion_with_adaptive_reference
from analysis.cmrg_vcf_primitives import (
    AlleleAssessment,
    genotype_deletion_presence,
    parse_literal_deletions,
)


ReferenceFetch = Callable[[str, int, int], str]
StageName = Literal["candidate", "scored"]
AlleleKind = Literal["deletion", "not_deletion", "unknown"]
Presence = Literal["present", "absent", "unknown"]

_COLUMN_NAMES = ("#CHROM", "POS", "ID", "REF", "ALT", "QUAL", "FILTER", "INFO")
_CANONICAL = frozenset("ACGT")
_INTEGER = re.compile(r"-?[0-9]+\Z", re.ASCII)
_CIGAR_SIMPLE_DELETION = re.compile(r"([1-9][0-9]*)M([1-9][0-9]*)D\Z", re.ASCII)


@dataclass(frozen=True)
class MantaVCFRecord:
    """One parsed VCF row. ``info_items`` keeps duplicates for validation."""

    contig: str
    pos: Optional[int]
    raw_pos: str
    record_id: str
    ref: str
    alts: tuple[str, ...]
    filter_value: str
    info_items: tuple[tuple[str, Optional[str]], ...]
    format_keys: tuple[str, ...]
    sample_values: tuple[tuple[str, str], ...]
    stage: StageName
    line_number: int
    occurrence: int
    issues: tuple[str, ...] = ()

    @property
    def base_key(self) -> str:
        identity = self.record_id
        if identity in ("", "."):
            identity = f"{self.raw_pos}:{self.ref}:{','.join(self.alts)}"
        return f"{self.contig}|{identity}|{self.occurrence}"

    def info_values(self, key: str) -> tuple[Optional[str], ...]:
        return tuple(value for name, value in self.info_items if name == key)

    def sample_value(self, key: str) -> tuple[Optional[str], ...]:
        if self.format_keys.count(key) != 1:
            return ()
        value_index = self.format_keys.index(key)
        result: list[Optional[str]] = []
        for _, sample in self.sample_values:
            values = sample.split(":")
            result.append(values[value_index] if value_index < len(values) else None)
        return tuple(result)


@dataclass(frozen=True)
class MantaVCFStage:
    """Records parsed from one candidate or scored VCF stream."""

    stage: StageName
    sample_name: Optional[str]
    records: tuple[MantaVCFRecord, ...]
    issues: tuple[str, ...]


@dataclass(frozen=True)
class TruthDeletion:
    """A trusted truth allele coordinate used only to form match edges."""

    allele_id: str
    contig: str
    interval: Interval


@dataclass(frozen=True)
class MantaAlleleCall:
    """Assessment of one ALT allele, with its independent caller-stage flags."""

    call: DeletionCall
    contig: str
    record_id: str
    allele_index: int
    alt: str
    kind: AlleleKind
    interval: Optional[Interval]
    possible_interval: Optional[Interval]
    precise: bool
    reference_verified: bool
    genotype_presence: Presence
    uncertainty: tuple[str, ...]


@dataclass(frozen=True)
class MantaAdapterResult:
    """Adapter output for review and use by the existing matching primitive."""

    allele_calls: tuple[MantaAlleleCall, ...]
    edges: tuple[MatchEdge, ...]
    issues: tuple[str, ...]

    @property
    def calls(self) -> tuple[DeletionCall, ...]:
        return tuple(item.call for item in self.allele_calls)


def _parse_info(raw: str) -> tuple[tuple[tuple[str, Optional[str]], ...], tuple[str, ...]]:
    if raw in ("", "."):
        return (), ()
    entries: list[tuple[str, Optional[str]]] = []
    issues: list[str] = []
    for token in raw.split(";"):
        if not token:
            issues.append("empty_info_token")
            continue
        key, separator, value = token.partition("=")
        if not key or any(char.isspace() for char in key):
            issues.append("malformed_info_key")
            continue
        entries.append((key, value if separator else None))
    return tuple(entries), tuple(issues)


def parse_manta_vcf(
    lines: Iterable[str],
    *,
    stage: StageName,
    sample_name: Optional[str] = None,
) -> MantaVCFStage:
    """Parse one Manta VCF stream without interpreting allele equivalence.

    A scored VCF must name one target sample, either by its sole sample column
    or by ``sample_name``. This avoids silently using another sample's GT.
    Rows with malformed values that can still be located are retained with
    issues; rows with fewer than eight columns are reported at stage level.
    """

    if stage not in ("candidate", "scored"):
        raise ValueError("stage must be 'candidate' or 'scored'")
    header: Optional[tuple[str, ...]] = None
    sample_names: tuple[str, ...] = ()
    selected_sample: Optional[str] = None
    records: list[MantaVCFRecord] = []
    issues: list[str] = []
    occurrence_by_key: dict[str, int] = defaultdict(int)

    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.rstrip("\r\n")
        if not line:
            continue
        if line.startswith("##"):
            continue
        if line.startswith("#CHROM"):
            if header is not None:
                raise ValueError("VCF has more than one #CHROM header")
            header = tuple(line.split("\t"))
            if header[:8] != _COLUMN_NAMES:
                raise ValueError("VCF #CHROM header does not have the standard first eight columns")
            if len(header) > 8:
                if len(header) < 10 or header[8] != "FORMAT":
                    raise ValueError("VCF sample columns require a FORMAT column")
                sample_names = header[9:]
                if len(set(sample_names)) != len(sample_names) or any(not item for item in sample_names):
                    raise ValueError("VCF sample names must be non-empty and unique")
            if stage == "scored":
                if sample_name is None:
                    if len(sample_names) != 1:
                        raise ValueError(
                            "scored VCF requires exactly one sample or an explicit sample_name"
                        )
                    selected_sample = sample_names[0]
                else:
                    if sample_name not in sample_names:
                        raise ValueError(
                            f"sample_name is not present in scored VCF: {sample_name}"
                        )
                    selected_sample = sample_name
            continue
        if line.startswith("#"):
            issues.append(f"line_{line_number}:unexpected_header_line")
            continue
        if header is None:
            raise ValueError("VCF record appears before #CHROM header")

        fields = line.split("\t")
        if len(fields) < 8:
            issues.append(f"line_{line_number}:fewer_than_eight_columns")
            continue

        record_issues: list[str] = []
        if len(fields) != len(header):
            record_issues.append("column_count_mismatch")
        raw_pos = fields[1]
        pos: Optional[int]
        if re.fullmatch(r"[0-9]+", raw_pos, re.ASCII):
            parsed_pos = int(raw_pos)
            pos = parsed_pos if parsed_pos > 0 else None
        else:
            pos = None
            record_issues.append("malformed_pos")

        raw_alts = fields[4]
        alts = () if raw_alts in ("", ".") else tuple(raw_alts.split(","))
        info_items, info_issues = _parse_info(fields[7])
        record_issues.extend(info_issues)

        format_keys: tuple[str, ...] = ()
        sample_values: tuple[tuple[str, str], ...] = ()
        if len(fields) > 8:
            if len(fields) < 9 or not sample_names:
                record_issues.append("unexpected_format_or_sample_columns")
            else:
                format_keys = () if fields[8] in ("", ".") else tuple(fields[8].split(":"))
                if len(set(format_keys)) != len(format_keys):
                    record_issues.append("duplicate_format_key")
                if selected_sample is not None:
                    sample_index = sample_names.index(selected_sample)
                    column_index = 9 + sample_index
                    if column_index < len(fields):
                        sample_values = ((selected_sample, fields[column_index]),)
                    else:
                        record_issues.append("sample_column_missing")
        elif stage == "scored":
            record_issues.append("scored_sample_columns_missing")

        identity = fields[2] if fields[2] not in ("", ".") else (
            f"{fields[1]}:{fields[3]}:{raw_alts}"
        )
        duplicate_key = f"{fields[0]}|{identity}"
        occurrence_by_key[duplicate_key] += 1
        occurrence = occurrence_by_key[duplicate_key]
        if occurrence > 1:
            record_issues.append("duplicate_record_identity")

        records.append(
            MantaVCFRecord(
                contig=fields[0],
                pos=pos,
                raw_pos=raw_pos,
                record_id=fields[2],
                ref=fields[3],
                alts=alts,
                filter_value=fields[6],
                info_items=info_items,
                format_keys=format_keys,
                sample_values=sample_values,
                stage=stage,
                line_number=line_number,
                occurrence=occurrence,
                issues=tuple(dict.fromkeys(record_issues)),
            )
        )

    if header is None:
        raise ValueError("VCF is missing a #CHROM header")
    if stage == "scored" and selected_sample is None:
        raise ValueError("scored VCF has no selected sample")
    return MantaVCFStage(stage, selected_sample, tuple(records), tuple(issues))


def _single_info_value(
    record: MantaVCFRecord, key: str
) -> tuple[Optional[str], Optional[str]]:
    values = record.info_values(key)
    if len(values) == 0:
        return None, f"missing_info_{key}"
    if len(values) != 1:
        return None, f"duplicate_info_{key}"
    if values[0] is None or values[0] == "":
        return None, f"malformed_info_{key}"
    return values[0], None


def _parse_integer(value: Optional[str]) -> Optional[int]:
    if value is None or not _INTEGER.fullmatch(value):
        return None
    return int(value)


def _parse_confidence_interval(
    record: MantaVCFRecord, key: str
) -> tuple[Optional[tuple[int, int]], Optional[str]]:
    values = record.info_values(key)
    if not values:
        return (0, 0), None
    if len(values) != 1 or values[0] is None:
        return None, f"malformed_{key.lower()}"
    parts = values[0].split(",")
    if len(parts) != 2:
        return None, f"malformed_{key.lower()}"
    low, high = (_parse_integer(part) for part in parts)
    if low is None or high is None or low > high:
        return None, f"malformed_{key.lower()}"
    return (low, high), None


def _record_precision(
    record: MantaVCFRecord,
) -> tuple[bool, tuple[tuple[int, int], tuple[int, int]], tuple[str, ...]]:
    reasons: list[str] = []
    imprecise_values = record.info_values("IMPRECISE")
    if len(imprecise_values) > 1 or (imprecise_values and imprecise_values[0] is not None):
        reasons.append("malformed_imprecise_flag")
    imprecise = bool(imprecise_values)
    cipos, cipos_error = _parse_confidence_interval(record, "CIPOS")
    ciend, ciend_error = _parse_confidence_interval(record, "CIEND")
    if cipos_error:
        reasons.append(cipos_error)
    if ciend_error:
        reasons.append(ciend_error)
    if cipos is None:
        cipos = (0, 0)
        imprecise = True
    if ciend is None:
        ciend = (0, 0)
        imprecise = True
    if cipos != (0, 0) or ciend != (0, 0):
        imprecise = True
    if imprecise:
        reasons.append("imprecise_breakpoints")
    return not imprecise, (cipos, ciend), tuple(dict.fromkeys(reasons))


def _envelope(intervals: Iterable[Optional[Interval]]) -> Optional[Interval]:
    known = [interval for interval in intervals if interval is not None]
    if not known:
        return None
    return min(start for start, _ in known), max(end for _, end in known)


def _possible_interval(
    pos: Optional[int],
    end: Optional[int],
    ci: tuple[tuple[int, int], tuple[int, int]],
    fallback: Optional[Interval] = None,
) -> Optional[Interval]:
    if pos is None or end is None or pos >= end:
        return fallback
    (start_low, start_high), (end_low, end_high) = ci
    possible_start = max(0, pos + start_low)
    possible_end = end + end_high
    if possible_start >= possible_end:
        return fallback
    return (possible_start, possible_end)


def _cigar_agrees(
    record: MantaVCFRecord, allele_index: int, match_length: int, deletion_length: int
) -> tuple[bool, Optional[str]]:
    values, error = _single_info_value(record, "CIGAR")
    if error == "missing_info_CIGAR":
        return True, None
    if error is not None or values is None:
        return False, error or "malformed_info_CIGAR"
    cigar_values = values.split(",")
    if len(cigar_values) != len(record.alts) or allele_index > len(cigar_values):
        return False, "cigar_alt_cardinality_mismatch"
    match = _CIGAR_SIMPLE_DELETION.fullmatch(cigar_values[allele_index - 1])
    if match is None:
        return False, "unsupported_cigar"
    return (int(match.group(1)) == match_length and int(match.group(2)) == deletion_length,
            None if int(match.group(1)) == match_length and int(match.group(2)) == deletion_length
            else "cigar_length_mismatch")


def _has_inserted_sequence(record: MantaVCFRecord) -> bool:
    """Return true when INFO carries any evidence of inserted sequence."""

    for key in ("SVINSSEQ", "LEFT_SVINSSEQ", "RIGHT_SVINSSEQ"):
        values = record.info_values(key)
        if len(values) > 1:
            return True
        if values and values[0] not in (None, "", "."):
            return True
    values = record.info_values("SVINSLEN")
    if not values:
        return False
    if len(values) != 1:
        return True
    length = _parse_integer(values[0])
    return length != 0


def _sample_scalar(record: MantaVCFRecord, key: str) -> Optional[str]:
    if record.format_keys.count(key) != 1 or len(record.sample_values) != 1:
        return None
    index = record.format_keys.index(key)
    values = record.sample_values[0][1].split(":")
    return values[index] if index < len(values) else None


def _fetch_checked(
    fetch: ReferenceFetch, contig: str, start: int, end: int
) -> str:
    sequence = fetch(contig, start, end)
    if not isinstance(sequence, str):
        raise TypeError("reference_fetch must return a string")
    if len(sequence) != end - start:
        raise ValueError("reference_fetch returned a sequence with the wrong length")
    return sequence.upper()


def _assess_record_alleles(
    record: MantaVCFRecord,
    *,
    reference_fetch: ReferenceFetch,
    contig_lengths: Mapping[str, int],
    max_allele_reference_bases: int,
) -> tuple[MantaAlleleCall, ...]:
    if record.contig not in contig_lengths:
        contig_length = None
    else:
        contig_length = contig_lengths[record.contig]
        if not isinstance(contig_length, int) or isinstance(contig_length, bool) or contig_length <= 0:
            raise ValueError(f"invalid contig length for {record.contig}")

    svtype, svtype_error = _single_info_value(record, "SVTYPE")
    end_text, end_error = _single_info_value(record, "END")
    svlen_text, svlen_error = _single_info_value(record, "SVLEN")
    end_value = _parse_integer(end_text)
    svlen_value = _parse_integer(svlen_text)
    precise, confidence, precision_reasons = _record_precision(record)

    base_reasons = list(record.issues)
    if record.issues:
        base_reasons.append("malformed_vcf_record")
    if svtype_error:
        base_reasons.append(svtype_error)
    if end_error:
        base_reasons.append(end_error)
    if svlen_error:
        base_reasons.append(svlen_error)
    if end_text is not None and end_value is None:
        base_reasons.append("malformed_info_END")
    if svlen_text is not None and svlen_value is None:
        base_reasons.append("malformed_info_SVLEN")
    base_reasons.extend(precision_reasons)
    if record.pos is None:
        base_reasons.append("position_unavailable")
    if contig_length is None:
        base_reasons.append("contig_length_unavailable")
    if end_value is not None and contig_length is not None and end_value > contig_length:
        base_reasons.append("end_out_of_contig_bounds")

    nominal_interval: Optional[Interval] = None
    if record.pos is not None and end_value is not None and record.pos < end_value:
        nominal_interval = (record.pos, end_value)
    coarse_interval = _possible_interval(
        record.pos, end_value, confidence, fallback=nominal_interval
    )

    # A row with several ALTs is kept, but the adapter does not choose which
    # structural representation its shared END and SVLEN describe.
    multiallelic = len(record.alts) != 1
    results: list[MantaAlleleCall] = []
    primitive_assessments: list[AlleleAssessment] = []

    for allele_index, alt in enumerate(record.alts, start=1):
        reasons = list(base_reasons)
        kind: AlleleKind = "unknown"
        interval: Optional[Interval] = None
        possible_interval = coarse_interval
        reference_verified = False
        allele_precise = precise and not record.issues

        if multiallelic:
            reasons.append("multiallelic_record_unsupported")
        elif svtype != "DEL":
            if alt == "<DEL>" or alt == "*" or svtype is None:
                reasons.append("svtype_alt_unresolved")
            elif alt.startswith("<") or alt.endswith(">") or "[" in alt or "]" in alt:
                if svtype_error is not None or record.issues:
                    reasons.append("svtype_unresolved")
                else:
                    kind = "not_deletion"
            else:
                # Literal alleles with a non-DEL SVTYPE need a separate
                # consistency review. Do not call them absent here.
                reasons.append("non_del_literal_allele_unresolved")
            if svtype_error is not None or record.issues:
                reasons.append("svtype_unresolved")
        elif record.pos is None or contig_length is None or end_value is None:
            reasons.append("deletion_coordinates_unresolved")
        elif nominal_interval is None or end_value > contig_length:
            reasons.append("invalid_deletion_coordinates")
        elif alt == "<DEL>":
            deletion_length = end_value - record.pos
            if len(record.ref) != 1 or record.ref.upper() not in _CANONICAL:
                reasons.append("symbolic_del_requires_single_base_ref")
            elif svlen_value != -deletion_length:
                reasons.append("symbolic_del_svlen_mismatch")
            elif not MIN_DELETION_LENGTH <= deletion_length <= MAX_DELETION_LENGTH:
                reasons.append("deletion_length_out_of_cmrg_scope")
            elif deletion_length + 1 > max_allele_reference_bases:
                reasons.append("reference_span_exceeds_adapter_limit")
            elif record.issues or any(
                reason.startswith("malformed_") or reason.startswith("duplicate_")
                for reason in reasons
            ):
                reasons.append("symbolic_del_metadata_unresolved")
            elif _has_inserted_sequence(record):
                reasons.append("symbolic_del_insertion_metadata_present")
            else:
                ref_start = record.pos - 1
                ref_end = end_value
                if ref_start < 0 or ref_end > contig_length:
                    reasons.append("symbolic_del_reference_out_of_bounds")
                else:
                    observed = _fetch_checked(reference_fetch, record.contig, ref_start, ref_end)
                    deleted = observed[1:]
                    validation = validate_simple_deletion(deleted, 0, len(deleted))
                    cigar_ok, cigar_error = _cigar_agrees(
                        record, allele_index, len(record.ref), deletion_length
                    )
                    if observed[0] != record.ref.upper():
                        reasons.append("reference_mismatch")
                    elif any(base not in _CANONICAL for base in observed):
                        reasons.append("ambiguous_reference")
                    elif validation.valid is not True:
                        reasons.append(validation.reason or "invalid_symbolic_deletion")
                    elif not cigar_ok:
                        reasons.append(cigar_error or "cigar_mismatch")
                    else:
                        interval = nominal_interval
                        reference_verified = True
                        kind = "deletion" if allele_precise else "unknown"
                        if not allele_precise:
                            reasons.append("symbolic_del_breakpoints_imprecise")
        elif alt.startswith("<") or alt.endswith(">") or "[" in alt or "]" in alt or alt == "*":
            reasons.append("unsupported_symbolic_del")
        elif len(record.ref) > max_allele_reference_bases:
            reasons.append("reference_span_exceeds_adapter_limit")
        elif record.pos - 1 + len(record.ref) > contig_length:
            reasons.append("reference_out_of_contig_bounds")
        else:
            ref_start = record.pos - 1
            observed = _fetch_checked(
                reference_fetch, record.contig, ref_start, ref_start + len(record.ref)
            )
            parsed = parse_literal_deletions(
                record.pos,
                record.ref,
                record.alts,
                observed,
                reference_offset=ref_start,
            )
            if len(parsed) != 1:
                reasons.append("literal_allele_assessment_missing")
            elif parsed[0].status == "not_deletion":
                reasons.append(parsed[0].reason or "not_deletion")
                reasons.append("literal_allele_conflicts_with_svtype_del")
            elif parsed[0].status == "unknown":
                reasons.append(parsed[0].reason or "literal_allele_unknown")
            else:
                candidate_interval = parsed[0].interval
                if candidate_interval is None:
                    reasons.append("literal_deletion_interval_missing")
                else:
                    interval = candidate_interval
                    possible_interval = _envelope((
                        candidate_interval,
                        coarse_interval,
                        _possible_interval(*candidate_interval, confidence),
                    ))
                    deletion_length = candidate_interval[1] - candidate_interval[0]
                    cigar_ok, cigar_error = _cigar_agrees(
                        record, allele_index, len(alt), deletion_length
                    )
                    if candidate_interval[0] != record.pos:
                        reasons.append("noncanonical_manta_deletion_padding")
                    elif end_value != candidate_interval[1]:
                        reasons.append("literal_del_end_mismatch")
                    elif svlen_value != -deletion_length:
                        reasons.append("literal_del_svlen_mismatch")
                    elif not cigar_ok:
                        reasons.append(cigar_error or "cigar_mismatch")
                    elif _has_inserted_sequence(record):
                        reasons.append("literal_del_insertion_metadata_present")
                    elif not allele_precise:
                        reasons.append("literal_del_breakpoints_imprecise")
                    elif record.issues or any(
                        reason.startswith("malformed_") or reason.startswith("duplicate_")
                        for reason in reasons
                    ):
                        reasons.append("literal_del_metadata_unresolved")
                    else:
                        kind = "deletion"
                        reference_verified = True

        if kind == "not_deletion":
            primitive_assessments.append(
                AlleleAssessment(allele_index, alt, "not_deletion", reason="manta_svtype_not_del")
            )
        elif kind == "deletion":
            primitive_assessments.append(
                AlleleAssessment(allele_index, alt, "deletion", interval=interval)
            )
        else:
            primitive_assessments.append(
                AlleleAssessment(allele_index, alt, "unknown", reason="manta_allele_unknown")
            )

        # A CMRG deletion call is one ALT allele. Unknown symbolic records and
        # malformed records retain their genotype as unknown, never as absent.
        gt = _sample_scalar(record, "GT") if record.stage == "scored" else None
        try:
            genotype = genotype_deletion_presence(
                gt,
                tuple(primitive_assessments),
                target_allele_index=allele_index,
            )
        except (TypeError, ValueError):
            genotype = None
        presence: Presence = genotype.presence if genotype is not None else "unknown"

        pass_nonref = False
        if record.stage == "scored":
            pass_nonref = (
                record.filter_value == "PASS"
                and _sample_scalar(record, "FT") == "PASS"
                and presence == "present"
            )

        call_id = f"{record.base_key}|ALT{allele_index}"
        call = DeletionCall(
            call_id=call_id,
            candidate_emitted=(record.stage == "candidate"),
            scored=(record.stage == "scored"),
            pass_nonref=pass_nonref,
        )
        results.append(
            MantaAlleleCall(
                call=call,
                contig=record.contig,
                record_id=record.record_id,
                allele_index=allele_index,
                alt=alt,
                kind=kind,
                interval=interval,
                possible_interval=possible_interval,
                precise=allele_precise,
                reference_verified=reference_verified,
                genotype_presence=presence,
                uncertainty=tuple(dict.fromkeys(reasons)),
            )
        )

    return tuple(results)


def _merge_stages(
    candidate_calls: Sequence[MantaAlleleCall], scored_calls: Sequence[MantaAlleleCall]
) -> tuple[MantaAlleleCall, ...]:
    grouped: dict[str, list[MantaAlleleCall]] = defaultdict(list)
    for item in (*candidate_calls, *scored_calls):
        grouped[item.call.call_id].append(item)

    merged: list[MantaAlleleCall] = []
    for call_id in sorted(grouped):
        items = grouped[call_id]
        first = items[0]
        scored_item = next((item for item in items if item.call.scored), None)
        candidate_emitted = any(item.call.candidate_emitted for item in items)
        scored = any(item.call.scored for item in items)
        pass_nonref = any(item.call.pass_nonref for item in items)
        genotype_presence = (
            scored_item.genotype_presence if scored_item is not None
            else first.genotype_presence
        )
        conflict = any(
            (item.contig, item.kind, item.interval, item.precise, item.reference_verified)
            != (first.contig, first.kind, first.interval, first.precise, first.reference_verified)
            for item in items[1:]
        )
        possible_interval = _envelope(item.possible_interval for item in items)
        uncertainty = tuple(dict.fromkeys(
            reason for item in items for reason in item.uncertainty
        ))
        if conflict:
            uncertainty += ("candidate_scored_record_conflict",)
        merged_call = DeletionCall(call_id, candidate_emitted, scored, pass_nonref)
        merged.append(
            MantaAlleleCall(
                call=merged_call,
                contig=first.contig,
                record_id=first.record_id,
                allele_index=first.allele_index,
                alt=first.alt,
                kind="unknown" if conflict else first.kind,
                interval=None if conflict else first.interval,
                possible_interval=possible_interval,
                precise=False if conflict else first.precise,
                reference_verified=False if conflict else first.reference_verified,
                genotype_presence=genotype_presence,
                uncertainty=uncertainty,
            )
        )
    return tuple(merged)


def _intervals_overlap(first: Interval, second: Interval) -> bool:
    return first[0] < second[1] and second[0] < first[1]


def _validate_truths(truths: Sequence[TruthDeletion]) -> tuple[TruthDeletion, ...]:
    if isinstance(truths, (str, bytes)):
        raise TypeError("truth_deletions must be a sequence of TruthDeletion values")
    normalized = tuple(truths)
    if any(not isinstance(item, TruthDeletion) for item in normalized):
        raise TypeError("each truth deletion must be a TruthDeletion")
    ids: set[str] = set()
    for item in normalized:
        if not isinstance(item.allele_id, str) or not item.allele_id:
            raise ValueError("truth allele IDs must be non-empty strings")
        if item.allele_id in ids:
            raise ValueError("truth allele IDs must be unique")
        ids.add(item.allele_id)
        if not isinstance(item.contig, str) or not item.contig:
            raise ValueError("truth contigs must be non-empty strings")
        try:
            start, end = item.interval
        except (TypeError, ValueError) as error:
            raise ValueError("truth intervals must contain start and end") from error
        if any(not isinstance(value, int) or isinstance(value, bool) for value in (start, end)):
            raise TypeError("truth interval coordinates must be integers")
        if start < 0 or start >= end:
            raise ValueError("truth intervals must satisfy 0 <= start < end")
    return normalized


def build_manta_match_edges(
    truth_deletions: Sequence[TruthDeletion],
    allele_calls: Sequence[MantaAlleleCall],
    *,
    reference_fetch: ReferenceFetch,
    contig_lengths: Mapping[str, int],
    max_normalization_fetch_bases: int = 100_000,
) -> tuple[MatchEdge, ...]:
    """Create exact/possible edges without making a group decision.

    A call gets an exact edge only when both pure deletions have complete
    sequence-equivalent placement sets and share a placement. An unknown,
    imprecise, or incompletely normalized call can get only a possible edge
    when its bounded breakpoint envelope overlaps a truth interval.
    """

    truths = _validate_truths(truth_deletions)
    if not callable(reference_fetch):
        raise TypeError("reference_fetch must be callable")
    if not isinstance(contig_lengths, Mapping):
        raise TypeError("contig_lengths must be a mapping")
    if (not isinstance(max_normalization_fetch_bases, int)
            or isinstance(max_normalization_fetch_bases, bool)
            or not 1 <= max_normalization_fetch_bases <= 1_000_000):
        raise ValueError("max_normalization_fetch_bases must be between 1 and 1,000,000")
    calls = tuple(allele_calls)
    if any(not isinstance(item, MantaAlleleCall) for item in calls):
        raise TypeError("each allele call must be a MantaAlleleCall")
    call_ids = [item.call.call_id for item in calls]
    if len(call_ids) != len(set(call_ids)):
        raise ValueError("call IDs must be unique")

    placement_cache: dict[tuple[str, Interval], tuple[frozenset[Interval], bool]] = {}

    def placements(contig: str, interval: Interval) -> tuple[frozenset[Interval], bool]:
        key = (contig, interval)
        if key not in placement_cache:
            length = contig_lengths.get(contig)
            if not isinstance(length, int) or isinstance(length, bool) or length <= 0:
                placement_cache[key] = (frozenset(), False)
            else:
                result = evaluate_deletion_with_adaptive_reference(
                    reference_fetch,
                    contig,
                    length,
                    interval[0],
                    interval[1],
                    mask_a=None,
                    mask_b=None,
                    gene_intervals=None,
                    tandem_repeat_intervals=None,
                    segmental_duplication_intervals=None,
                    max_fetch_bases=max_normalization_fetch_bases,
                )
                enumeration = result.evaluation.shift_enumeration
                placement_cache[key] = (
                    frozenset(result.genomic_placements),
                    bool(enumeration is not None and enumeration.complete),
                )
        return placement_cache[key]

    edges: list[MatchEdge] = []
    for call in calls:
        if call.kind == "not_deletion":
            continue
        for truth in truths:
            if call.contig != truth.contig:
                continue
            truth_length = truth.interval[1] - truth.interval[0]
            if not MIN_DELETION_LENGTH <= truth_length <= MAX_DELETION_LENGTH:
                continue

            exact = False
            may_be_same = False
            if call.kind == "deletion" and call.precise and call.reference_verified and call.interval:
                call_length = call.interval[1] - call.interval[0]
                if MIN_DELETION_LENGTH <= call_length <= MAX_DELETION_LENGTH:
                    call_placements, call_complete = placements(call.contig, call.interval)
                    truth_placements, truth_complete = placements(truth.contig, truth.interval)
                    shared = call_placements.intersection(truth_placements)
                    if shared and call_complete and truth_complete and call_length == truth_length:
                        exact = True
                    elif shared or not call_complete or not truth_complete:
                        may_be_same = True

            if exact:
                certainty: Literal["exact", "possible"] = "exact"
            else:
                envelope = call.possible_interval or call.interval
                if envelope is not None and _intervals_overlap(envelope, truth.interval):
                    may_be_same = True
                if not may_be_same:
                    continue
                certainty = "possible"
            edges.append(MatchEdge(truth.allele_id, call.call.call_id, certainty))

    return tuple(sorted(edges, key=lambda edge: (edge.truth_allele_id, edge.call_id)))


def adapt_manta_vcf_stages(
    candidate_lines: Optional[Iterable[str]],
    scored_lines: Optional[Iterable[str]],
    truth_deletions: Sequence[TruthDeletion],
    *,
    reference_fetch: ReferenceFetch,
    contig_lengths: Mapping[str, int],
    sample_name: Optional[str] = None,
    max_allele_reference_bases: int = 10_000,
    max_normalization_fetch_bases: int = 100_000,
) -> MantaAdapterResult:
    """Adapt optional candidate/scored VCF streams to CMRG call/edge values.

    ``candidate_lines`` and ``scored_lines`` are complete VCF text streams,
    including their headers. This function does not call
    ``evaluate_deletion_group_bounds`` and cannot pass or bypass its gates.
    """

    if candidate_lines is None and scored_lines is None:
        raise ValueError("at least one Manta VCF stage is required")
    if (not isinstance(max_allele_reference_bases, int)
            or isinstance(max_allele_reference_bases, bool)
            or not 1 <= max_allele_reference_bases <= 100_000):
        raise ValueError("max_allele_reference_bases must be between 1 and 100,000")

    candidate_stage = (
        parse_manta_vcf(candidate_lines, stage="candidate")
        if candidate_lines is not None else None
    )
    scored_stage = (
        parse_manta_vcf(scored_lines, stage="scored", sample_name=sample_name)
        if scored_lines is not None else None
    )
    stage_issues: list[str] = []
    assessed_candidate: list[MantaAlleleCall] = []
    assessed_scored: list[MantaAlleleCall] = []

    for stage, destination in (
        (candidate_stage, assessed_candidate),
        (scored_stage, assessed_scored),
    ):
        if stage is None:
            continue
        stage_issues.extend(stage.issues)
        for record in stage.records:
            destination.extend(
                _assess_record_alleles(
                    record,
                    reference_fetch=reference_fetch,
                    contig_lengths=contig_lengths,
                    max_allele_reference_bases=max_allele_reference_bases,
                )
            )

    merged = _merge_stages(assessed_candidate, assessed_scored)
    edges = build_manta_match_edges(
        truth_deletions,
        merged,
        reference_fetch=reference_fetch,
        contig_lengths=contig_lengths,
        max_normalization_fetch_bases=max_normalization_fetch_bases,
    )
    issues = tuple(dict.fromkeys(
        stage_issues + [
            f"{item.call.call_id}:{reason}"
            for item in merged
            for reason in item.uncertainty
        ]
    ))
    return MantaAdapterResult(merged, edges, issues)
