#!/usr/bin/env python3
"""Strictly verify the retained synthetic Manta run02 VCF outputs.

This checks one fixed synthetic engineering fixture. It does not evaluate
biological performance. The run's FASTA is not retained in the repository, so
the reference is reconstructed from the seed and length in ``truth.json``.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import random
import re
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Mapping, Optional, Sequence, Tuple


RUN_DIR = (
    Path(__file__).resolve().parents[1]
    / "results/manta_synthetic_deletion_positive_control_20261205_run02/job_1656718"
)
DEFAULT_PATHS = {
    "truth": RUN_DIR / "fixture/truth.json",
    "positive_candidate": RUN_DIR / "outputs/positive/candidate/candidateSV.vcf.gz",
    "positive_scored": RUN_DIR / "outputs/positive/scored/diploidSV.vcf.gz",
    "reference_candidate": (
        RUN_DIR / "outputs/reference_control/candidate/candidateSV.vcf.gz"
    ),
    "reference_scored": (
        RUN_DIR / "outputs/reference_control/scored/diploidSV.vcf.gz"
    ),
}

LIMITATIONS = [
    (
        "The original run FASTA is not retained here. The reference is rebuilt with "
        "Python random.Random(seed).choices, so this cannot attest the original FASTA bytes."
    ),
    (
        "This verifies retained VCFs and truth metadata. It does not verify original "
        "SAM/BAM inputs, Manta execution, or backend routing."
    ),
    (
        "The positive and reference-control deletion_pairs fields are metadata assertions; "
        "they and the VCFs do not prove the composition of the input reads."
    ),
    (
        "Historical left_anchor_lengths_bp and SOURCE.txt deletion-pair metadata are "
        "known to be inaccurate and are not used as evidence."
    ),
    (
        "This synthetic engineering check does not establish real-data sensitivity, "
        "specificity, or aligner performance."
    ),
    (
        "The VCF checks cover the fixture's required declarations and fields; "
        "they are not a complete VCF specification validator."
    ),
]

BASES = "ACGT"
MAX_REFERENCE_BP = 10_000_000
CANONICAL_SEQUENCE = re.compile(r"^[ACGT]+$")
VCF_FIXED_COLUMNS = [
    "#CHROM",
    "POS",
    "ID",
    "REF",
    "ALT",
    "QUAL",
    "FILTER",
    "INFO",
]


class VerificationError(ValueError):
    """An input cannot be interpreted without guessing."""


@dataclass(frozen=True)
class VCFRecord:
    line_number: int
    chrom: str
    pos: int
    identifier: str
    ref: str
    alt: str
    qual: str
    filter_value: str
    info: Mapping[str, Optional[str]]
    format_keys: Tuple[str, ...]
    sample_values: Tuple[str, ...]


@dataclass(frozen=True)
class ParsedVCF:
    columns: Tuple[str, ...]
    records: Tuple[VCFRecord, ...]


@dataclass(frozen=True)
class Truth:
    contig: str
    reference: str
    start0: int
    end0: int
    length_bp: int
    vcf_pos: int
    vcf_end: int
    svlen: int
    positive_sample: str
    control_sample: str


def _integer(value: object, field: str, *, minimum: Optional[int] = None) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise VerificationError("truth field %s must be an integer" % field)
    if minimum is not None and value < minimum:
        raise VerificationError("truth field %s must be >= %d" % (field, minimum))
    return value


def _mapping(value: object, field: str) -> Mapping[str, object]:
    if not isinstance(value, dict):
        raise VerificationError("truth field %s must be an object" % field)
    return value


def _name(value: object, field: str) -> str:
    if not isinstance(value, str) or not value or any(c.isspace() for c in value):
        raise VerificationError("truth field %s must be a non-empty name" % field)
    return value


def _unique_json_object(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise VerificationError("truth JSON has duplicate key %s" % key)
        result[key] = value
    return result


def _load_truth(path: Path) -> Truth:
    try:
        document = json.loads(
            path.read_text(encoding="utf-8"), object_pairs_hook=_unique_json_object
        )
    except VerificationError:
        raise
    except (OSError, UnicodeError, ValueError) as error:
        raise VerificationError("cannot read truth JSON: %s" % error)

    document = _mapping(document, "root")
    if document.get("coordinate_system") != "0-based half-open for start0/end0":
        raise VerificationError("truth coordinate_system is missing or unsupported")
    reference_data = _mapping(document.get("reference"), "reference")
    deletion = _mapping(document.get("deletion"), "deletion")
    positive = _mapping(document.get("positive_sample"), "positive_sample")
    control = _mapping(document.get("reference_control"), "reference_control")
    _integer(positive.get("deletion_pairs"), "positive_sample.deletion_pairs", minimum=1)
    control_deletions = _integer(
        control.get("deletion_pairs"), "reference_control.deletion_pairs", minimum=0
    )
    if control_deletions != 0:
        raise VerificationError("truth reference_control.deletion_pairs must be zero")

    contig = _name(reference_data.get("contig"), "reference.contig")
    deletion_contig = _name(deletion.get("contig"), "deletion.contig")
    if deletion_contig != contig:
        raise VerificationError("truth contig names disagree")

    reference_length = _integer(
        reference_data.get("length_bp"), "reference.length_bp", minimum=1
    )
    if reference_length > MAX_REFERENCE_BP:
        raise VerificationError(
            "truth reference length exceeds verifier limit of %d bp" % MAX_REFERENCE_BP
        )
    seed = _integer(reference_data.get("seed"), "reference.seed", minimum=0)
    if seed > (2**64 - 1):
        raise VerificationError("truth reference.seed exceeds verifier limit")

    start0 = _integer(deletion.get("start0"), "deletion.start0", minimum=1)
    end0 = _integer(deletion.get("end0"), "deletion.end0", minimum=1)
    length_bp = _integer(deletion.get("length_bp"), "deletion.length_bp", minimum=1)
    vcf_pos = _integer(
        deletion.get("expected_vcf_pos"), "deletion.expected_vcf_pos", minimum=1
    )
    vcf_end = _integer(
        deletion.get("expected_vcf_end"), "deletion.expected_vcf_end", minimum=1
    )
    svlen = _integer(deletion.get("expected_vcf_svlen"), "deletion.expected_vcf_svlen")

    if end0 <= start0 or end0 > reference_length:
        raise VerificationError("truth deletion interval is outside the reference")
    if length_bp != end0 - start0:
        raise VerificationError("truth deletion length disagrees with start0/end0")
    if vcf_pos != start0 or vcf_end != end0 or svlen != -length_bp:
        raise VerificationError("truth VCF POS/END/SVLEN disagree with deletion interval")
    closed_interval = deletion.get("deleted_interval_1based_closed")
    if (
        not isinstance(closed_interval, list)
        or len(closed_interval) != 2
        or any(type(value) is not int for value in closed_interval)
        or closed_interval != [start0 + 1, end0]
    ):
        raise VerificationError(
            "truth deleted_interval_1based_closed disagrees with start0/end0"
        )

    positive_sample = _name(positive.get("name"), "positive_sample.name")
    control_sample = _name(control.get("name"), "reference_control.name")
    if positive_sample == control_sample:
        raise VerificationError("positive and reference-control sample names must differ")

    reference = "".join(random.Random(seed).choices(BASES, k=reference_length))
    return Truth(
        contig=contig,
        reference=reference,
        start0=start0,
        end0=end0,
        length_bp=length_bp,
        vcf_pos=vcf_pos,
        vcf_end=vcf_end,
        svlen=svlen,
        positive_sample=positive_sample,
        control_sample=control_sample,
    )


def _parse_info(value: str, line_number: int) -> Dict[str, Optional[str]]:
    if value == ".":
        return {}
    result = {}
    for entry in value.split(";"):
        if not entry:
            raise VerificationError("line %d: empty INFO entry" % line_number)
        if "=" in entry:
            key, item = entry.split("=", 1)
            if not key or not item:
                raise VerificationError("line %d: malformed INFO entry" % line_number)
            parsed_value = item
        else:
            key = entry
            parsed_value = None
        if key in result:
            raise VerificationError(
                "line %d: duplicate INFO key %s" % (line_number, key)
            )
        result[key] = parsed_value
    return result


def _parse_positive_integer(value: str, field: str, line_number: int) -> int:
    if not value.isascii() or not value.isdigit():
        raise VerificationError("line %d: malformed %s integer" % (line_number, field))
    try:
        number = int(value)
    except ValueError:
        raise VerificationError("line %d: %s integer is too large" % (line_number, field))
    if number < 1:
        raise VerificationError("line %d: %s must be positive" % (line_number, field))
    return number


def _structured_header(value: str, kind: str) -> Dict[str, str]:
    """Parse the structured declarations used by this fixture's VCF headers."""
    if not value.startswith("<") or not value.endswith(">"):
        raise VerificationError("malformed %s header declaration" % kind)
    body = value[1:-1]
    attributes = {}
    pattern = re.compile(r'([A-Za-z][A-Za-z0-9_]*)=("(?:[^"\\]|\\["\\])*"|[^,<>"\s]+)')
    offset = 0
    while offset < len(body):
        match = pattern.match(body, offset)
        if match is None:
            raise VerificationError("malformed %s header declaration" % kind)
        key, item = match.groups()
        if key in attributes:
            raise VerificationError("duplicate %s header attribute %s" % (kind, key))
        attributes[key] = item
        offset = match.end()
        if offset < len(body):
            if body[offset] != "," or offset + 1 == len(body):
                raise VerificationError("malformed %s header declaration" % kind)
            offset += 1
    if not attributes.get("ID") or attributes["ID"].startswith('"'):
        raise VerificationError("%s header requires an unquoted ID" % kind)
    return attributes


def _check_header_declarations(
    declarations: Mapping[str, Mapping[str, Mapping[str, str]]],
    truth: Truth,
    *,
    scored: bool,
) -> None:
    contigs = declarations["contig"]
    if set(contigs) != {truth.contig}:
        raise VerificationError("contig declarations must identify exactly the truth contig")
    if contigs[truth.contig].get("length") != str(len(truth.reference)):
        raise VerificationError("contig length declaration disagrees with truth reference length")
    required = {
        "SVTYPE": ("1", "String"),
        "SVLEN": (".", "Integer"),
        "END": ("1", "Integer"),
    }
    for identifier, (number, field_type) in required.items():
        declaration = declarations["INFO"].get(identifier)
        if declaration is None:
            raise VerificationError("missing INFO/%s header declaration" % identifier)
        if declaration.get("Number") != number or declaration.get("Type") != field_type:
            raise VerificationError("INFO/%s header has wrong Number or Type" % identifier)
        if not re.fullmatch(r'"(?:[^"\\]|\\["\\])*"', declaration.get("Description", "")):
            raise VerificationError("INFO/%s header requires a quoted Description" % identifier)
    if scored:
        declaration = declarations["FORMAT"].get("GT")
        if declaration is None:
            raise VerificationError("missing FORMAT/GT header declaration")
        if declaration.get("Number") != "1" or declaration.get("Type") != "String":
            raise VerificationError("FORMAT/GT header has wrong Number or Type")
        if not re.fullmatch(r'"(?:[^"\\]|\\["\\])*"', declaration.get("Description", "")):
            raise VerificationError("FORMAT/GT header requires a quoted Description")


def _read_vcf(path: Path, *, sample_name: Optional[str], truth: Truth) -> ParsedVCF:
    expected_columns = VCF_FIXED_COLUMNS[:]
    if sample_name is not None:
        expected_columns.extend(["FORMAT", sample_name])

    fileformat_count = 0
    column_header = None
    saw_record = False
    records = []
    declarations = {"contig": {}, "INFO": {}, "FORMAT": {}}
    try:
        with gzip.open(path, "rt", encoding="utf-8", errors="strict", newline="") as handle:
            for line_number, raw_line in enumerate(handle, start=1):
                line = raw_line.rstrip("\r\n")
                if not line:
                    raise VerificationError("line %d: blank lines are not valid here" % line_number)
                if line.startswith("##"):
                    if column_header is not None or saw_record:
                        raise VerificationError(
                            "line %d: metadata header follows #CHROM/data" % line_number
                        )
                    if line.startswith("##fileformat="):
                        if line_number != 1:
                            raise VerificationError("##fileformat must be the first VCF line")
                        fileformat_count += 1
                        if fileformat_count > 1:
                            raise VerificationError("duplicate ##fileformat header")
                        if line != "##fileformat=VCFv4.1":
                            raise VerificationError("expected ##fileformat=VCFv4.1")
                    elif "=" not in line:
                        raise VerificationError(
                            "line %d: malformed metadata header" % line_number
                        )
                    else:
                        kind, value = line[2:].split("=", 1)
                        if kind in declarations:
                            attributes = _structured_header(value, kind)
                            identifier = attributes["ID"]
                            if identifier in declarations[kind]:
                                raise VerificationError(
                                    "duplicate %s/%s header declaration" % (kind, identifier)
                                )
                            declarations[kind][identifier] = attributes
                    continue
                if line.startswith("#CHROM\t"):
                    if column_header is not None:
                        raise VerificationError("duplicate #CHROM header")
                    columns = line.split("\t")
                    if columns != expected_columns:
                        raise VerificationError(
                            "#CHROM columns do not match expected columns/sample"
                        )
                    column_header = tuple(columns)
                    continue
                if line.startswith("#"):
                    raise VerificationError(
                        "line %d: malformed or misplaced header" % line_number
                    )
                if column_header is None:
                    raise VerificationError("line %d: data appears before #CHROM" % line_number)
                saw_record = True
                fields = line.split("\t")
                if len(fields) != len(expected_columns):
                    raise VerificationError(
                        "line %d: expected %d tab-separated columns, found %d"
                        % (line_number, len(expected_columns), len(fields))
                    )
                chrom, pos_text, identifier, ref, alt, qual, filter_value, info_text = fields[:8]
                if not chrom or any(char.isspace() for char in chrom):
                    raise VerificationError("line %d: malformed CHROM" % line_number)
                pos = _parse_positive_integer(pos_text, "POS", line_number)
                if not CANONICAL_SEQUENCE.fullmatch(ref):
                    raise VerificationError("line %d: REF is not unambiguous A/C/G/T" % line_number)
                if "," in alt:
                    raise VerificationError("line %d: multi-allelic ALT is ambiguous" % line_number)
                if not CANONICAL_SEQUENCE.fullmatch(alt):
                    raise VerificationError(
                        "line %d: ALT is not one unambiguous literal A/C/G/T allele"
                        % line_number
                    )
                if qual != ".":
                    try:
                        parsed_qual = float(qual)
                    except ValueError:
                        raise VerificationError("line %d: malformed QUAL" % line_number)
                    if not math.isfinite(parsed_qual):
                        raise VerificationError("line %d: non-finite QUAL" % line_number)
                if not filter_value:
                    raise VerificationError("line %d: empty FILTER" % line_number)

                info = _parse_info(info_text, line_number)
                format_keys = ()
                sample_values = ()
                if sample_name is not None:
                    format_text = fields[8]
                    sample_text = fields[9]
                    format_keys = tuple(format_text.split(":"))
                    sample_values = tuple(sample_text.split(":"))
                    if (
                        not format_keys
                        or any(not key for key in format_keys)
                        or len(set(format_keys)) != len(format_keys)
                    ):
                        raise VerificationError(
                            "line %d: malformed/duplicate FORMAT key" % line_number
                        )
                    if len(sample_values) != len(format_keys) or any(
                        value == "" for value in sample_values
                    ):
                        raise VerificationError(
                            "line %d: malformed sample FORMAT values" % line_number
                        )

                records.append(
                    VCFRecord(
                        line_number=line_number,
                        chrom=chrom,
                        pos=pos,
                        identifier=identifier,
                        ref=ref,
                        alt=alt,
                        qual=qual,
                        filter_value=filter_value,
                        info=info,
                        format_keys=format_keys,
                        sample_values=sample_values,
                    )
                )
    except VerificationError:
        raise
    except (OSError, EOFError, UnicodeError, zlib.error) as error:
        raise VerificationError("cannot read gzip VCF %s: %s" % (path, error))

    if fileformat_count != 1:
        raise VerificationError("expected exactly one ##fileformat=VCFv4.1 header")
    if column_header is None:
        raise VerificationError("missing #CHROM header")
    _check_header_declarations(declarations, truth, scored=sample_name is not None)
    return ParsedVCF(columns=column_header, records=tuple(records))


def _info_integer(record: VCFRecord, key: str) -> int:
    value = record.info.get(key)
    if value is None or not value or "," in value:
        raise VerificationError(
            "line %d: INFO/%s must be one integer" % (record.line_number, key)
        )
    if value.startswith("-"):
        digits = value[1:]
        if not digits or not digits.isascii() or not digits.isdigit():
            raise VerificationError(
                "line %d: INFO/%s must be one integer" % (record.line_number, key)
            )
    elif not value.isascii() or not value.isdigit():
        raise VerificationError(
            "line %d: INFO/%s must be one integer" % (record.line_number, key)
        )
    try:
        return int(value)
    except ValueError:
        raise VerificationError(
            "line %d: INFO/%s integer is too large" % (record.line_number, key)
        )


def _check_positive_record(record: VCFRecord, truth: Truth, *, scored: bool) -> dict:
    issues = []
    details = {
        "record_count": 1,
        "sequence_equivalent_to_planted_deletion": False,
        "literal_deletion_length_bp": len(record.ref) - len(record.alt),
        "reported_svlen": record.info.get("SVLEN"),
        "reported_end": record.info.get("END"),
        "filter": record.filter_value,
        "genotype": None,
    }

    if record.chrom != truth.contig:
        issues.append("CHROM does not match the planted contig")
    if record.pos != truth.vcf_pos:
        issues.append("POS does not match the stated VCF POS")

    if record.info.get("SVTYPE") != "DEL":
        issues.append("INFO/SVTYPE is not DEL")

    try:
        reported_end = _info_integer(record, "END")
        if reported_end != truth.vcf_end:
            issues.append("INFO/END does not match the stated VCF end")
    except VerificationError as error:
        issues.append(str(error))
    try:
        reported_svlen = _info_integer(record, "SVLEN")
        if reported_svlen != truth.svlen:
            issues.append("INFO/SVLEN does not match the stated deletion length")
    except VerificationError as error:
        issues.append(str(error))

    expected_ref = truth.reference[truth.start0 - 1 : truth.end0]
    expected_alt = truth.reference[truth.start0 - 1 : truth.start0]
    if record.ref != expected_ref:
        issues.append("REF does not equal the reference allele spanning the planted deletion")
    if record.alt != expected_alt:
        issues.append("ALT does not equal the stated literal deletion allele")
    actual_length = len(record.ref) - len(record.alt)
    if actual_length != truth.length_bp:
        issues.append("literal REF/ALT length does not equal the stated deletion length")

    record_start = record.pos - 1
    record_end = record_start + len(record.ref)
    if record_end > len(truth.reference):
        issues.append("REF span extends past the synthetic reference")
    elif truth.reference[record_start:record_end] != record.ref:
        issues.append("REF does not match the reconstructed synthetic reference")
    else:
        called_haplotype = (
            truth.reference[:record_start]
            + record.alt
            + truth.reference[record_end:]
        )
        planted_haplotype = (
            truth.reference[: truth.start0] + truth.reference[truth.end0 :]
        )
        details["sequence_equivalent_to_planted_deletion"] = (
            called_haplotype == planted_haplotype
        )
        if not details["sequence_equivalent_to_planted_deletion"]:
            issues.append("literal allele does not produce the planted alternate haplotype")

    if scored:
        if record.filter_value != "PASS":
            issues.append("scored FILTER is not PASS")
        try:
            gt_index = record.format_keys.index("GT")
        except ValueError:
            gt_index = -1
        if gt_index < 0:
            issues.append("scored FORMAT has no GT")
        else:
            gt = record.sample_values[gt_index]
            details["genotype"] = gt
            if gt != "0/1":
                issues.append("scored GT must be exactly 0/1 for this fixture")

    details["status"] = "FAIL" if issues else "PASS"
    details["issues"] = issues
    return details


def verify_run(
    truth_path: Path = DEFAULT_PATHS["truth"],
    positive_candidate_path: Path = DEFAULT_PATHS["positive_candidate"],
    positive_scored_path: Path = DEFAULT_PATHS["positive_scored"],
    reference_candidate_path: Path = DEFAULT_PATHS["reference_candidate"],
    reference_scored_path: Path = DEFAULT_PATHS["reference_scored"],
) -> dict:
    """Return a strict pass/fail report for all four retained VCF outputs."""
    errors = []
    output_paths = {
        "positive_candidate": (Path(positive_candidate_path), None),
        "positive_scored": (Path(positive_scored_path), "positive_fixture"),
        "reference_candidate": (Path(reference_candidate_path), None),
        "reference_scored": (Path(reference_scored_path), "reference_control"),
    }
    outputs = {}

    try:
        truth = _load_truth(Path(truth_path))
    except VerificationError as error:
        return {
            "status": "FAIL",
            "errors": ["truth: %s" % error],
            "outputs": outputs,
            "limitations": LIMITATIONS,
        }

    # Confirm the sample names in the VCF headers against truth, not constants.
    output_paths["positive_scored"] = (
        output_paths["positive_scored"][0],
        truth.positive_sample,
    )
    output_paths["reference_scored"] = (
        output_paths["reference_scored"][0],
        truth.control_sample,
    )

    parsed = {}
    for name, (path, sample_name) in output_paths.items():
        try:
            parsed[name] = _read_vcf(path, sample_name=sample_name, truth=truth)
        except VerificationError as error:
            errors.append("%s: %s" % (name, error))
            outputs[name] = {"status": "FAIL", "issues": [str(error)]}

    for name in ("positive_candidate", "positive_scored"):
        if name not in parsed:
            continue
        records = parsed[name].records
        if len(records) != 1:
            message = "expected exactly one positive record, found %d" % len(records)
            errors.append("%s: %s" % (name, message))
            outputs[name] = {
                "status": "FAIL",
                "record_count": len(records),
                "issues": [message],
            }
            continue
        details = _check_positive_record(
            records[0], truth, scored=(name == "positive_scored")
        )
        outputs[name] = details
        errors.extend("%s: %s" % (name, issue) for issue in details["issues"])

    for name in ("reference_candidate", "reference_scored"):
        if name not in parsed:
            continue
        record_count = len(parsed[name].records)
        issues = []
        if record_count != 0:
            issues.append(
                "reference-only control must have zero records, found %d" % record_count
            )
        outputs[name] = {
            "status": "FAIL" if issues else "PASS",
            "record_count": record_count,
            "empty_reference_only_output": record_count == 0,
            "issues": issues,
        }
        errors.extend("%s: %s" % (name, issue) for issue in issues)

    return {
        "status": "FAIL" if errors else "PASS",
        "errors": errors,
        "outputs": outputs,
        "reference_reconstructed_from_truth_seed": True,
        "limitations": LIMITATIONS,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--truth", type=Path, default=DEFAULT_PATHS["truth"])
    parser.add_argument(
        "--positive-candidate", type=Path, default=DEFAULT_PATHS["positive_candidate"]
    )
    parser.add_argument(
        "--positive-scored", type=Path, default=DEFAULT_PATHS["positive_scored"]
    )
    parser.add_argument(
        "--reference-candidate", type=Path, default=DEFAULT_PATHS["reference_candidate"]
    )
    parser.add_argument(
        "--reference-scored", type=Path, default=DEFAULT_PATHS["reference_scored"]
    )
    args = parser.parse_args(argv)
    report = verify_run(
        truth_path=args.truth,
        positive_candidate_path=args.positive_candidate,
        positive_scored_path=args.positive_scored,
        reference_candidate_path=args.reference_candidate,
        reference_scored_path=args.reference_scored,
    )
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
