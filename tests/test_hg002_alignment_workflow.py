"""Synthetic checks for alignment workflow script identity and input binding."""

import base64
import gzip
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

import pytest


REPO = Path(__file__).resolve().parents[1]
CLUSTER = REPO / "cluster"
RUNNER = CLUSTER / "run_hg002_novaseq_alignment_20261205_attempt02.sh"
VALIDATOR = CLUSTER / "validate_hg002_novaseq_fastq_receipts_attempt02.py"
PAIR_CHECKER = CLUSTER / "check_hg002_fastq_pairs_20261205_attempt02.c"
SCRIPT_HELPER = CLUSTER / "verify_hg002_scheduler_script_20261205.sh"
SETUP_ARTIFACT_TOOL = CLUSTER / "validate_hg002_setup_artifacts_20261205.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("hg002_receipt_validator", VALIDATOR)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def load_setup_artifact_tool():
    spec = importlib.util.spec_from_file_location("hg002_setup_artifacts", SETUP_ARTIFACT_TOOL)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def make_synthetic_setup_tree(root, tool):
    setup = root / "setup"
    for relative in tool.REQUIRED_ARTIFACTS:
        path = setup / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if relative == "provenance/setup_manifest.json":
            path.write_text(json.dumps({
                "schema_version": 3,
                "status": "PREPARED",
                "slurm": {"job_id": "456"},
            }))
        else:
            path.write_bytes(f"synthetic:{relative}".encode())
    workflow_manifest = setup / "provenance/workflow_sha256sums.txt"
    workflow_paths = sorted(
        (setup / relative)
        for relative in tool.REQUIRED_ARTIFACTS
        if relative.startswith("workflow/")
    )
    workflow_manifest.write_text("".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(setup).as_posix()}\n"
        for path in workflow_paths
    ))
    return setup


class CRC32CChecksum:
    def __init__(self):
        self.value = 0xFFFFFFFF

    def update(self, data):
        for byte in data:
            self.value ^= byte
            for _ in range(8):
                self.value = (self.value >> 1) ^ (
                    0x82F63B78 if self.value & 1 else 0
                )

    def digest(self):
        return (self.value ^ 0xFFFFFFFF).to_bytes(4, "big")


class CRC32C:
    Checksum = CRC32CChecksum


@pytest.fixture(scope="module")
def pair_checker(tmp_path_factory):
    binary = tmp_path_factory.mktemp("alignment-pair-checker") / "checker"
    subprocess.run(
        ["cc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", str(PAIR_CHECKER), "-lz", "-o", str(binary)],
        check=True,
    )
    return binary


def test_bwa_gets_escaped_read_group_and_header_check_keeps_tabs():
    source = RUNNER.read_text()
    assignments = [
        line for line in source.splitlines()
        if line.startswith("RG=") or line.startswith("RG_ESCAPED=")
    ]
    result = subprocess.run(
        ["bash", "-c", "\n".join(assignments) + '\nprintf "%s\\n%s\\n" "$RG_ESCAPED" "$RG"'],
        capture_output=True,
        text=True,
        check=True,
    )
    escaped, literal = result.stdout.splitlines()
    assert escaped.replace(r"\t", "\t") == literal
    assert r"\t" in escaped and "\t" not in escaped
    assert 'mem -t 6 -R "$RG_ESCAPED"' in source
    assert 'grep -F -x -- "$RG" "$RUN_DIR/header.sam.txt"' in source
    assert 'R1="$INPUT_SNAPSHOT_DIR/HG002.novaseq.pcr-free.30x.R1.fastq.gz"' in source
    assert 'R2="$INPUT_SNAPSHOT_DIR/HG002.novaseq.pcr-free.30x.R2.fastq.gz"' in source
    assert source.count('sha256sum --check "$SNAPSHOT_SHA256"') == 2
    assert "--verify-snapshot-manifest" in source


def test_scheduler_script_digest_matches_staged_checksum(tmp_path):
    staged = tmp_path / "alignment.sbatch"
    stored = tmp_path / "scheduler.sbatch"
    staged.write_text("#!/bin/bash\n#SBATCH --job-name=synthetic\n")
    stored.write_bytes(staged.read_bytes())
    relative = "workflow/align.sbatch"
    digest = hashlib.sha256(staged.read_bytes()).hexdigest()
    manifest = tmp_path / "workflow.sha256"
    manifest.write_text(f"{digest}  {relative}\n")

    bindir = tmp_path / "bin"
    bindir.mkdir()
    sha_tool = bindir / "sha256sum"
    sha_tool.write_text(
        "#!/usr/bin/env python3\n"
        "import hashlib, pathlib, sys\n"
        "if len(sys.argv) > 1:\n"
        " p=pathlib.Path(sys.argv[1]); data=p.read_bytes(); name=str(p)\n"
        "else:\n"
        " data=sys.stdin.buffer.read(); name='-'\n"
        "print(hashlib.sha256(data).hexdigest() + '  ' + name)\n"
    )
    sha_tool.chmod(0o755)
    scontrol = bindir / "scontrol"
    scontrol.write_text(
        "#!/bin/sh\n"
        "test \"$1 $2 $3\" = 'write batch_script 123' || exit 2\n"
        "test \"$4\" = '-' || exit 2\n"
        "cat \"$SCHEDULER_SCRIPT\"\n"
    )
    scontrol.chmod(0o755)
    env = dict(os.environ, PATH=f"{bindir}:{os.environ['PATH']}", SCHEDULER_SCRIPT=str(stored))
    command = [
        "bash", "-c",
        f"source '{SCRIPT_HELPER}'; verify_scheduler_script_digest 123 '{staged}' '{manifest}' '{relative}'",
    ]

    passed = subprocess.run(command, env=env, capture_output=True, text=True)
    assert passed.returncode == 0, passed.stderr
    assert digest in passed.stdout

    stored.write_text("different scheduler copy\n")
    failed = subprocess.run(command, env=env, capture_output=True, text=True)
    assert failed.returncode != 0
    assert "scheduler-stored script digest differs" in failed.stderr

    setup = (CLUSTER / "prepare_hg002_reference_toolchain_20261205_attempt02.sbatch").read_text()
    wrapper = (CLUSTER / "align_hg002_novaseq_20261205_attempt02.sbatch").read_text()
    initializer = (CLUSTER / "init_hg002_alignment_attempt_20261205.sh").read_text()
    assert "verify_scheduler_script_digest" in setup
    assert "verify_scheduler_script_digest" in wrapper
    assert "workflow/verify_hg002_scheduler_script_20261205.sh" in setup
    assert "verify_hg002_scheduler_script_20261205.sh" in initializer


def test_ownerless_claim_recovery_is_conservative():
    recovery = (CLUSTER / "RECOVERY_hg002_novaseq_alignment_20261205.md").read_text()
    section = recovery.split("### Ownerless or malformed claim", 1)[1]
    assert "Do not delete it, rename it, or submit another alignment" in section
    assert "leave the claim in place and ask the cluster administrator" in section
    assert "stale.ownerless.$JOB_ID" in section


def test_setup_artifact_manifest_requires_complete_coverage(tmp_path, monkeypatch):
    tool = load_setup_artifact_tool()
    setup = make_synthetic_setup_tree(tmp_path, tool)
    extra = setup / "provenance/extra-required-by-inventory.txt"
    extra.write_text("included in exact inventory\n")
    manifest = setup / tool.MANIFEST_RELATIVE
    count = tool.build_artifact_manifest(setup, manifest)
    assert count == len(tool.REQUIRED_ARTIFACTS) + 1
    assert tool.verify_artifacts(setup, manifest) == count
    assert not list(manifest.parent.glob(manifest.name + ".part.*"))

    records = manifest.read_text().splitlines()
    records = [line for line in records if "reference/" not in line][:]
    manifest.write_text("\n".join(records) + "\n")
    with pytest.raises(ValueError, match="coverage differs"):
        tool.verify_artifacts(setup, manifest)

    setup_job = (CLUSTER / "prepare_hg002_reference_toolchain_20261205_attempt02.sbatch").read_text()
    runner = RUNNER.read_text()
    initializer = (CLUSTER / "init_hg002_alignment_attempt_20261205.sh").read_text()
    assert '"status": "PREPARED"' in setup_job
    assert 'python3 "$ARTIFACT_TOOL" build' in setup_job
    assert "verify-status --setup-dir" in runner
    assert "validate_hg002_setup_artifacts_20261205.py" in initializer


def test_setup_status_rejects_interrupted_failed_and_wrong_job(tmp_path):
    tool = load_setup_artifact_tool()
    setup = tmp_path / "setup"
    provenance = setup / "provenance"
    provenance.mkdir(parents=True)
    (provenance / "setup_manifest.json").write_text(json.dumps({
        "schema_version": 3,
        "status": "PREPARED",
        "slurm": {"job_id": "456"},
    }))
    status = setup / "setup_status.tsv"
    for row in (
        "RUNNING\t456\t2026-12-06T00:00:00Z\n",
        "FAILED\t1\t456\t2026-12-06T00:00:00Z\n",
        "COMPLETE\t0\t789\t2026-12-06T00:00:00Z\n",
    ):
        status.write_text(row)
        with pytest.raises(ValueError):
            tool.verify_setup_status(setup)
    status.write_text("COMPLETE\t0\t456\t2026-12-06T00:00:00Z\n")
    unfinished = setup / "setup_status.tsv.part.456"
    unfinished.write_text("COMPLETE\t0\t456\n")
    with pytest.raises(ValueError, match="unfinished atomic update"):
        tool.verify_setup_status(setup)
    unfinished.unlink()
    tool.verify_setup_status(setup)


def test_interrupted_artifact_build_does_not_publish_final_manifest(tmp_path, monkeypatch):
    tool = load_setup_artifact_tool()
    setup = make_synthetic_setup_tree(tmp_path, tool)
    manifest = setup / tool.MANIFEST_RELATIVE

    def fail_hash(_path):
        raise OSError("synthetic interruption while hashing")

    monkeypatch.setattr(tool, "sha256_file", fail_hash)
    with pytest.raises(OSError, match="synthetic interruption"):
        tool.build_artifact_manifest(setup, manifest)
    assert not manifest.exists()
    assert list(manifest.parent.glob(manifest.name + ".part.*"))


def test_validator_aligns_the_read_only_snapshot(pair_checker, tmp_path, monkeypatch):
    validator = load_validator()
    monkeypatch.setattr(validator, "google_crc32c", CRC32C)
    source_dir = tmp_path / "fastq"
    source_dir.mkdir()
    snapshot_dir = tmp_path / "run" / "input_snapshot"
    snapshot_dir.parent.mkdir()
    output = snapshot_dir.parent / "validation.json"

    names = {
        "R1": "HG002.novaseq.pcr-free.30x.R1.fastq.gz",
        "R2": "HG002.novaseq.pcr-free.30x.R2.fastq.gz",
    }
    records = {
        "R1": b"@read-a 1:N:0:1\nACGT\n+\nIIII\n@read-b 1:N:0:1\nTTAA\n+\nIIII\n",
        "R2": b"@read-a 2:N:0:1\nTGCA\n+\nIIII\n@read-b 2:N:0:1\nAATT\n+\nIIII\n",
    }
    expected = {}
    for mate in ("R1", "R2"):
        payload = gzip.compress(records[mate], mtime=0)
        path = source_dir / names[mate]
        path.write_bytes(payload)
        checksum = CRC32CChecksum()
        checksum.update(payload)
        crc = base64.b64encode(checksum.digest()).decode("ascii")
        generation = f"synthetic-generation-{mate}"
        expected[mate] = {
            "name": names[mate],
            "generation": generation,
            "size_bytes": len(payload),
            "crc32c_base64": crc,
        }
        receipt = {
            "generation": generation,
            "size_bytes": len(payload),
            "crc32c_base64": crc,
            "crc32c_source": "publisher HEAD receipt",
            "sha256": hashlib.sha256(payload).hexdigest(),
        }
        (source_dir / (names[mate] + ".receipt.json")).write_text(json.dumps(receipt))
    monkeypatch.setattr(validator, "EXPECTED", expected)

    real_pair_check = validator.check_paired_fastq

    def mutate_source_after_snapshot(checker, root):
        (source_dir / names["R1"]).write_bytes(b"changed after snapshot")
        return real_pair_check(checker, root)

    monkeypatch.setattr(validator, "check_paired_fastq", mutate_source_after_snapshot)
    result = validator.main([
        "--fastq-dir", str(source_dir),
        "--snapshot-dir", str(snapshot_dir),
        "--pair-checker", str(pair_checker),
        "--output", str(output),
    ])
    try:
        assert result == 0
        report = json.loads(output.read_text())
        assert report["status"] == "PASS"
        assert report["paired_fastq"]["paired_records"] == 2
        assert report["files"][0]["path"].startswith(str(snapshot_dir))
        assert report["snapshot"]["directory_mode"] == "0555"
        assert (snapshot_dir / names["R1"]).read_bytes() == gzip.compress(records["R1"], mtime=0)
        assert os.stat(snapshot_dir).st_mode & 0o777 == 0o555

        checksums = snapshot_dir.parent / "input_snapshot.sha256"
        lines = []
        for path in sorted(snapshot_dir.iterdir()):
            lines.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}")
        checksums.write_text("\n".join(lines) + "\n")
        assert validator.verify_snapshot_checksum_manifest(output, checksums) == 4

        os.chmod(snapshot_dir, 0o700)
        fastq_snapshot = snapshot_dir / names["R1"]
        os.chmod(fastq_snapshot, 0o600)
        fastq_snapshot.write_bytes(b"same-owner changed the snapshot")
        os.chmod(fastq_snapshot, 0o444)
        os.chmod(snapshot_dir, 0o555)
        lines = []
        for path in sorted(snapshot_dir.iterdir()):
            lines.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}")
        checksums.write_text("\n".join(lines) + "\n")
        with pytest.raises(ValueError, match="differs from validator receipt"):
            validator.verify_snapshot_checksum_manifest(output, checksums)
    finally:
        if snapshot_dir.exists():
            os.chmod(snapshot_dir, 0o700)
            for path in snapshot_dir.iterdir():
                os.chmod(path, 0o600)
