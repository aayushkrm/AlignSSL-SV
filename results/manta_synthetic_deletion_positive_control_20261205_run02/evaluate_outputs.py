#!/usr/bin/env python3
"""Compare Manta VCFs with the synthetic deletion truth, without scoring biology."""

from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path


def read_vcf(path: Path, truth: dict) -> dict:
    records: list[dict] = []
    sample_column_count = 0
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("##"):
                continue
            if line.startswith("#CHROM"):
                sample_column_count = max(0, len(line.rstrip("\n").split("\t")) - 9)
                continue
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            info = {}
            for entry in fields[7].split(";"):
                if "=" in entry:
                    key, value = entry.split("=", 1)
                    info[key] = value
                elif entry:
                    info[entry] = True
            try:
                pos = int(fields[1])
            except (ValueError, IndexError):
                continue
            try:
                end = int(info["END"])
            except (ValueError, KeyError):
                end = None
            svtype = str(info.get("SVTYPE", ""))
            alts = fields[4].split(",")
            is_deletion = svtype == "DEL" or any(alt.startswith("<DEL") for alt in alts)
            exact = (
                is_deletion
                and fields[0] == truth["deletion"]["contig"]
                and pos == truth["deletion"]["expected_vcf_pos"]
                and end == truth["deletion"]["expected_vcf_end"]
            )
            records.append(
                {
                    "chrom": fields[0],
                    "pos": pos,
                    "id": fields[2],
                    "ref": fields[3],
                    "alt": fields[4],
                    "qual": fields[5],
                    "filter": fields[6],
                    "svtype": svtype,
                    "end": end,
                    "svlen": info.get("SVLEN"),
                    "exact_ground_truth_deletion": exact,
                    "format": fields[8] if len(fields) > 8 else None,
                    "sample_fields": fields[9:] if len(fields) > 9 else [],
                }
            )
    deletions = [record for record in records if record["svtype"] == "DEL"]
    exact_records = [record for record in records if record["exact_ground_truth_deletion"]]
    return {
        "path": str(path),
        "sample_column_count": sample_column_count,
        "total_records": len(records),
        "deletion_records": len(deletions),
        "exact_ground_truth_deletion_emitted": bool(exact_records),
        "exact_ground_truth_records": exact_records,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--truth", required=True, type=Path)
    parser.add_argument("--positive-candidate", required=True, type=Path)
    parser.add_argument("--positive-scored", required=True, type=Path)
    parser.add_argument("--reference-candidate", required=True, type=Path)
    parser.add_argument("--reference-scored", required=True, type=Path)
    parser.add_argument("--json", required=True, type=Path)
    parser.add_argument("--tsv", required=True, type=Path)
    args = parser.parse_args()

    truth = json.loads(args.truth.read_text(encoding="utf-8"))
    outputs = {
        "positive_candidate": read_vcf(args.positive_candidate, truth),
        "positive_scored": read_vcf(args.positive_scored, truth),
        "reference_candidate": read_vcf(args.reference_candidate, truth),
        "reference_scored": read_vcf(args.reference_scored, truth),
    }
    positive_emitted = (
        outputs["positive_candidate"]["exact_ground_truth_deletion_emitted"]
        or outputs["positive_scored"]["exact_ground_truth_deletion_emitted"]
    )
    control_clear = not (
        outputs["reference_candidate"]["exact_ground_truth_deletion_emitted"]
        or outputs["reference_scored"]["exact_ground_truth_deletion_emitted"]
    )
    result = {
        "purpose": "synthetic_engineering_positive_control_only",
        "scientific_claims": "none",
        "positive_deletion_emitted_in_candidate_or_scored": positive_emitted,
        "reference_control_has_no_exact_deletion": control_clear,
        "overall_control_pass": positive_emitted and control_clear,
        "outputs": outputs,
    }
    args.json.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    with args.tsv.open("w", encoding="utf-8") as handle:
        handle.write("output\ttotal_records\tdeletion_records\texact_truth_emitted\n")
        for name, output in outputs.items():
            handle.write(
                f"{name}\t{output['total_records']}\t{output['deletion_records']}\t"
                f"{str(output['exact_ground_truth_deletion_emitted']).lower()}\n"
            )
    print(json.dumps({key: value for key, value in result.items() if key != "outputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
