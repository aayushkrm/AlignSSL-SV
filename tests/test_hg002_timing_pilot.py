import gzip
import hashlib
import runpy
import subprocess
from pathlib import Path

import pytest


CLUSTER = Path(__file__).resolve().parents[1] / "cluster"
JOB = CLUSTER / "timing_hg002_novaseq_20261206.sbatch"
RUNNER = CLUSTER / "run_hg002_novaseq_alignment_20261205_attempt02.sh"
SAMPLER = CLUSTER / "sample_hg002_fastq_pairs_20261206.py"


def test_reviewed_pipeline():
    subprocess.run(["bash", "-n", JOB], check=True)
    script = JOB.read_text()
    for path in (RUNNER, SAMPLER):
        assert hashlib.sha256(path.read_bytes()).hexdigest() in script
    lines = RUNNER.read_text().splitlines(keepends=True)
    for first, last in [(55, 98), (147, 150), (190, 193), (197, 200), (204, 205), (207, 217)]:
        assert "".join(lines[first-1:last]) in script
    assert "setup_20261205_attempt03" in script
    assert "pairs=1000000\n" in script
    assert 'stage verify_and_sample "$sample_python" "$sampler"' in script
    assert script.index("sample_python=") < script.index("conda activate")
    assert script.index('crc.implementation != "c"') < script.index("stage verify_and_sample")
    assert script.count('first$pairs.fastq.gz') == 2
    for forbidden in ("active_claim", "alignment/runs", "alignment.complete", "sbatch "):
        assert forbidden not in script


def test_prefix_stops_before_bad_pair(tmp_path):
    extract = runpy.run_path(str(SAMPLER))["extract_prefix"]
    paths = [tmp_path / name for name in ("r1", "r2", "s1", "s2")]
    for mate, path in enumerate(paths[:2], 1):
        with gzip.open(path, "wb") as stream:
            stream.write(f"@ok/{mate}\nAC\n+\nII\n@bad{mate}\nAC\n+\nII\n".encode())
    assert extract(*paths, 1)["observed_pairs"] == 1
    for sample in paths[2:]:
        assert gzip.decompress(sample.read_bytes()).count(b"\n") == 4
    with pytest.raises(ValueError, match="overwrite"):
        extract(*paths, 1)
    with pytest.raises(ValueError, match="name/order mismatch"):
        extract(*paths[:2], tmp_path / "a", tmp_path / "b", 2)
