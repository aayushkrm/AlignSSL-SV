"""Describe draft control supply at encoded placements, without any caller data."""
from collections import defaultdict
from pathlib import Path
import gzip
import hashlib
import json
import sys


def scan(cache, tracks, territory, *, selected_rows=None, literal_rows=None):
    hashes = {}

    def lines(path):
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as stream:
            yield from stream

    def intervals(path):
        result = defaultdict(list)
        for line in lines(path):
            if line.startswith("#"):
                continue
            chrom, a, b = line.split()[:3]
            a, b = int(a), int(b)
            items = result[chrom]
            if not 0 <= a < b or (items and a < items[-1][0]):
                raise ValueError(path)
            if items and a <= items[-1][1]:
                items[-1] = items[-1][0], max(b, items[-1][1])
            else:
                items.append((a, b))
        return result

    masks = [intervals(cache / name) for name in
             ("HG002_GRCh38_CMRG_SV_v1.00.bed", "HG002_GRCh38_v5.0q_stvar.benchmark.bed")]
    genes = intervals(territory)
    rows = []
    records = []
    sample = None
    for line in lines(cache / "HG002_GRCh38_CMRG_SV_v1.00.vcf.gz"):
        if line.startswith("#CHROM"):
            sample = line.split()[9:]
        if line.startswith("#"):
            continue
        if sample != ["HG002"]:
            raise ValueError("Unexpected sample")
        chrom, pos, _, ref, alt, _, filt, _, fmt, data = line.split()
        length = len(ref) - len(alt)
        if chrom not in {f"chr{i}" for i in range(1, 23)} or filt not in (".", "PASS"):
            continue
        if not 50 <= length <= 2000 or set(ref + alt) - set("ACGT"):
            continue
        gt = data.split(":")[fmt.split(":").index("GT")].replace("|", "/")
        if gt not in ("0/1", "1/0", "1/1"):
            continue
        prefix = 0
        while prefix < len(alt) and ref[prefix] == alt[prefix]:
            prefix += 1
        if not prefix or ref[prefix + length:] != alt[prefix:]:
            continue
        start = int(pos) - 1 + prefix
        end = start + length
        masked = all(any(a <= start - 200 and end + 200 <= b for a, b in m[chrom])
                     for m in masks)
        interior = any(a <= start - 2000 and end + 2000 <= b for a, b in genes[chrom])
        rows.append((chrom, start, end, length, masked, interior))
        records.append((chrom, pos, ref, alt, gt, filt))

    if literal_rows is not None:
        literal_rows.extend(records)

    hits = set()
    for name in ("GRCh38_AllTandemRepeats.bed.gz", "GRCh38_segdups.bed.gz"):
        track = intervals(tracks / name)
        for i, (chrom, start, end, *_) in enumerate(rows):
            if chrom not in track:
                raise ValueError(chrom)
            if any(a <= start < b or a <= end < b for a, b in track[chrom]):
                hits.add(i)
        del track

    if selected_rows is not None:
        selected_rows.extend(records[i] for i in sorted(hits) if all(rows[i][4:]))
    counts = {}
    for low, high in [(50, 99), (100, 499), (500, 2000)]:
        group = [i for i, row in enumerate(rows) if low <= row[3] <= high]
        masked = [i for i in group if rows[i][4]]
        interior = [i for i in masked if rows[i][5]]
        counts[f"{low}-{high}"] = dict(literal_gt=len(group), both_masks=len(masked),
                                      interior=len(interior), either_cut_track=len(hits.intersection(interior)))
    return dict(sha256=hashes, encoded_placement_counts=counts)


if __name__ == "__main__":
    print(json.dumps(scan(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))
