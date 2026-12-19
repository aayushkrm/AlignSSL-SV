"""Evaluate exact primary pair placement on both sides of the shift span."""
from pathlib import Path
import json
import sys


def score(row, length, offset, records):
    start = row['min_start0']+offset+1
    high = True
    correct = True
    for bit, reverse, pos in [(64,False,start),(128,True,start+length+row['size']-151)]:
        mate, = [r for r in records if r[0] & 192 == bit and not r[0] & 2304]
        flag,c,p,mq,cigar = mate
        high &= 30 <= mq < 255
        correct &= bool(flag & 1) and not flag & 4 and bool(flag & 16)==reverse and (
            c==row['chrom'] and pos==p and cigar=='151M')
    return int(correct), int(correct and high)


def summarize(path):
    root = Path(__file__).resolve().parents[1]/'results'
    rows = json.loads((root/'cmrg_control_full_shifts_20261219_run01/placements.json').read_text())['records']
    pairs = {}
    for line in path.read_text().splitlines():
        name,flag,c,p,mq,cigar = line.split()
        pairs.setdefault(name,[]).append((int(flag),c,int(p),int(mq),cigar))
    result = []
    for i,row in enumerate(rows):
        for length in (220,370,649):
            starts = range(row['placements']-1+151-length,-150,5)
            values = [score(row,length,x,pairs.pop(f'{i}_{length}_{x}')) for x in starts]
            result.append(dict(chrom=row['chrom'],pos1=row['pos1'],size=row['size'],
                               possible=row['joint_pass']>0,length=length,total=len(values),
                               correct=sum(v[0] for v in values),mq30=sum(v[1] for v in values)))
    if pairs:
        raise ValueError('unexpected query')
    return result


if __name__ == '__main__':
    print(json.dumps(summarize(Path(sys.argv[1])),indent=2))
