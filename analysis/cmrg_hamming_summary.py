"""Check query IDs and exact calls against the prior scan, then summarize."""
import json
from pathlib import Path
import sys


def summarize(path):
    root = Path(__file__).resolve().parents[1]/'results'
    exact = (root/'cmrg_exact_scan_20261219_run01/matches.1726029').read_text().splitlines()
    rows = json.loads((root/'cmrg_local_junctions_20261219_run01/counts.json').read_text())
    near = path.read_text().splitlines()
    if len(exact) != len(near) or len(near) != sum(r['crossing_starts'] for r in rows):
        raise ValueError('query count mismatch')
    i = 0
    for idx,r in enumerate(rows):
        counts = [0]*4
        for offset in range(-r['crossing_starts'],0):
            row, start, d = map(int,near[i].split())
            if (row,start)!=(idx,offset) or not 0<=d<=3:
                raise ValueError('invalid query or distance')
            if exact[i] != f'{idx} {offset} {int(d==0)}':
                raise ValueError('exact scan disagreement')
            counts[d]+=1
            i+=1
        r['distance_counts_0_1_2_ge3'] = counts
    return rows


if __name__ == '__main__':
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
