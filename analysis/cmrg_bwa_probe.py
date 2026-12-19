"""Compare single-end primary and supplementary mappings to fixed source coordinates."""
import json
from pathlib import Path
import re
import sys


def anchors(row, offset, records):
    # Hard clips count toward original query coordinates.
    lo,hi = row['min_start0'],row['max_start0']
    origin = lo + offset
    left, right = set(), set()
    for flag, chrom, pos, mq, cigar in records:
        if flag & (4 | 16 | 256) or chrom != row['chrom']:
            continue
        parts = re.findall(r'(\d+)([MIDNSHP=X])', cigar)
        if ''.join(n+op for n,op in parts) != cigar:
            raise ValueError(cigar)
        q, ref = 0, pos-1
        for n,op in parts:
            n = int(n)
            if op in 'M=X':
                for j in range(n):
                    x = origin+q+j
                    if x < lo and ref+j == x:
                        left.add(q+j)
                    if x >= hi and ref+j == x+row['size']:
                        right.add(q+j)
            if op in 'MIHS=X':
                q += n
            if op in 'MDN=X':
                ref += n
        if q != 151:
            raise ValueError('query length')
    return len(left),len(right)


def summarize(path):
    root = Path(__file__).resolve().parents[1]/'results'
    rows = json.loads((root/'cmrg_control_full_shifts_20261219_run01/placements.json').read_text())['records']
    groups = {}
    for line in path.read_text().splitlines():
        name,flag,c,p,mq,cigar = line.split()
        groups.setdefault(name,[]).append((int(flag),c,int(p),int(mq),cigar))
    out = []
    for i,row in enumerate(rows):
        counts = [0,0,0]
        strong = 0
        for offset in range(row['placements']-151,0):
            records = groups.pop(f'{i}_{offset}')
            primary, = [r for r in records if not r[0] & (256|2048)]
            a,b = anchors(row, offset, records)
            counts[int(a>0)+int(b>0)] += 1
            if min(a,b)>=20 and 30<=primary[3]<255:
                strong += 1
        out.append(dict(chrom=row['chrom'],pos1=row['pos1'],size=row['size'],
                        possible=row['joint_pass']>0, sides_0_1_2=counts,
                        both20_primary_mq30=strong))
    if groups:
        raise ValueError('extra queries')
    return out


if __name__ == '__main__':
    print(json.dumps(summarize(Path(sys.argv[1])),indent=2))
