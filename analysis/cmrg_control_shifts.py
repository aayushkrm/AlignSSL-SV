"""Audit equivalent pure-deletion starts in the concordant HG002 pool."""
from bisect import bisect_left
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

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


def placement_flags(x, size, masks, genes, covered):
    end = x + size
    masked = all(any(a <= x-200 and end+200 <= b for a,b in spans) for spans in masks)
    interior = any(a <= x-2000 and end+2000 <= b for a,b in genes)
    return masked, interior, x in covered or end in covered


def report(cache, tracks, territory, full=False):
    from cmrg_control_concordance import compare
    from cmrg_control_pairs import SAMTOOLS, FASTA
    from cmrg_control_capacity import BINS, capacity
    rows = []
    repo = Path(__file__).resolve().parents[1]
    if full:
        from cmrg_control_preflight import scan
        literal = []
        receipt = scan(cache, tracks, territory, literal_rows=literal)
        prior = repo / 'results/cmrg_control_preflight_20261219_run01/counts.json'
        for c,p,ref,alt,_,_ in literal:
            size = len(ref)-len(alt)
            rows.append((c,int(p),ref,alt,BINS[int(size >= 100)+int(size >= 500)]))
    else:
        receipt = compare(cache, tracks, territory, concordant=rows)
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
        if full:
            records[-1]['encoded_start0'] = p-1+prefix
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
        if full:
            flags = [placement_flags(x, r['size'], [m[c] for m in masks], genes[c], covered)
                     for x in starts]
            encoded = flags[starts.index(r['encoded_start0'])]
            r.update(encoded_masks=encoded[0], encoded_interior=encoded[1],
                     encoded_track=encoded[2], encoded_pass=all(encoded),
                     joint_pass=sum(map(all, flags)))
            continue
        if r['masks'] and r['territory'] and r['track_supported'] == len(starts):
            pool[c].setdefault(r['territory'],set()).add(BINS.index(r['group']))
    if full:
        for group, expected in receipt['encoded_placement_counts'].items():
            subset = [r for r in records if r['group'] == group]
            actual = dict(literal_gt=len(subset),
                          both_masks=sum(r['encoded_masks'] for r in subset),
                          interior=sum(r['encoded_masks'] and r['encoded_interior'] for r in subset),
                          either_cut_track=sum(r['encoded_pass'] for r in subset))
            if actual != expected:
                raise ValueError((group, actual, expected))
        return dict(records=records)
    return dict(all_placement_assignments=capacity(pool), records=records)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('inputs', type=Path, nargs=3)
    parser.add_argument('--full', action='store_true', help='Audit all literal preflight rows')
    args = parser.parse_args()
    print(json.dumps(report(*args.inputs, full=args.full), indent=2))
