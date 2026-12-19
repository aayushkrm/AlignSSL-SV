"""Exact single-read feasibility on reference-derived deletion alleles."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

COMPLEMENT = str.maketrans('ACGT', 'TGCA')


def diagnostic(seq, lo, hi, size, length=151):
    """Count starts crossing all equivalent cuts with at least one base per side."""
    if not (0 < lo <= hi < len(seq)-size and size > 0 and length >= 2):
        raise ValueError('invalid interval')
    if lo < length-1 or hi+size+length-1 > len(seq):
        raise ValueError('insufficient flank')
    if set(seq)-set('ACGT'):
        raise ValueError('ambiguous reference')
    alt = seq[:lo]+seq[lo+size:]
    if alt != seq[:hi]+seq[hi+size:]:
        raise ValueError('inconsistent placements')
    starts = range(hi-length+1, lo)
    absent = []
    for start in starts:
        read = alt[start:start+length]
        if read not in seq and read.translate(COMPLEMENT)[::-1] not in seq:
            absent.append(start-lo)
    return dict(crossing_starts=len(starts), absent_starts=len(absent),
                best_min_flank=max((min(-x, x+length-(hi-lo)) for x in absent), default=0))


def report(cache, queries=None):
    from cmrg_control_pairs import FASTA, SAMTOOLS
    from cmrg_control_shifts import bounds, PAD
    repo = Path(__file__).resolve().parents[1]
    source = repo/'results/cmrg_control_full_shifts_20261219_run01/placements.json'
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != '1d79a4fc9b6f450b6b74bc0f5202d1b34febe8cfe11c6bce883e77ca2b405ffc':
        raise ValueError('placement receipt changed')
    rows = json.loads(raw)['records']
    lengths = {}
    with gzip.open(cache/'HG002_GRCh38_CMRG_SV_v1.00.vcf.gz', 'rt') as stream:
        for line in stream:
            if not line.startswith('#'):
                c,p,_,ref,alt = line.split()[:5]
                lengths[c,int(p),len(ref)-len(alt)] = len(ref)
    regions = []
    for r in rows:
        c,p = r['chrom'],r['pos1']
        regions.append(f'{c}:{p-PAD}-{p+lengths[c,p,r["size"]]-1+PAD}')
    cmd = f'{SAMTOOLS} faidx {FASTA} ' + ' '.join(regions)
    entries = subprocess.check_output([repo.parent/'tools/cluster.sh', cmd], text=True).split('>')[1:]
    if len(entries) != len(rows):
        raise ValueError('missing reference')
    out = []
    for r,region,entry in zip(rows,regions,entries):
        name,*lines = entry.splitlines()
        seq = ''.join(lines).upper()
        if name != region or hashlib.sha256(seq.encode()).hexdigest() != r['window_sha256']:
            raise ValueError(region)
        offset = r['pos1']-1-PAD
        lo,hi = bounds(seq, r['encoded_start0']-offset, r['size'])
        if (lo+offset, hi+offset) != (r['min_start0'],r['max_start0']):
            raise ValueError('shift mismatch')
        if queries is not None:
            alt = seq[:lo]+seq[lo+r['size']:]
            for start in range(hi-150, lo):
                read = alt[start:start+151]
                queries.write(f'{len(out)} {start-lo} {read}\n')
        out.append(dict(chrom=r['chrom'], pos1=r['pos1'], size=r['size'],
                        possible=r['joint_pass']>0, stable=r['joint_pass']==r['placements'],
                        **diagnostic(seq,lo,hi,r['size'])))
    return out


if __name__ == '__main__':
    print(json.dumps(report(Path(sys.argv[1])), indent=2))
