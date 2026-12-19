#!/usr/bin/env python3
"""Verify staged HG002 FASTQ receipts and make a paired prefix sample."""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import os
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO


EXPECTED = {
    "R1": {
        "name": "HG002.novaseq.pcr-free.30x.R1.fastq.gz",
        "generation": "1607665347333933",
        "size_bytes": 25_664_092_287,
        "crc32c_base64": "3gIEMg==",
        "sha256": "b8d5cadbc01371cd808c455d4edfdb99ecdede117c5c466532cee02762af7c1a",
    },
    "R2": {
        "name": "HG002.novaseq.pcr-free.30x.R2.fastq.gz",
        "generation": "1607665347352230",
        "size_bytes": 26_634_286_830,
        "crc32c_base64": "FjVYMA==",
        "sha256": "3c9775cd614a59fffbe20e6d2aa454fa0a70e2ee14574cfe3cdafe79eec9da66",
    },
}
RECEIPT_FIELDS = {"generation", "size_bytes", "crc32c_base64", "sha256", "crc32c_source"}
CHUNK_BYTES = 8 * 1024 * 1024


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def stat_identity(path: Path) -> dict:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"expected a regular file, not a symlink or special file: {path}")
    return {
        "device": info.st_dev,
        "inode": info.st_ino,
        "size_bytes": info.st_size,
        "mtime_ns": info.st_mtime_ns,
        "ctime_ns": info.st_ctime_ns,
    }


def verify_source(mate: str, fastq_path: Path, receipt_path: Path, receipt_dir: Path) -> dict:
    import google_crc32c

    if mate not in EXPECTED:
        raise ValueError(f"unknown mate: {mate}")
    expected = EXPECTED[mate]
    if fastq_path.is_symlink() or receipt_path.is_symlink():
        raise ValueError(f"{mate} FASTQ and receipt must not be symlinks")
    before = stat_identity(fastq_path)
    if before["size_bytes"] != expected["size_bytes"]:
        raise ValueError(f"{mate} FASTQ size differs from the staged receipt pin")

    receipt_before = stat_identity(receipt_path)
    receipt_bytes = receipt_path.read_bytes()
    receipt = json.loads(receipt_bytes)
    required = {
        "generation": expected["generation"],
        "size_bytes": expected["size_bytes"],
        "crc32c_base64": expected["crc32c_base64"],
        "sha256": expected["sha256"],
        "crc32c_source": "publisher HEAD receipt",
    }
    if set(receipt) != RECEIPT_FIELDS or receipt != required:
        raise ValueError(f"{mate} staged receipt does not match the pinned source receipt")

    digest = hashlib.sha256()
    crc = google_crc32c.Checksum()
    bytes_read = 0
    with fastq_path.open("rb") as source:
        while chunk := source.read(CHUNK_BYTES):
            bytes_read += len(chunk)
            digest.update(chunk)
            crc.update(chunk)
    actual_sha = digest.hexdigest()
    actual_crc = base64.b64encode(crc.digest()).decode("ascii")
    after = stat_identity(fastq_path)
    receipt_after = stat_identity(receipt_path)
    if before != after:
        raise ValueError(f"{mate} FASTQ changed while its source receipt was checked")
    if receipt_before != receipt_after:
        raise ValueError(f"{mate} source receipt changed while it was read")
    if bytes_read != expected["size_bytes"] or actual_sha != expected["sha256"]:
        raise ValueError(f"{mate} FASTQ bytes differ from the staged SHA256 receipt")
    if actual_crc != expected["crc32c_base64"]:
        raise ValueError(f"{mate} FASTQ bytes differ from the staged CRC32C receipt")

    copied_receipt = receipt_dir / receipt_path.name
    with copied_receipt.open("xb") as target:
        target.write(receipt_bytes)
        target.flush()
        os.fsync(target.fileno())
    return {
        "mate": mate,
        "fastq_path": str(fastq_path),
        "receipt_path": str(receipt_path),
        "copied_receipt_path": str(copied_receipt),
        "receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest(),
        "receipt_bytes": len(receipt_bytes),
        "receipt": receipt,
        "source_stat_before": before,
        "source_stat_after_receipt_check": after,
        "source_size_bytes": bytes_read,
        "source_sha256": actual_sha,
        "source_crc32c_base64": actual_crc,
    }


def _read_line(stream: BinaryIO, path: Path, pair: int, line_number: int) -> bytes | None:
    line = stream.readline()
    if not line:
        return None
    if not line.endswith(b"\n"):
        raise ValueError(f"incomplete FASTQ line in {path} at pair {pair}, line {line_number}")
    return line


def _normalized_name(header: bytes, mate: int, path: Path, pair: int) -> bytes:
    header = header.rstrip(b"\r\n")
    if not header.startswith(b"@"):
        raise ValueError(f"FASTQ header does not start with @ in {path} at pair {pair}")
    fields = header[1:].split()
    if not fields or not fields[0]:
        raise ValueError(f"empty FASTQ read name in {path} at pair {pair}")
    name = fields[0]
    if len(name) >= 2 and name[-2:] in (b"/1", b"/2"):
        if name[-1:] != str(mate).encode("ascii"):
            raise ValueError(f"wrong /{name[-1:].decode('ascii')} mate suffix in {path} at pair {pair}")
        name = name[:-2]
    if len(fields) > 1 and len(fields[1]) >= 2 and fields[1][:2] in (b"1:", b"2:"):
        if fields[1][:1] != str(mate).encode("ascii"):
            raise ValueError(f"wrong CASAVA mate field in {path} at pair {pair}")
    if not name:
        raise ValueError(f"empty normalized read name in {path} at pair {pair}")
    return name


def _read_record(stream: BinaryIO, path: Path, mate: int, pair: int) -> tuple[list[bytes], bytes, int] | None:
    header = _read_line(stream, path, pair, 1)
    if header is None:
        return None
    sequence = _read_line(stream, path, pair, 2)
    plus = _read_line(stream, path, pair, 3)
    quality = _read_line(stream, path, pair, 4)
    if None in (sequence, plus, quality):
        raise ValueError(f"truncated FASTQ record in {path} at pair {pair}")
    assert sequence is not None and plus is not None and quality is not None
    sequence_body = sequence.rstrip(b"\r\n")
    quality_body = quality.rstrip(b"\r\n")
    if not sequence_body or len(sequence_body) != len(quality_body):
        raise ValueError(f"sequence/quality length mismatch in {path} at pair {pair}")
    if not plus.startswith(b"+"):
        raise ValueError(f"FASTQ plus line does not start with + in {path} at pair {pair}")
    name = _normalized_name(header, mate, path, pair)
    return [header, sequence, plus, quality], name, len(sequence_body)


def extract_prefix(
    r1_path: Path,
    r2_path: Path,
    sample_r1_path: Path,
    sample_r2_path: Path,
    pair_count: int,
) -> dict:
    if pair_count <= 0:
        raise ValueError("pair_count must be greater than zero")
    for path in (sample_r1_path, sample_r2_path):
        if path.exists() or path.is_symlink():
            raise ValueError(f"refusing to overwrite sample output: {path}")

    read_lengths = {"R1": [], "R2": []}
    observed = 0
    with gzip.open(r1_path, "rb") as r1, gzip.open(r2_path, "rb") as r2:
        with sample_r1_path.open("xb") as raw1, sample_r2_path.open("xb") as raw2:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw1, compresslevel=6, mtime=0) as out1, gzip.GzipFile(
                filename="", mode="wb", fileobj=raw2, compresslevel=6, mtime=0
            ) as out2:
                for pair in range(1, pair_count + 1):
                    record1 = _read_record(r1, r1_path, 1, pair)
                    record2 = _read_record(r2, r2_path, 2, pair)
                    if record1 is None or record2 is None:
                        if record1 is None and record2 is None:
                            raise ValueError(f"staged FASTQ pair ended at {observed} pairs; requested {pair_count}")
                        raise ValueError(f"R1/R2 record counts differ at pair {pair}")
                    if record1[1] != record2[1]:
                        raise ValueError(
                            f"R1/R2 normalized name/order mismatch at pair {pair}: "
                            f"{record1[1].decode('ascii', 'replace')} != {record2[1].decode('ascii', 'replace')}"
                        )
                    for line in record1[0]:
                        out1.write(line)
                    for line in record2[0]:
                        out2.write(line)
                    read_lengths["R1"].append(record1[2])
                    read_lengths["R2"].append(record2[2])
                    observed += 1
    os.chmod(sample_r1_path, 0o444)
    os.chmod(sample_r2_path, 0o444)
    return {
        "requested_pairs": pair_count,
        "observed_pairs": observed,
        "read_records": observed * 2,
        "pair_name_order": "PASS",
        "sample_scope": "first N paired records from each staged FASTQ, in source order",
        "read_lengths": {
            mate: {"min": min(lengths), "max": max(lengths)}
            for mate, lengths in read_lengths.items()
        },
    }


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(CHUNK_BYTES):
            digest.update(chunk)
    return digest.hexdigest()


def create_report(args: argparse.Namespace) -> dict:
    if not args.fastq_dir.is_dir() or args.fastq_dir.is_symlink():
        raise ValueError(f"staged FASTQ directory is missing or is a symlink: {args.fastq_dir}")
    if not args.sample_dir.is_dir() or not args.receipt_dir.is_dir():
        raise ValueError("sample and receipt output directories must exist before sampling")
    if args.report.exists() or args.report.is_symlink():
        raise ValueError(f"refusing to overwrite provenance report: {args.report}")

    started = utc_now()
    sources = {}
    for mate in ("R1", "R2"):
        filename = EXPECTED[mate]["name"]
        sources[mate] = verify_source(
            mate,
            args.fastq_dir / filename,
            args.fastq_dir / f"{filename}.receipt.json",
            args.receipt_dir,
        )

    sample_paths = {
        "R1": args.sample_dir / EXPECTED["R1"]["name"].replace(".fastq.gz", f".first{args.pairs}.fastq.gz"),
        "R2": args.sample_dir / EXPECTED["R2"]["name"].replace(".fastq.gz", f".first{args.pairs}.fastq.gz"),
    }
    sample_stats = extract_prefix(
        args.fastq_dir / EXPECTED["R1"]["name"],
        args.fastq_dir / EXPECTED["R2"]["name"],
        sample_paths["R1"],
        sample_paths["R2"],
        args.pairs,
    )

    for mate in ("R1", "R2"):
        final_stat = stat_identity(args.fastq_dir / EXPECTED[mate]["name"])
        if final_stat != sources[mate]["source_stat_after_receipt_check"]:
            raise ValueError(f"{mate} FASTQ changed during sample extraction")
        sources[mate]["source_stat_after_sample"] = final_stat

    report = {
        "schema_version": 1,
        "status": "PASS",
        "created_utc": utc_now(),
        "started_utc": started,
        "source_fastq_dir": str(args.fastq_dir),
        "sources": sources,
        "sampling": sample_stats,
        "sample_files": {
            mate: {
                "path": str(path),
                "size_bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
            for mate, path in sample_paths.items()
        },
        "receipt_copy_policy": "source receipt bytes copied unchanged; SHA256 recorded",
        "source_byte_check": "full compressed-file SHA256 and CRC32C compared with staged receipt pins",
    }
    temporary = args.report.with_name(args.report.name + f".part.{os.getpid()}")
    with temporary.open("x", encoding="utf-8") as target:
        json.dump(report, target, indent=2, sort_keys=True)
        target.write("\n")
        target.flush()
        os.fsync(target.fileno())
    os.replace(temporary, args.report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fastq-dir", required=True, type=Path)
    parser.add_argument("--sample-dir", required=True, type=Path)
    parser.add_argument("--receipt-dir", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--pairs", required=True, type=int)
    args = parser.parse_args(argv)
    if args.pairs <= 0:
        parser.error("--pairs must be greater than zero")
    try:
        report = create_report(args)
    except Exception as exc:
        print(f"FASTQ sample preparation failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(
        f"sample receipt PASS: {report['sampling']['observed_pairs']} ordered pairs; "
        f"R1/R2 source SHA256 and CRC32C match staged receipts"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
