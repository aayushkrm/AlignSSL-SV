"""Compare recorded local GT columns. No phase linkage across files or windows.

Coordinates are one-based and inclusive. Uncalled sequence uses the reference.
Equality describes only the selected records, not benchmark completeness.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
from typing import NamedTuple

if __package__:
    from . import cmrg_control_pairs as pairs
else:
    import cmrg_control_pairs as pairs


SOURCES = (
    ('HG002_GRCh38_CMRG_SV_v1.00.vcf.gz',
     '06a8740ad93dd0ede325fcf04c85f687a835699da715c72bdcfade5d588fd19e'),
    ('HG002_GRCh38_v5.0q_stvar.vcf.gz',
     'd66b2d2496ff5418763813d3195599007dbff950514d10e5bc27b6c8b76e34b8'),
)
BASES = set('ACGT')


class Record(NamedTuple):
    pos: int
    ref: str
    alt: str
    gt: str
    filt: str = '.'
    ps: str = '.'
    info_end: int = 0

    @property
    def end(self):
        return max(self.info_end, self.pos + len(self.ref) - 1)


def collect(path, windows):
    groups = [[] for _ in windows]
    targets = {chrom.encode(): (i, start, end)
               for i, (chrom, start, end) in enumerate(windows)}
    with gzip.open(path, 'rb') as stream:
        for line in stream:
            chrom, _, rest = line.partition(b'\t')
            if chrom not in targets:
                continue
            i, start, end = targets[chrom]
            raw_pos, _, tail = rest.partition(b'\t')
            pos = int(raw_pos)
            if pos > end:
                continue
            _, ref, alt, _, filt, info, fmt, sample = tail.decode().rstrip().split('\t')
            span = pos + len(ref) - 1
            for field in info.split(';'):
                if field.startswith('END='):
                    span = int(field[4:])
            if max(span, pos + len(ref) - 1) >= start:
                data = dict(zip(fmt.split(':'), sample.split(':')))
                groups[i].append(Record(pos, ref, alt, data.get('GT', '.'), filt,
                                        data.get('PS', '.'), span))
    return groups


def reconstruct(seq, start, records):
    """Apply whole alleles per local column. Never clip a crossing edit."""
    edits = [[], []]
    phase_sets = set()
    for row in sorted(records):
        at = row.pos - start
        if at < 0 or row.end >= start + len(seq):
            raise ValueError(f'boundary crossing at {row.pos}')
        if row.info_end and row.info_end != row.pos + len(row.ref) - 1:
            raise ValueError(f'inconsistent END at {row.pos}')
        if row.filt not in ('.', 'PASS'):
            raise ValueError(f'filtered at {row.pos}')
        if not row.ref or set(row.ref) - BASES or seq[at:at+len(row.ref)] != row.ref:
            raise ValueError(f'REF mismatch at {row.pos}')
        alleles = [row.ref, *row.alt.split(',')]
        if any(a != '*' and (not a or set(a) - BASES) for a in alleles):
            raise ValueError(f'unsupported ALT at {row.pos}')
        gt = row.gt.split('|')
        if len(gt) != 2 or any(not a.isdecimal() or int(a) >= len(alleles) for a in gt):
            raise ValueError(f'unresolved GT at {row.pos}')
        if gt[0] != gt[1]:
            phase_sets.add(row.ps)
            if len(phase_sets) > 1:
                raise ValueError('multiple phase sets')
        for column, index in enumerate(gt):
            alt = alleles[int(index)]
            if alt == '*':
                # Only a prior prefix-anchored deletion can explain this marker.
                if edits[column]:
                    left, right, replacement = edits[column][-1]
                    if (seq[left:right].startswith(replacement)
                            and left + len(replacement) <= at
                            and at + len(row.ref) <= right):
                        continue
                raise ValueError(f'unresolved spanning deletion at {row.pos}')
            if int(index):
                edits[column].append((at, at + len(row.ref), alt))

    result = []
    for column in edits:
        cursor = 0
        chunks = []
        for at, stop, alt in column:
            if at < cursor:
                raise ValueError(f'overlapping edits at {start + at}')
            chunks.extend((seq[cursor:at], alt))
            cursor = stop
        result.append(''.join(chunks) + seq[cursor:])
    return result


def evaluate(seq, start, groups):
    result = dict(positions=[[r.pos for r in rows] for rows in groups],
                  same_diploid=None, matching_orders=None)
    try:
        left, right = [reconstruct(seq, start, rows) for rows in groups]
    except ValueError as error:
        return dict(result, uncertainty=str(error))
    orders = [name for name, ordered in (('direct', right), ('swapped', right[::-1]))
              if left == ordered]
    result.update(same_diploid=bool(orders), matching_orders=orders,
                  equal_columns=[[a == b for b in right] for a in left],
                  net_deletion_bp=[[len(seq)-len(h) for h in side] for side in (left, right)])
    return result


def compare(cache, targets=pairs.PAIRS):
    if len({c for c, _, _ in targets}) != len(targets):
        raise ValueError("expected one window per chromosome")
    paths = [Path(cache) / name for name, _ in SOURCES]
    focal = [pairs.load(path, column, digest, targets)
             for column, (path, (_, digest)) in enumerate(zip(paths, SOURCES), 1)]
    windows = [(c, p-200, max(p+len(a[0]), q+len(b[0]))+199)
               for (c, p, q), a, b in zip(targets, *focal)]
    regions = [f'{c}:{start}-{end}' for c, start, end in windows]
    helper = Path(__file__).resolve().parents[2] / 'tools/cluster.sh'
    command = f'{pairs.SAMTOOLS} faidx {pairs.FASTA} ' + ' '.join(regions)
    output = subprocess.check_output([helper, command], text=True)
    entries = output.split('>')[1:]
    if len(entries) != len(regions):
        raise ValueError('incorrect faidx record count')
    tables = [collect(path, windows) for path in paths]
    results = []
    for i, (region, entry, groups) in enumerate(zip(regions, entries, zip(*tables))):
        name, *lines = entry.splitlines()
        seq = ''.join(lines).upper()
        _, start, end = windows[i]
        if name != region or len(seq) != end-start+1 or set(seq) - BASES:
            raise ValueError(region)
        core = [[r for r in rows if r.end >= start+200 and r.pos <= end-200]
                for rows in groups]
        results.append(dict(region=region, positions=targets[i][1:],
                            gt=[side[i][2] for side in focal],
                            reference_sha256=hashlib.sha256(seq.encode()).hexdigest(),
                            core=evaluate(seq[200:-200], start+200, core),
                            padded=evaluate(seq, start, groups)))
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache")
    parser.add_argument("--dosage-conflict", action="store_true",
                        help="Check the chr16 dosage conflict alone")
    args = parser.parse_args()
    targets = [('chr16', 30749040, 30749040)] if args.dosage_conflict else pairs.PAIRS
    print(json.dumps(compare(args.cache, targets), indent=2))
