"""Verify scan output order and count non-reference starts per deletion."""
import json
from pathlib import Path
import sys


def summarize(path):
    repo = Path(__file__).resolve().parents[1]
    rows = json.loads((repo/'results/cmrg_local_junctions_20261219_run01/counts.json').read_text())
    lines = iter(path.read_text().splitlines())
    for i, row in enumerate(rows):
        absent = 0
        for offset in range(-row['crossing_starts'], 0):
            line = next(lines, '')
            if line not in (f'{i} {offset} 0', f'{i} {offset} 1'):
                raise ValueError('missing or misordered query')
            absent += line.endswith(' 0')
        if absent > row['absent_starts']:
            raise ValueError('global absence exceeds local absence')
        row['global_absent_starts'] = absent
    if next(lines, None) is not None:
        raise ValueError('extra rows')
    return rows


if __name__ == '__main__':
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
