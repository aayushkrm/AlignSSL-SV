#!/usr/bin/env python3
"""Build and verify a complete, atomic setup artifact checksum manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path, PurePosixPath


ARTIFACT_ROOTS = ("reference", "tools", "provenance", "workflow")
MANIFEST_RELATIVE = "provenance/artifact_sha256sums.txt"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

REFERENCE = "GCA_000001405.15_GRCh38_no_alt_analysis_set"
REQUIRED_ARTIFACTS = {
    f"reference/{REFERENCE}.fna",
    f"reference/{REFERENCE}.fna.fai",
    f"reference/{REFERENCE}.dict",
    *(f"reference/bwa_index/{REFERENCE}.{ext}" for ext in ("amb", "ann", "bwt", "pac", "sa")),
    "tools/bwa-0.7.18-source/Makefile",
    "tools/bwa-0.7.18-source/main.c",
    "tools/bin/bwa-0.7.18",
    "provenance/ncbi-md5checksums.txt",
    "provenance/bwa.git-commit.txt",
    "provenance/samtools.version.txt",
    "provenance/celllines-conda-explicit.txt",
    "provenance/toolchain_runtime_identity.json",
    "provenance/workflow_sha256sums.txt",
    "provenance/setup_scheduler_script_identity.tsv",
    "provenance/setup_manifest.json",
    "workflow/README_hg002_novaseq_alignment_20261205_attempt02.md",
    "workflow/RECOVERY_hg002_novaseq_alignment_20261205.md",
    "workflow/prepare_hg002_reference_toolchain_20261205_attempt02.sbatch",
    "workflow/align_hg002_novaseq_20261205_attempt02.sbatch",
    "workflow/run_hg002_novaseq_alignment_20261205_attempt02.sh",
    "workflow/validate_hg002_novaseq_fastq_receipts_attempt02.py",
    "workflow/check_hg002_fastq_pairs_20261205_attempt02.c",
    "workflow/hg002_toolchain_identity_20261205.py",
    "workflow/verify_hg002_scheduler_script_20261205.sh",
    "workflow/validate_hg002_setup_artifacts_20261205.py",
    "workflow/init_hg002_alignment_attempt_20261205.sh",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_artifacts(setup_dir: Path) -> dict[str, Path]:
    if setup_dir.is_symlink() or not setup_dir.is_dir():
        raise ValueError(f"setup directory is missing or is a symlink: {setup_dir}")
    artifacts: dict[str, Path] = {}
    for root_name in ARTIFACT_ROOTS:
        root = setup_dir / root_name
        if root.is_symlink() or not root.is_dir():
            raise ValueError(f"required artifact directory is missing or is a symlink: {root}")
        for path in root.rglob("*"):
            relative = path.relative_to(setup_dir).as_posix()
            if path.is_symlink():
                raise ValueError(f"artifact tree contains a symlink: {relative}")
            if not path.is_file():
                continue
            if ".part" in path.name:
                raise ValueError(f"artifact tree contains a partial file: {relative}")
            if relative == MANIFEST_RELATIVE:
                continue
            artifacts[relative] = path

    missing = sorted(REQUIRED_ARTIFACTS - artifacts.keys())
    if missing:
        raise ValueError("required artifact coverage is incomplete: " + ", ".join(missing))
    empty = sorted(relative for relative in REQUIRED_ARTIFACTS if artifacts[relative].stat().st_size == 0)
    if empty:
        raise ValueError("required artifacts are empty: " + ", ".join(empty))
    return artifacts


def parse_checksum_manifest(path: Path) -> dict[str, str]:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"artifact checksum manifest is missing or is a symlink: {path}")
    records: dict[str, str] = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        fields = line.split(maxsplit=1)
        if len(fields) != 2 or not SHA256_RE.fullmatch(fields[0]):
            raise ValueError(f"invalid checksum entry at line {number}: {line!r}")
        relative = fields[1]
        if relative.startswith("*"):
            relative = relative[1:]
        candidate = PurePosixPath(relative)
        if candidate.is_absolute() or ".." in candidate.parts or relative in records:
            raise ValueError(f"unsafe or duplicate artifact path at line {number}: {relative!r}")
        if not candidate.parts or candidate.parts[0] not in ARTIFACT_ROOTS:
            raise ValueError(f"artifact path is outside setup roots at line {number}: {relative!r}")
        records[relative] = fields[0]
    return records


def verify_artifacts(setup_dir: Path, manifest_path: Path | None = None) -> int:
    manifest_path = manifest_path or setup_dir / MANIFEST_RELATIVE
    artifacts = collect_artifacts(setup_dir)
    records = parse_checksum_manifest(manifest_path)
    expected_paths = set(artifacts)
    observed_paths = set(records)
    if observed_paths != expected_paths:
        missing = sorted(expected_paths - observed_paths)
        extra = sorted(observed_paths - expected_paths)
        detail = []
        if missing:
            detail.append("missing: " + ", ".join(missing))
        if extra:
            detail.append("extra: " + ", ".join(extra))
        raise ValueError("artifact checksum coverage differs from the setup tree (" + "; ".join(detail) + ")")

    workflow_records = parse_checksum_manifest(setup_dir / "provenance/workflow_sha256sums.txt")
    workflow_artifacts = {
        relative: path for relative, path in artifacts.items() if relative.startswith("workflow/")
    }
    if set(workflow_records) != set(workflow_artifacts):
        raise ValueError("workflow checksum coverage differs from the staged workflow tree")
    for relative, path in workflow_artifacts.items():
        if workflow_records[relative] != sha256_file(path):
            raise ValueError(f"staged workflow checksum mismatch: {relative}")

    for relative, path in artifacts.items():
        observed = sha256_file(path)
        if observed != records[relative]:
            raise ValueError(f"artifact checksum mismatch: {relative}")
    return len(artifacts)


def build_artifact_manifest(setup_dir: Path, output: Path | None = None) -> int:
    output = output or setup_dir / MANIFEST_RELATIVE
    if output.exists() or output.is_symlink():
        raise ValueError(f"refusing to overwrite artifact checksum manifest: {output}")
    if not output.parent.is_dir():
        raise ValueError(f"artifact manifest directory is missing: {output.parent}")
    read_prepared_manifest(setup_dir)

    artifacts = collect_artifacts(setup_dir)
    temporary = output.with_name(output.name + f".part.{os.getpid()}")
    with temporary.open("x", encoding="utf-8") as target:
        for relative, path in sorted(artifacts.items()):
            target.write(f"{sha256_file(path)}  {relative}\n")
        target.flush()
        os.fsync(target.fileno())
    os.replace(temporary, output)
    directory_fd = os.open(output.parent, os.O_RDONLY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)

    return verify_artifacts(setup_dir, output)


def read_prepared_manifest(setup_dir: Path) -> dict:
    manifest_path = setup_dir / "provenance/setup_manifest.json"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError(f"setup manifest is missing or is a symlink: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 3 or manifest.get("status") != "PREPARED":
        raise ValueError("setup manifest is not a prepared schema-version-3 manifest")
    setup_job_id = str(manifest.get("slurm", {}).get("job_id", ""))
    if not setup_job_id.isdigit():
        raise ValueError("setup manifest has no numeric setup job id")
    return manifest


def verify_setup_status(setup_dir: Path) -> None:
    status_path = setup_dir / "setup_status.tsv"
    if status_path.is_symlink() or not status_path.is_file():
        raise ValueError(f"setup status is missing or is a symlink: {status_path}")
    if any(setup_dir.glob("setup_status.tsv.part*")):
        raise ValueError("setup status has an unfinished atomic update")

    manifest = read_prepared_manifest(setup_dir)
    setup_job_id = str(manifest["slurm"]["job_id"])

    rows = status_path.read_text(encoding="utf-8").splitlines()
    if len(rows) != 1:
        raise ValueError("setup status is not one final atomic status row")
    fields = rows[0].split("\t")
    if len(fields) != 4:
        raise ValueError("setup status row has an invalid field count")
    state, exit_code, status_job_id, finished_at = fields
    if state != "COMPLETE" or exit_code != "0":
        raise ValueError(f"setup status is not successful: {state} exit={exit_code}")
    if status_job_id != setup_job_id:
        raise ValueError(
            f"setup status job id {status_job_id!r} does not match manifest job id {setup_job_id!r}"
        )
    if not finished_at.endswith("Z") or len(finished_at) < 20:
        raise ValueError("setup completion timestamp is invalid")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "verify"):
        command = commands.add_parser(name)
        command.add_argument("--setup-dir", required=True, type=Path)
        if name == "build":
            command.add_argument("--output", type=Path)
        else:
            command.add_argument("--manifest", type=Path)
    status = commands.add_parser("verify-status")
    status.add_argument("--setup-dir", required=True, type=Path)

    args = parser.parse_args(argv)
    if args.command == "build":
        count = build_artifact_manifest(args.setup_dir, args.output)
        print(f"artifact manifest PASS: {count} files")
        return 0
    if args.command == "verify":
        count = verify_artifacts(args.setup_dir, args.manifest)
        print(f"artifact verification PASS: {count} files")
        return 0
    verify_setup_status(args.setup_dir)
    print("setup completion status PASS")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"setup artifact verification failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
