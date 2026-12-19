#!/usr/bin/env python3
"""Audit the frozen GIAB v3.6 GRCh38 BED tracks against a pinned FAI.

This script only audits source tracks. It does not read or score variants.
It uses Python's standard library and refuses to replace existing reports.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_FAI_SHA256 = "502a1b8fb73ccd53285c28a0f12df90c818b4fe3de1e862ef47c593ef1a0a4b4"
EXPECTED_MD5_MANIFEST_SHA256 = "f317a526a5c0e58dacd39f14a8b6f7f3001f33aa87a2d4a302a0960f1a02950d"
RELEASE_SCOPE = [*(f"chr{i}" for i in range(1, 23)), "chrX", "chrY"]
TRACKS = {
    "tandem_repeats": {
        "filename": "GRCh38_AllTandemRepeats.bed.gz",
        "release_path": "LowComplexity/GRCh38_AllTandemRepeats.bed.gz",
        "publisher_md5": "d27d2b4e43e46a724da4934333cf0367",
    },
    "segmental_duplications": {
        "filename": "GRCh38_segdups.bed.gz",
        "release_path": "SegmentalDuplications/GRCh38_segdups.bed.gz",
        "publisher_md5": "72ec3f7db18ef9318c64b1df271703fe",
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def decompressed_hashes(path: Path) -> dict[str, str]:
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    with gzip.open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            md5.update(chunk)
            sha256.update(chunk)
    return {"md5": md5.hexdigest(), "sha256": sha256.hexdigest()}


def load_fai(path: Path) -> tuple[dict[str, int], list[str]]:
    lengths: dict[str, int] = {}
    names: list[str] = []
    errors: list[str] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            fields = line.rstrip("\r\n").split("\t")
            if len(fields) < 5:
                errors.append(f"FAI line {line_number}: expected at least 5 tab fields")
                continue
            name = fields[0]
            try:
                length = int(fields[1])
            except ValueError:
                errors.append(f"FAI line {line_number}: invalid sequence length")
                continue
            if not name or length <= 0 or name in lengths:
                errors.append(f"FAI line {line_number}: empty name, nonpositive length, or duplicate name")
                continue
            names.append(name)
            lengths[name] = length
    if not lengths:
        errors.append("FAI has no valid contigs")
    return lengths, errors


def parse_manifest(path: Path) -> tuple[dict[str, str], list[str]]:
    entries: dict[str, str] = {}
    errors: list[str] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            fields = line.split()
            if not fields:
                continue
            if len(fields) != 2 or not re.fullmatch(r"[0-9a-fA-F]{32}", fields[0]):
                errors.append(f"manifest line {line_number}: malformed checksum row")
                continue
            entries[fields[1].lstrip("./")] = fields[0].lower()
    return entries, errors


def scan_track(
    path: Path,
    fai_lengths: dict[str, int],
    fai_order: dict[str, int],
    manifest_entries: dict[str, str],
    manifest_errors: list[str],
    manifest_sha_ok: bool,
) -> dict[str, Any]:
    spec = next(value for value in TRACKS.values() if value["filename"] == path.name)
    expected_md5 = spec["publisher_md5"]
    manifest_md5 = manifest_entries.get(spec["release_path"])
    compressed_md5 = md5_file(path)
    compressed_sha = sha256_file(path)
    row_counts: Counter[str] = Counter()
    parsed_counts: Counter[str] = Counter()
    field_counts: Counter[int] = Counter()
    errors: Counter[str] = Counter()
    examples: list[str] = []
    header_lines = 0
    rows_seen = 0
    records_parsed = 0
    sort_violations = 0
    previous_key: tuple[int, int, int] | None = None
    gzip_parse_ok = True

    try:
        with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
            for line_number, line in enumerate(stream, 1):
                text = line.rstrip("\r\n")
                if not text or text.startswith(("#", "track ", "browser ")):
                    header_lines += 1
                    continue
                fields = text.split("\t")
                if len(fields) >= 3 and fields[1].lower() == "start" and fields[2].lower() == "end":
                    header_lines += 1
                    continue
                rows_seen += 1
                field_counts[len(fields)] += 1
                if fields:
                    row_counts[fields[0]] += 1
                if len(fields) < 3:
                    errors["fewer_than_three_columns"] += 1
                    if len(examples) < 20:
                        examples.append(f"line {line_number}: fewer than 3 tab-separated fields")
                    continue
                chrom = fields[0]
                try:
                    start = int(fields[1])
                    end = int(fields[2])
                except ValueError:
                    errors["noninteger_coordinates"] += 1
                    if len(examples) < 20:
                        examples.append(f"line {line_number}: noninteger coordinates")
                    continue
                if chrom not in fai_lengths:
                    errors["contig_absent_from_fai"] += 1
                    if len(examples) < 20:
                        examples.append(f"line {line_number}: contig {chrom!r} absent from FAI")
                    continue
                if start < 0:
                    errors["negative_start"] += 1
                    if len(examples) < 20:
                        examples.append(f"line {line_number}: start {start} is negative")
                    continue
                if end <= start:
                    errors["nonpositive_interval"] += 1
                    if len(examples) < 20:
                        examples.append(f"line {line_number}: end {end} is not greater than start {start}")
                    continue
                if end > fai_lengths[chrom]:
                    errors["end_beyond_contig_length"] += 1
                    if len(examples) < 20:
                        examples.append(
                            f"line {line_number}: end {end} exceeds {chrom} length {fai_lengths[chrom]}"
                        )
                    continue
                records_parsed += 1
                parsed_counts[chrom] += 1
                key = (fai_order[chrom], start, end)
                if previous_key is not None and key < previous_key:
                    sort_violations += 1
                previous_key = key
    except (OSError, EOFError, UnicodeError) as exc:
        gzip_parse_ok = False
        errors["gzip_or_text_decode_error"] += 1
        examples.append(f"stream read failed: {type(exc).__name__}: {exc}")

    try:
        decompressed = decompressed_hashes(path)
    except (OSError, EOFError) as exc:
        decompressed = {"md5": None, "sha256": None}
        gzip_parse_ok = False
        errors["gzip_hash_read_error"] += 1
        examples.append(f"decompressed hash failed: {type(exc).__name__}: {exc}")

    publisher_checksum_matches = (
        manifest_md5 == expected_md5 == compressed_md5
        and not manifest_errors
        and manifest_sha_ok
    )
    structurally_complete = gzip_parse_ok and not errors and rows_seen == records_parsed
    artifact_verified = publisher_checksum_matches and structurally_complete
    contig_status: dict[str, str] = {}
    for chrom in fai_lengths:
        if parsed_counts[chrom] > 0:
            contig_status[chrom] = "present_with_records"
        elif row_counts[chrom] > 0:
            contig_status[chrom] = "present_but_records_invalid"
        elif chrom in RELEASE_SCOPE and artifact_verified:
            contig_status[chrom] = "proven_empty_within_release_scope"
        elif chrom in RELEASE_SCOPE:
            contig_status[chrom] = "no_rows_unverified"
        else:
            contig_status[chrom] = "absent_from_release_scope"

    return {
        "release_path": spec["release_path"],
        "filename": path.name,
        "bytes": path.stat().st_size,
        "compressed_md5": compressed_md5,
        "publisher_md5_expected": expected_md5,
        "publisher_md5_manifest": manifest_md5,
        "publisher_checksum_matches_compressed_bytes": publisher_checksum_matches,
        "compressed_sha256": compressed_sha,
        "decompressed_md5": decompressed["md5"],
        "decompressed_sha256": decompressed["sha256"],
        "gzip_full_read_and_crc_ok": gzip_parse_ok,
        "header_or_blank_lines": header_lines,
        "rows_seen": rows_seen,
        "records_parsed_and_in_bounds": records_parsed,
        "column_count_distribution": {str(k): v for k, v in sorted(field_counts.items())},
        "invalid_or_unjoined_rows": dict(sorted(errors.items())),
        "invalid_or_unjoined_examples": examples,
        "track_contigs": sorted(row_counts, key=lambda c: (fai_order.get(c, 10**9), c)),
        "track_contigs_absent_from_fai": sorted(c for c in row_counts if c not in fai_lengths),
        "track_contigs_outside_documented_scope": sorted(c for c in row_counts if c not in RELEASE_SCOPE),
        "coordinate_sort_order_violations": sort_violations,
        "artifact_verified_as_complete_for_empty_contig_inference": artifact_verified,
        "per_fai_contig_status": contig_status,
    }


def write_exclusive(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as stream:
        stream.write(content)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root.resolve()
    inputs = root / "inputs"
    reference = root / "reference" / "GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.fai"
    manifest = root / "provenance" / "GRCh38-genome-stratifications-md5s.txt"
    out_json = root / "audit" / "audit.json"
    out_tsv = root / "audit" / "contig_join.tsv"

    if out_json.exists() or out_tsv.exists():
        parser.error("audit outputs already exist; use a new results directory to preserve prior results")
    missing = [str(p) for p in (reference, manifest, *(inputs / spec["filename"] for spec in TRACKS.values())) if not p.is_file()]
    if missing:
        parser.error("missing required inputs: " + ", ".join(missing))

    fai_sha = sha256_file(reference)
    manifest_sha = sha256_file(manifest)
    fai_lengths, fai_errors = load_fai(reference)
    fai_order = {name: i for i, name in enumerate(fai_lengths)}
    manifest_entries, manifest_errors = parse_manifest(manifest)
    fai_sha_ok = fai_sha == EXPECTED_FAI_SHA256
    manifest_sha_ok = manifest_sha == EXPECTED_MD5_MANIFEST_SHA256

    tracks = {
        key: scan_track(
            inputs / spec["filename"], fai_lengths, fai_order,
            manifest_entries, manifest_errors, manifest_sha_ok,
        )
        for key, spec in TRACKS.items()
    }
    checks = {
        "fai_sha256_matches_pinned_reference": fai_sha_ok,
        "fai_parses_without_errors": not fai_errors,
        "publisher_manifest_sha256_matches_pin": manifest_sha_ok,
        "publisher_manifest_parses_without_errors": not manifest_errors,
        "all_track_checksums_match_publisher_manifest": all(
            item["publisher_checksum_matches_compressed_bytes"] for item in tracks.values()
        ),
        "all_track_rows_parse_and_join_within_bounds": all(
            item["gzip_full_read_and_crc_ok"]
            and item["records_parsed_and_in_bounds"] == item["rows_seen"]
            and not item["invalid_or_unjoined_rows"]
            for item in tracks.values()
        ),
    }
    passed = all(checks.values())
    report: dict[str, Any] = {
        "schema_version": 1,
        "audit_status": "PASS" if passed else "FAIL",
        "scope": "source BED integrity, parsing, coordinate bounds, and exact contig-name join only; no variants read or scored",
        "release": "GIAB genome stratifications v3.6; GRCh38@all",
        "release_directory_url": "https://ftp-trace.ncbi.nlm.nih.gov/ReferenceSamples/giab/release/genome-stratifications/v3.6/GRCh38@all/",
        "publisher_checksum_manifest": {
            "path": str(manifest.relative_to(root)),
            "sha256": manifest_sha,
            "expected_sha256": EXPECTED_MD5_MANIFEST_SHA256,
            "sha256_matches_pin": manifest_sha_ok,
            "parse_errors": manifest_errors,
        },
        "reference": {
            "name": "NCBI GRCh38 no-alt analysis set",
            "assembly_accession": "GCA_000001405.15",
            "source_fasta_url": "https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz",
            "fai_path": str(reference.relative_to(root)),
            "fai_sha256": fai_sha,
            "expected_fai_sha256": EXPECTED_FAI_SHA256,
            "fai_sha256_matches_pin": fai_sha_ok,
            "fai_contig_count": len(fai_lengths),
            "fai_parse_errors": fai_errors,
        },
        "coordinate_convention": "BED start/end interpreted as 0-based, half-open; no liftover or coordinate conversion was applied",
        "documented_release_scope": RELEASE_SCOPE,
        "track_absence_policy": {
            "proven_empty": "A FAI contig in the documented chr1-chr22/chrX/chrY release scope with zero rows, only when the full compressed artifact matches the pinned publisher checksum and parses to EOF without errors.",
            "absent_from_release_scope": "A FAI contig outside that documented scope. It is not treated as empty, even when the BED has no rows for it.",
            "join_failure": "Any BED contig name absent from the pinned FAI is reported as an error; no chr-prefix aliasing is applied.",
        },
        "checks": checks,
        "tracks": tracks,
    }

    tsv_lines = ["track\tcontig\treference_length\trows\tvalid_records\tstatus"]
    for key, item in tracks.items():
        spec = TRACKS[key]
        counts = Counter()
        parsed = Counter()
        # Per-contig counts are reconstructed from the verified BED stream.
        with gzip.open(inputs / spec["filename"], "rt", encoding="utf-8", newline="") as stream:
            for line in stream:
                fields = line.rstrip("\r\n").split("\t")
                if len(fields) < 3 or fields[0].startswith(("#", "track ", "browser ")):
                    continue
                chrom = fields[0]
                counts[chrom] += 1
                try:
                    start, end = int(fields[1]), int(fields[2])
                except ValueError:
                    continue
                if chrom in fai_lengths and 0 <= start < end <= fai_lengths[chrom]:
                    parsed[chrom] += 1
        for chrom, length in fai_lengths.items():
            tsv_lines.append(
                f"{key}\t{chrom}\t{length}\t{counts[chrom]}\t{parsed[chrom]}\t{item['per_fai_contig_status'][chrom]}"
            )
        for chrom in sorted(c for c in counts if c not in fai_lengths):
            tsv_lines.append(f"{key}\t{chrom}\tNA\t{counts[chrom]}\t0\tabsent_from_fai")

    write_exclusive(out_json, json.dumps(report, indent=2, sort_keys=True) + "\n")
    write_exclusive(out_tsv, "\n".join(tsv_lines) + "\n")
    print(json.dumps({"audit_status": report["audit_status"], "checks": checks, "outputs": [str(out_json), str(out_tsv)]}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
