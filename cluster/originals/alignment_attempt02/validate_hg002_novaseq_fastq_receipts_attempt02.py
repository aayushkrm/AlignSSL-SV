#!/usr/bin/env python3
"""Verify publisher receipts, file hashes, gzip streams, and paired FASTQ order."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import google_crc32c

EXPECTED = {
    "R1": {
        "name": "HG002.novaseq.pcr-free.30x.R1.fastq.gz",
        "generation": "1607665347333933",
        "size_bytes": 25_664_092_287,
        "crc32c_base64": "3gIEMg==",
    },
    "R2": {
        "name": "HG002.novaseq.pcr-free.30x.R2.fastq.gz",
        "generation": "1607665347352230",
        "size_bytes": 26_634_286_830,
        "crc32c_base64": "FjVYMA==",
    },
}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def write_report(path: Path, report: dict) -> None:
    tmp = path.with_name(path.name + ".part")
    with tmp.open("x", encoding="utf-8") as out:
        json.dump(report, out, indent=2, sort_keys=True)
        out.write("\n")
    os.replace(tmp, path)


def validate_one(root: Path, mate: str) -> dict:
    expected = EXPECTED[mate]
    fastq = root / expected["name"]
    receipt_path = root / (expected["name"] + ".receipt.json")
    if (root / (expected["name"] + ".part")).exists():
        raise ValueError(f"partial FASTQ exists: {root / (expected['name'] + '.part')}")
    for path in (fastq, receipt_path):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"expected regular file is missing: {path}")
    if fastq.stat().st_size != expected["size_bytes"]:
        raise ValueError(f"{mate} FASTQ size differs from publisher metadata")

    with receipt_path.open(encoding="utf-8") as source:
        receipt = json.load(source)
    required = {
        "generation": expected["generation"],
        "size_bytes": expected["size_bytes"],
        "crc32c_base64": expected["crc32c_base64"],
        "crc32c_source": "publisher HEAD receipt",
    }
    for key, value in required.items():
        if receipt.get(key) != value:
            raise ValueError(f"{mate} receipt {key} mismatch")
    declared_sha = receipt.get("sha256")
    if not isinstance(declared_sha, str) or not SHA256_RE.fullmatch(declared_sha):
        raise ValueError(f"{mate} receipt has an invalid SHA256")

    sha = hashlib.sha256()
    crc = google_crc32c.Checksum()
    with fastq.open("rb") as source:
        while chunk := source.read(8 * 1024 * 1024):
            sha.update(chunk)
            crc.update(chunk)
    actual_sha = sha.hexdigest()
    actual_crc = base64.b64encode(crc.digest()).decode("ascii")
    if actual_sha != declared_sha:
        raise ValueError(f"{mate} file SHA256 differs from its receipt")
    if actual_crc != expected["crc32c_base64"]:
        raise ValueError(f"{mate} file CRC32C differs from the publisher pin")
    return {
        "mate": mate,
        "path": str(fastq),
        "receipt_path": str(receipt_path),
        "generation": expected["generation"],
        "size_bytes": expected["size_bytes"],
        "crc32c_base64": actual_crc,
        "sha256": actual_sha,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fastq-dir", required=True, type=Path)
    parser.add_argument("--pair-checker", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.with_name(args.output.name + ".part").exists():
        raise SystemExit(f"refusing to overwrite validation receipt: {args.output}")

    report = {
        "schema_version": 2,
        "status": "STARTED",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "fastq_dir": str(args.fastq_dir),
        "crc32c_source": "versioned Google Cloud Storage object metadata",
        "files": [],
    }
    try:
        report["files"] = [validate_one(args.fastq_dir, mate) for mate in ("R1", "R2")]
        pair = subprocess.run(
            [str(args.pair_checker),
             str(args.fastq_dir / EXPECTED["R1"]["name"]),
             str(args.fastq_dir / EXPECTED["R2"]["name"])],
            check=True,
            capture_output=True,
            text=True,
        )
        report["paired_fastq"] = {
            key: value for line in pair.stdout.splitlines()
            for key, value in [line.split("\t", 1)]
        }
        if report["paired_fastq"].get("pair_name_order") != "PASS":
            raise ValueError("pair checker did not confirm read-name order")
        report["status"] = "PASS"
        write_report(args.output, report)
        print(json.dumps(report, sort_keys=True))
        return 0
    except Exception as exc:
        report["status"] = "FAIL"
        report["error"] = f"{type(exc).__name__}: {exc}"
        write_report(args.output, report)
        print(report["error"], file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
