"""Audit equivalent pure-deletion starts in the concordant HG002 pool."""
from bisect import bisect_left
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PAD = 4096


def bounds(seq, start, size):
    """Return inclusive extremes. Reject any open search boundary."""
    if size <= 0 or start < 0 or start + size > len(seq):
        raise ValueError('invalid deletion')
    lo = hi = start
    while lo and seq[lo-1] == seq[lo+size-1]:
        lo -= 1
    while hi+size < len(seq) and seq[hi] == seq[hi+size]:
        hi += 1
    if not lo or hi+size == len(seq) or set(seq[lo-1:hi+size+1]) - set('ACGT'):
        raise ValueError('unresolved shift boundary')
    return lo, hi


def intervals(path):
    spans = defaultdict(list)
    with path.open() as stream:
        for line in stream:
            if line.startswith('#'):
                continue
            chrom, a, b = line.split()[:3]
            items = spans[chrom]
            a, b = int(a), int(b)
            if items and a <= items[-1][1]:
                items[-1] = items[-1][0], max(b, items[-1][1])
            else:
                items.append((a,b))
    return spans


def track_hits(path, cuts):
    hits = defaultdict(set)
    with gzip.open(path, 'rt') as stream:
        for line in stream:
            if line.startswith('#'):
                continue
            chrom, a, b = line.split()[:3]
            if chrom in cuts:
                xs = cuts[chrom]
                hits[chrom].update(xs[bisect_left(xs,int(a)):bisect_left(xs,int(b))])
    return hits


def report(cache, tracks, territory):
    from cmrg_control_concordance import compare
    from cmrg_control_pairs import SAMTOOLS, FASTA
    from cmrg_control_capacity import BINS, capacity
    rows = []
    receipt = compare(cache, tracks, territory, concordant=rows)
    repo = Path(__file__).resolve().parents[1]
    prior = repo / 'results/cmrg_control_concordance_20261219_run01/counts.json'
    if receipt != json.loads(prior.read_text()):
        raise ValueError('concordance changed')
    rows.sort(key=lambda r: len(r[3])-len(r[2]))
    regions = [f'{c}:{p-PAD}-{p+len(ref)-1+PAD}' for c,p,ref,_,_ in rows]
    cmd = f'{SAMTOOLS} faidx {FASTA} ' + ' '.join(regions)
    entries = subprocess.check_output([repo.parent/'tools/cluster.sh', cmd], text=True).split('>')[1:]
    if len(entries) != len(rows):
        raise ValueError('missing reference')
    masks = [intervals(cache/name) for name in ('HG002_GRCh38_CMRG_SV_v1.00.bed',
                                                 'HG002_GRCh38_v5.0q_stvar.benchmark.bed')]
    genes = intervals(territory)
    cuts = defaultdict(set)
    records = []
    for (c,p,ref,alt,group), region, entry in zip(rows,regions,entries):
        name, *lines = entry.splitlines()
        seq = ''.join(lines).upper()
        if name != region or len(seq) != 2*PAD+len(ref) or seq[PAD:PAD+len(ref)] != ref:
            raise ValueError(region)
        n = len(ref)-len(alt)
        prefix = 0
        while prefix < len(alt) and ref[prefix] == alt[prefix]:
            prefix += 1
        if ref[:prefix]+ref[prefix+n:] != alt:
            raise ValueError('complex allele')
        left, right = bounds(seq, PAD+prefix, n)
        lo, hi = left+p-1-PAD, right+p-1-PAD
        for x in range(lo, hi+1):
            cuts[c].update((x,x+n))
        masked = all(any(a <= lo-200 and hi+n+200 <= b for a,b in m[c]) for m in masks)
        span = next(((a,b) for a,b in genes[c] if a <= lo-2000 and hi+n+2000 <= b), None)
        records.append(dict(chrom=c, pos1=p, size=n, group=group, min_start0=lo,
                            max_start0=hi, masks=masked, territory=span,
                            window_sha256=hashlib.sha256(seq.encode()).hexdigest()))
    cuts = {c:sorted(xs) for c,xs in cuts.items()}
    hits = [track_hits(tracks/name,cuts) for name in
            ('GRCh38_AllTandemRepeats.bed.gz','GRCh38_segdups.bed.gz')]
    pool = defaultdict(dict)
    for r in records:
        c = r['chrom']
        starts = range(r['min_start0'], r['max_start0']+1)
        covered = hits[0][c] | hits[1][c]
        r['placements'] = len(starts)
        r['track_supported'] = sum(x in covered or x+r['size'] in covered for x in starts)
        if r['masks'] and r['territory'] and r['track_supported'] == len(starts):
            pool[c].setdefault(r['territory'],set()).add(BINS.index(r['group']))
    return dict(all_placement_assignments=capacity(pool), records=records)


if __name__ == '__main__':
    print(json.dumps(report(*map(Path,sys.argv[1:])), indent=2))
