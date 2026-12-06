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


def load_validator():
    spec = importlib.util.spec_from_file_location("hg002_receipt_validator", VALIDATOR)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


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
    finally:
        if snapshot_dir.exists():
            os.chmod(snapshot_dir, 0o700)
            for path in snapshot_dir.iterdir():
                os.chmod(path, 0o600)
