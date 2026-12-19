"""Count feasible territory/bin assignments without choosing any controls."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

BINS = ('50-99', '100-499', '500-2000')
QUOTA = (3, 4, 3)


def capacity(pool, quota=QUOTA):
    """Multiply chromosome counts, truncating at two intervals per chromosome."""
    zero = (0,) * len(quota)
    total = Counter({zero: 1})
    for intervals in pool.values():
        local = Counter({zero: 1})
        for options in intervals.values():
            before = local.copy()
            for state, count in before.items():
                if sum(state) >= 2:
                    continue
                for i in set(options):
                    updated = list(state)
                    updated[i] += 1
                    local[tuple(updated)] += count
        merged = Counter()
        for a, n in total.items():
            for b, m in local.items():
                state = tuple(x+y for x, y in zip(a, b))
                if all(x <= cap for x, cap in zip(state, quota)):
                    merged[state] += n*m
        total = merged
    return total[quota]


def report(cache, tracks, territory):
    from cmrg_control_concordance import compare
    rows = []
    receipt = compare(cache, tracks, territory, concordant=rows)
    prior = Path(__file__).resolve().parents[1] / 'results/cmrg_control_concordance_20261219_run01/counts.json'
    if receipt != json.loads(prior.read_text()):
        raise ValueError('concordance changed')
    spans = defaultdict(list)
    for line in territory.read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        chrom, a, b = line.split()[:3]
        spans[chrom].append((int(a), int(b)))
    pool = defaultdict(dict)
    for chrom, pos, ref, alt, group in rows:
        prefix = 0
        while prefix < len(alt) and ref[prefix] == alt[prefix]:
            prefix += 1
        start = pos - 1 + prefix
        end = start + len(ref) - len(alt)
        interval, = [(a,b) for a,b in spans[chrom] if a <= start-2000 and end+2000 <= b]
        pool[chrom].setdefault(interval, set()).add(BINS.index(group))
    counts = {}
    for i, label in enumerate(BINS):
        relevant = [(c,k) for c,d in pool.items() for k,v in d.items() if i in v]
        counts[label] = dict(intervals=len(relevant), chromosomes=len(set(c for c,k in relevant)))
    losses = []
    for chrom, intervals in pool.items():
        for key in intervals:
            reduced = dict(pool)
            reduced[chrom] = {k:v for k,v in intervals.items() if k != key}
            losses.append(capacity(reduced))
    return dict(rows=len(rows), intervals=len(losses), bins=counts,
                assignments=capacity(pool), minimum_after_one_interval_loss=min(losses))


if __name__ == '__main__':
    print(json.dumps(report(*map(Path, sys.argv[1:])), indent=2))
