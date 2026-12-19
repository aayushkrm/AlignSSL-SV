"""Exact VCF representation and unphased dosage check on the preflight rows."""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys

from cmrg_control_preflight import scan


def compare(cache, tracks, territory, concordant=None):
    rows = []
    receipt = scan(cache, tracks, territory, selected_rows=rows)
    prior = Path(__file__).resolve().parents[1] / "results/cmrg_control_preflight_20261219_run01/counts.json"
    if receipt != json.loads(prior.read_text()):
        raise ValueError("Preflight input or result changed")
    source = cache / "HG002_GRCh38_v5.0q_stvar.vcf.gz"
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != "d66b2d2496ff5418763813d3195599007dbff950514d10e5bc27b6c8b76e34b8":
        raise ValueError("Unexpected v5.0q bytes")
    keys = Counter(row[:4] for row in rows)
    matches = defaultdict(list)
    sample = None
    with gzip.open(source, "rt") as stream:
        for line in stream:
            if line.startswith("#CHROM"):
                sample = line.split()[9:]
            if line.startswith("#"):
                continue
            if sample != ["HG002"]:
                raise ValueError("Expected HG002")
            chrom, pos, _, ref, alt, _, filt, _, fmt, data = line.split()
            key = chrom, pos, ref, alt
            if key in keys:
                fields = dict(zip(fmt.split(":"), data.split(":")))
                matches[key].append((filt, fields.get("GT", ".").replace("|", "/")))
    counts = defaultdict(Counter)
    for chrom, pos, ref, alt, gt, filt in rows:
        key = chrom, pos, ref, alt
        found = matches[key]
        size = len(ref) - len(alt)
        group = "50-99" if size < 100 else "100-499" if size < 500 else "500-2000"
        if keys[key] != 1 or len(found) > 1:
            status = "duplicate"
        elif not found:
            status = "no_identical_record"
        else:
            other_filter, other_gt = found[0]
            if other_filter not in (".", "PASS"):
                status = "filtered"
            elif other_gt not in ("0/0", "0/1", "1/0", "1/1"):
                status = "unresolved_gt"
            else:
                status = "same_dosage" if sorted(gt) == sorted(other_gt) else "different_dosage"
            status += f" CMRG={filt} v5.0q={other_filter}"
        counts[group][status] += 1
        if concordant is not None and status.startswith("same_dosage "):
            concordant.append((chrom, int(pos), ref, alt, group))
    return dict(v5_sha256=digest, rows=len(rows), counts=counts)


if __name__ == "__main__":
    print(json.dumps(compare(*map(Path, sys.argv[1:])), sort_keys=True, indent=2))
