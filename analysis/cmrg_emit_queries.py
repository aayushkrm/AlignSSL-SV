"""Emit scratch-only 151-mer queries in the frozen local receipt order."""
import json
from pathlib import Path
import sys
from cmrg_local_junctions import report

if __name__ == '__main__':
    prior = Path(__file__).resolve().parents[1]/'results/cmrg_local_junctions_20261219_run01/counts.json'
    with Path(sys.argv[2]).open('x') as out:
        if report(Path(sys.argv[1]), out) != json.loads(prior.read_text()):
            raise ValueError('local counts changed')
