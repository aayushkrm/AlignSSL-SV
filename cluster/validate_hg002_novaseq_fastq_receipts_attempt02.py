#!/usr/bin/env python3
"""Verify publisher receipts, file bytes, gzip streams, and all paired FASTQ names."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import google_crc32c
except ImportError:  # The cluster environment supplies this pinned runtime package.
    google_crc32c = None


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
COPY_CHUNK_BYTES = 8 * 1024 * 1024


def write_report(path: Path, report: dict) -> None:
    if not path.parent.is_dir():
        raise ValueError(f"report directory does not exist: {path.parent}")
    tmp = path.with_name(path.name + ".part")
    with tmp.open("x", encoding="utf-8") as out:
        json.dump(report, out, indent=2, sort_keys=True)
        out.write("\n")
    os.replace(tmp, path)


def stat_identity(path: Path) -> dict:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"input is not a regular file: {path}")
    return {
        "device": info.st_dev,
        "inode": info.st_ino,
        "size_bytes": info.st_size,
        "mtime_ns": info.st_mtime_ns,
        "ctime_ns": info.st_ctime_ns,
    }


def copy_snapshot_file(source: Path, target: Path) -> dict:
    if source.is_symlink():
        raise ValueError(f"input must not be a symlink: {source}")
    before = stat_identity(source)
    digest = hashlib.sha256()
    with source.open("rb") as src, target.open("xb") as dst:
        while chunk := src.read(COPY_CHUNK_BYTES):
            dst.write(chunk)
            digest.update(chunk)
        dst.flush()
        os.fsync(dst.fileno())
    after = stat_identity(source)
    if before != after:
        raise ValueError(f"input changed while snapshot was copied: {source}")
    os.chmod(target, 0o444)
    return {
        "source_path": str(source),
        "source_stat": before,
        "snapshot_path": str(target),
        "sha256": digest.hexdigest(),
    }


def create_input_snapshot(source_dir: Path, snapshot_dir: Path) -> dict:
    if source_dir.is_symlink() or not source_dir.is_dir():
        raise ValueError(f"FASTQ source directory is missing or is a symlink: {source_dir}")
    if snapshot_dir.exists() or snapshot_dir.is_symlink():
        raise ValueError(f"snapshot path already exists: {snapshot_dir}")
    if not snapshot_dir.parent.is_dir():
        raise ValueError(f"snapshot parent directory does not exist: {snapshot_dir.parent}")
    snapshot_dir.mkdir(mode=0o700)

    copied = {}
    for mate in ("R1", "R2"):
        expected = EXPECTED[mate]
        fastq = source_dir / expected["name"]
        receipt = source_dir / (expected["name"] + ".receipt.json")
        part_path = source_dir / (expected["name"] + ".part")
        if part_path.exists() or part_path.is_symlink():
            raise ValueError(f"partial FASTQ exists: {part_path}")
        copied[mate] = {
            "fastq": copy_snapshot_file(fastq, snapshot_dir / fastq.name),
            "receipt": copy_snapshot_file(receipt, snapshot_dir / receipt.name),
        }

    os.chmod(snapshot_dir, 0o555)
    return {
        "source_dir": str(source_dir),
        "snapshot_dir": str(snapshot_dir),
        "file_mode": "0444",
        "directory_mode": "0555",
        "files": copied,
    }


def validate_one(root: Path, mate: str) -> dict:
    if google_crc32c is None:
        raise RuntimeError("google-crc32c is required in the workflow Python environment")
    expected = EXPECTED[mate]
    fastq = root / expected["name"]
    receipt_path = root / (expected["name"] + ".receipt.json")
    part_path = root / (expected["name"] + ".part")

    if part_path.exists():
        raise ValueError(f"partial FASTQ exists: {part_path}")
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


def check_paired_fastq(pair_checker: Path, root: Path) -> dict:
    if pair_checker.is_symlink() or not pair_checker.is_file() or not os.access(pair_checker, os.X_OK):
        raise ValueError(f"pair checker is not an executable regular file: {pair_checker}")
    r1 = root / EXPECTED["R1"]["name"]
    r2 = root / EXPECTED["R2"]["name"]
    result = subprocess.run(
        [str(pair_checker), str(r1), str(r2)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip().replace("\n", " ")[:2000]
        raise ValueError(
            f"pair checker failed with exit {result.returncode}: {detail or 'no diagnostic'}"
        )

    values: dict[str, str] = {}
    for line in result.stdout.splitlines():
        fields = line.split("\t", 1)
        if len(fields) != 2 or not fields[0] or fields[0] in values:
            raise ValueError("pair checker output has an invalid or duplicate field")
        values[fields[0]] = fields[1]
    required = {
        "paired_records",
        "r1_read_length_min",
        "r1_read_length_max",
        "r2_read_length_min",
        "r2_read_length_max",
        "pair_name_order",
        "gzip_streams",
    }
    if set(values) != required:
        raise ValueError("pair checker output fields do not match the workflow contract")
    try:
        parsed = {
            key: int(values[key])
            for key in (
                "paired_records",
                "r1_read_length_min",
                "r1_read_length_max",
                "r2_read_length_min",
                "r2_read_length_max",
            )
        }
    except ValueError as exc:
        raise ValueError("pair checker returned a non-integer count or read length") from exc
    if parsed["paired_records"] <= 0:
        raise ValueError("pair checker found no read pairs")
    if any(parsed[key] <= 0 for key in required if key.endswith("_length_min") or key.endswith("_length_max")):
        raise ValueError("pair checker returned a non-positive read length")
    if any(
        parsed[f"r{mate}_read_length_min"] > parsed[f"r{mate}_read_length_max"]
        for mate in (1, 2)
    ):
        raise ValueError("pair checker returned an invalid read-length range")
    if values["pair_name_order"] != "PASS" or values["gzip_streams"] != "PASS":
        raise ValueError("pair checker did not pass name order and gzip integrity")
    return {**parsed, "pair_name_order": "PASS", "gzip_streams": "PASS"}


def verify_snapshot_checksum_manifest(report_path: Path, checksum_path: Path) -> int:
    for path in (report_path, checksum_path):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"snapshot verification file is missing or is a symlink: {path}")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report.get("schema_version") != 4 or report.get("status") != "PASS":
        raise ValueError("input receipt report is not a successful snapshot validation")

    snapshot_files = report.get("snapshot", {}).get("files", {})
    validated_files = {item.get("mate"): item for item in report.get("files", [])}
    expected: dict[str, str] = {}
    for mate in ("R1", "R2"):
        copied = snapshot_files.get(mate)
        validated = validated_files.get(mate)
        if not isinstance(copied, dict) or not isinstance(validated, dict):
            raise ValueError(f"snapshot report is missing {mate} receipt data")
        for kind in ("fastq", "receipt"):
            entry = copied.get(kind)
            if not isinstance(entry, dict):
                raise ValueError(f"snapshot report is missing {mate} {kind} identity")
            name = Path(entry.get("snapshot_path", "")).name
            digest = entry.get("sha256")
            if not name or not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
                raise ValueError(f"snapshot report has invalid {mate} {kind} identity")
            if name in expected:
                raise ValueError(f"snapshot report has duplicate file name: {name}")
            expected[name] = digest
            if kind == "fastq" and validated.get("sha256") != digest:
                raise ValueError(f"{mate} validator SHA256 differs from copied snapshot SHA256")

    observed: dict[str, str] = {}
    for number, line in enumerate(checksum_path.read_text(encoding="utf-8").splitlines(), 1):
        fields = line.split(maxsplit=1)
        if len(fields) != 2 or not SHA256_RE.fullmatch(fields[0]):
            raise ValueError(f"invalid snapshot checksum at line {number}")
        name = fields[1].removeprefix("*")
        if Path(name).name != name or name in observed:
            raise ValueError(f"invalid or duplicate snapshot filename at line {number}")
        observed[name] = fields[0]
    if observed != expected:
        raise ValueError("snapshot checksum manifest differs from validator receipt SHA256 values")
    return len(expected)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-snapshot-manifest", action="store_true")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--fastq-dir", type=Path)
    parser.add_argument("--snapshot-dir", type=Path)
    parser.add_argument("--pair-checker", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    if args.verify_snapshot_manifest:
        if args.report is None or args.manifest is None:
            parser.error("--verify-snapshot-manifest requires --report and --manifest")
        count = verify_snapshot_checksum_manifest(args.report, args.manifest)
        print(f"snapshot checksum receipt PASS: {count} files")
        return 0
    if any(value is None for value in (args.fastq_dir, args.snapshot_dir, args.pair_checker, args.output)):
        parser.error("validation requires --fastq-dir, --snapshot-dir, --pair-checker, and --output")
    if not args.fastq_dir.is_dir():
        raise SystemExit(f"FASTQ directory does not exist: {args.fastq_dir}")
    if not args.output.parent.is_dir():
        raise SystemExit(f"output directory does not exist: {args.output.parent}")
    if args.output.exists() or args.output.with_name(args.output.name + ".part").exists():
        raise SystemExit(f"refusing to overwrite validation receipt: {args.output}")

    report = {
        "schema_version": 4,
        "status": "STARTED",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_fastq_dir": str(args.fastq_dir),
        "fastq_dir": str(args.snapshot_dir),
        "crc32c_source": "versioned Google Cloud Storage object metadata",
        "pair_checker_path": str(args.pair_checker),
        "files": [],
    }
    try:
        if google_crc32c is None:
            raise RuntimeError("google-crc32c is required in the workflow Python environment")
        report["snapshot"] = create_input_snapshot(args.fastq_dir, args.snapshot_dir)
        report["files"] = [validate_one(args.snapshot_dir, mate) for mate in ("R1", "R2")]
        report["paired_fastq"] = check_paired_fastq(args.pair_checker, args.snapshot_dir)
        for item in report["files"]:
            item["gzip_integrity"] = "PASS"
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
