"""Synthetic controls for the paired FASTQ stream checker."""
import gzip
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module", params=["check_hg002_fastq_pairs_20261205.c", "check_hg002_fastq_pairs_20261205_attempt02.c"])
def checker(tmp_path_factory, request):
    binary = tmp_path_factory.mktemp("fastq-checker") / "checker"
    source = ROOT / "cluster" / request.param
    subprocess.run(["cc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", str(source), "-lz", "-o", str(binary)], check=True)
    return binary


def run_pair(checker, tmp_path, r1, r2):
    paths = [tmp_path / "r1.gz", tmp_path / "r2.gz"]
    for path, data in zip(paths, (r1, r2)):
        with gzip.open(path, "wt") as stream:
            stream.write(data)
    return subprocess.run([str(checker), *map(str, paths)], capture_output=True, text=True)


def record(name, mate, seq="ACGT"):
    return f"@{name} {mate}:N:0:1\n{seq}\n+\n{'I' * len(seq)}\n"


def test_matching_pairs_and_mate_fields(checker, tmp_path):
    result = run_pair(checker, tmp_path, record("a", 1) + record("b/1", 1), record("a", 2) + record("b/2", 2))
    assert result.returncode == 0
    assert "paired_records\t2" in result.stdout


@pytest.mark.parametrize("r1,r2", [
    (record("a", 1), record("b", 2)),
    (record("a", 1) + record("b", 1), record("a", 2)),
    (record("a", 1), record("a", 1)),
    (record("a", 1), "@a 2:N:0:1\nACGT\n+\nIII\n"),
    (record("a", 1), "@a 2:N:0:1\nACGT\n+\n"),
])
def test_bad_pairs_are_rejected(checker, tmp_path, r1, r2):
    assert run_pair(checker, tmp_path, r1, r2).returncode != 0


def test_truncated_gzip_is_rejected(checker, tmp_path):
    paths = [tmp_path / "r1.gz", tmp_path / "r2.gz"]
    for path, mate in zip(paths, (1, 2)):
        with gzip.open(path, "wt") as stream:
            stream.write(record("a", mate))
    paths[1].write_bytes(paths[1].read_bytes()[:-6])
    assert subprocess.run([str(checker), *map(str, paths)], capture_output=True).returncode != 0


def test_name_mismatch_at_end_of_stream_is_rejected(checker, tmp_path):
    r1 = record("a", 1) + record("b", 1) + record("c", 1)
    r2 = record("a", 2) + record("b", 2) + record("wrong", 2)
    result = run_pair(checker, tmp_path, r1, r2)
    assert result.returncode != 0
    assert "pair=3" in result.stderr
