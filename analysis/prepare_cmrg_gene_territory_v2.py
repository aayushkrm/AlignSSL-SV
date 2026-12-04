#!/usr/bin/env python3
"""Build the final, hash-pinned CMRG gene territory from frozen receipts."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs/research/2026-11-22-cmrg-search-territory-protocol.md"
ROSTER = ROOT / "results/cmrg_gene_roster_20261122_run01/genes.tsv"
ROSTER_RECEIPT = ROOT / "results/cmrg_gene_roster_20261122_run01/receipt.json"
INITIAL_DIR = ROOT / "results/cmrg_gene_territory_20261122_run01"
INITIAL_RECEIPT = INITIAL_DIR / "receipt.json"
HISTORY_DIR = ROOT / "results/cmrg_gene_history_20261122_run01"
HISTORY_RECEIPT = HISTORY_DIR / "receipt.json"
INITIAL_SCRIPT = ROOT / "analysis/prepare_cmrg_gene_territory.py"
HISTORY_SCRIPT = ROOT / "analysis/check_cmrg_gene_history.py"

AUTOSOMES = {f"chr{i}" for i in range(1, 23)}
PAD = 2000
EXPECTED_RESOLVED = {
    "CIRH1A", "CYP2G1P", "DYX1C1", "HEATR2", "TCEB3C", "TMEM5", "TMEM8A", "TTC37",
}
EXPECTED_UNPLACED = {"CCL3L1", "CCL4L1", "GSTT1", "PRSS3P2", "TAS2R45"}
ATTRIBUTE = re.compile(r'(?:^|;\s*)(gene_id|gene_name) "([^"]+)"')

SOURCES = {
    "gencode": {
        "filename": "gencode.v46.annotation.gtf.gz",
        "url": "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_46/gencode.v46.annotation.gtf.gz",
        "max_bytes": 64 * 1024 * 1024,
        "hashes": {"md5": "68070e3c87f6a0e70af6e4ff4d55f61c",
                   "sha256": "82b0e52bc4956486528152e3850660b3c41767ab103d87949e41d38f92ef8b38"},
    },
    "reference_index": {
        "filename": "Homo_sapiens_assembly38.fasta.fai",
        "url": "https://storage.googleapis.com/gcp-public-data--broad-references/hg38/v0/Homo_sapiens_assembly38.fasta.fai",
        "max_bytes": 512 * 1024,
        "hashes": {"sha256": "edefd93c489dc1baefad312f40388089f8db5cf6dcc3ba0955669ead274e8b6b"},
    },
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(name, condition, evidence):
    require(condition, f"Validation failed: {name}: {evidence}")
    return {"check": name, "passed": True, "evidence": evidence}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def acquire_source(cache, name):
    spec = SOURCES[name]
    path = cache / spec["filename"]
    if not path.exists():
        request = Request(spec["url"], headers={"User-Agent": "cmrg-gene-territory-v2/1.0"})
        with urlopen(request, timeout=180) as response:
            data = response.read(spec["max_bytes"] + 1)
        require(len(data) <= spec["max_bytes"], f"Source exceeds size limit: {spec['url']}")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
    data = path.read_bytes()
    require(len(data) <= spec["max_bytes"], f"Cached source exceeds size limit: {path}")
    actual = {algorithm: hashlib.new(algorithm, data).hexdigest() for algorithm in spec["hashes"]}
    require(actual == spec["hashes"], f"Pinned source hash mismatch for {path.name}: {actual}")
    return path, {
        "path": spec["filename"], "url": spec["url"], "bytes": len(data),
        "hashes": actual, "verified_hashes": spec["hashes"],
    }


def read_lengths(path):
    lengths = {}
    all_names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        require(len(fields) >= 2, f"Malformed FAI line: {line[:100]}")
        name, length = fields[0], int(fields[1])
        require(name not in all_names and length > 0, f"Duplicate or invalid FAI entry: {name}")
        all_names.add(name)
        if name in AUTOSOMES:
            lengths[name] = length
    require(set(lengths) == AUTOSOMES, "FAI must contain exactly chr1 through chr22")
    return lengths


def read_candidates(gtf_path, wanted, lengths):
    candidates = defaultdict(set)
    with gzip.open(gtf_path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t", 8)
            require(len(fields) == 9, "Malformed GTF row")
            chrom, _, feature, start_text, end_text, _, _, _, attributes = fields
            if feature != "gene" or chrom not in AUTOSOMES:
                continue
            attrs = dict(ATTRIBUTE.findall(attributes))
            symbol = attrs.get("gene_name")
            if symbol not in wanted:
                continue
            gene_id = attrs.get("gene_id")
            require(gene_id is not None, f"Missing gene_id for {symbol}")
            start, end = int(start_text) - 1, int(end_text)
            require(0 <= start < end <= lengths[chrom],
                    f"Out-of-bounds GTF coordinates for {symbol}: {chrom}:{start}-{end}")
            candidates[symbol].add((gene_id, chrom, start, end))
    return candidates


def read_roster(path):
    rows = list(csv.DictReader(path.read_text(encoding="utf-8").splitlines(), delimiter="\t"))
    require(rows and "gene" in rows[0], "Roster must have a gene column")
    genes = [row["gene"] for row in rows]
    require(len(genes) == 395 and len(set(genes)) == 395, "Roster must have 395 distinct gene names")
    return genes


def normalize_matches(matches):
    return sorted(tuple(item) for item in matches)


def chrom_key(chrom):
    return int(chrom.removeprefix("chr"))


def merge_intervals(intervals):
    merged = []
    for chrom, start, end in sorted(intervals, key=lambda row: (chrom_key(row[0]), row[1], row[2])):
        if merged and chrom == merged[-1][0] and start <= merged[-1][2]:
            old_chrom, old_start, old_end = merged[-1]
            merged[-1] = (old_chrom, old_start, max(old_end, end))
        else:
            merged.append((chrom, start, end))
    return merged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True,
                        help="Cache for the hash-pinned GENCODE GTF and hg38 FAI")
    parser.add_argument("--out", type=Path, required=True,
                        help="New output directory; an existing directory is never overwritten")
    args = parser.parse_args()
    cache = args.cache.expanduser().resolve()
    output = args.out.expanduser().resolve()

    initial = load_json(INITIAL_RECEIPT)
    history = load_json(HISTORY_RECEIPT)
    roster_receipt = load_json(ROSTER_RECEIPT)
    roster_bytes = ROSTER.read_bytes()
    initial_bytes = INITIAL_RECEIPT.read_bytes()
    history_bytes = HISTORY_RECEIPT.read_bytes()
    initial_sha = sha256_bytes(initial_bytes)
    history_sha = sha256_bytes(history_bytes)
    roster_sha = sha256_bytes(roster_bytes)

    inputs = []
    inputs.append(check("roster hash", roster_sha == roster_receipt["genes_tsv_sha256"],
                        {"sha256": roster_sha, "expected": roster_receipt["genes_tsv_sha256"]}))
    inputs.append(check("frozen exact-name receipt link",
                        initial_sha == history["initial_receipt_sha256"],
                        {"sha256": initial_sha, "history_expected": history["initial_receipt_sha256"]}))
    inputs.append(check("prior exact-name analysis script hash",
                        sha256_file(INITIAL_SCRIPT) == initial["script_sha256"],
                        {"sha256": sha256_file(INITIAL_SCRIPT), "expected": initial["script_sha256"]}))
    inputs.append(check("prior gene-history analysis script hash",
                        sha256_file(HISTORY_SCRIPT) == history["script_sha256"],
                        {"sha256": sha256_file(HISTORY_SCRIPT), "expected": history["script_sha256"]}))
    inputs.append(check("pinned protocol is present", PROTOCOL.is_file(),
                        {"path": str(PROTOCOL), "sha256": sha256_file(PROTOCOL)}))

    require(set(initial["sources"]) == set(SOURCES), "Unexpected source keys in exact-name receipt")
    for name, spec in SOURCES.items():
        prior_source = initial["sources"][name]
        require(prior_source["url"] == spec["url"], f"Frozen source URL changed for {name}")
        require(prior_source["sha256"] == spec["hashes"]["sha256"],
                f"Frozen source SHA256 differs from expected pin for {name}")

    cache.mkdir(parents=True, exist_ok=True)
    source_paths = {}
    sources = {}
    for name in SOURCES:
        source_paths[name], sources[name] = acquire_source(cache, name)
    inputs.append(check("pinned GENCODE source hash", sources["gencode"]["hashes"] == SOURCES["gencode"]["hashes"],
                        sources["gencode"]["hashes"]))
    inputs.append(check("pinned reference-index hash",
                        sources["reference_index"]["hashes"] == SOURCES["reference_index"]["hashes"],
                        sources["reference_index"]["hashes"]))

    for filename, digest in initial["bed_sha256"].items():
        old_path = INITIAL_DIR / filename
        actual = sha256_file(old_path)
        inputs.append(check(f"preserved prior artifact hash: {filename}", actual == digest,
                            {"sha256": actual, "expected": digest}))

    lengths = read_lengths(source_paths["reference_index"])
    roster = read_roster(ROSTER)
    initial_rows = initial["rows"]
    require([row["gene"] for row in initial_rows] == roster,
            "Exact-name receipt roster differs from the frozen roster")
    initial_by_gene = {row["gene"]: row for row in initial_rows}
    pending = {gene for gene, row in initial_by_gene.items() if row["status"] != "placed"}
    require(len(pending) == 13 and initial["status_counts"] == {"placed": 382, "no_match": 12, "multi_match": 1},
            "Frozen exact-name receipt does not have the expected 382/13 split")

    history_items = history["items"]
    history_by_gene = {item["gene"]: item for item in history_items}
    resolved_genes = {gene for gene, item in history_by_gene.items() if item["status"] == "resolved"}
    unplaced_genes = {gene for gene, item in history_by_gene.items() if item["status"] != "resolved"}
    require(len(history_items) == 13 and resolved_genes == EXPECTED_RESOLVED and
            unplaced_genes == EXPECTED_UNPLACED and set(history_by_gene) == pending,
            "Gene-history receipt does not match the frozen 8 resolved and 5 unplaced set")
    require(history["counts"] == {"unresolved": 5, "resolved": 8},
            "Gene-history receipt status counts do not match its 13 frozen items")

    wanted_symbols = set(roster)
    wanted_symbols.update(item["qualifying_approved_records"][0]["symbol"]
                          for item in history_items if item["status"] == "resolved")
    candidates = read_candidates(source_paths["gencode"], wanted_symbols, lengths)

    for row in initial_rows:
        found = sorted(candidates.get(row["gene"], set()))
        frozen = normalize_matches(row["matches"])
        expected_status = "placed" if len(found) == 1 else "multi_match" if found else "no_match"
        require(found == frozen and expected_status == row["status"],
                f"Exact-name GENCODE v46 coordinates changed for {row['gene']}: {found} != {frozen}")
    inputs.append(check("all 395 exact-name calls and coordinates reproduce",
                        True, {"placed": 382, "no_match": 12, "multi_match": 1,
                               "source": sources["gencode"]["hashes"]["sha256"]}))

    resolved = {}
    for item in history_items:
        gene = item["gene"]
        frozen_initial = initial_by_gene[gene]
        require(item["initial_status"] == frozen_initial["status"] and
                normalize_matches(item["initial_matches"]) == normalize_matches(frozen_initial["matches"]),
                f"History receipt has stale exact-name evidence for {gene}")
        if item["status"] != "resolved":
            require(gene in EXPECTED_UNPLACED and frozen_initial["status"] == "no_match" and
                    not item["qualifying_approved_records"] and not item["gencode_matches"],
                    f"Unplaced record has unexpected qualifying evidence: {gene}")
            continue

        approvals = item["qualifying_approved_records"]
        require(len(approvals) == 1, f"Expected one approved history record for {gene}")
        approval = approvals[0]
        require(approval.get("status") == "Approved" and approval.get("ensembl_gene_id"),
                f"Resolved record is not an approved record with an Ensembl ID: {gene}")
        stable_id = approval["ensembl_gene_id"].split(".", 1)[0]
        if frozen_initial["status"] == "multi_match":
            require(approval["symbol"] == gene and approval in item["hgnc_symbol"]["records"],
                    f"Multi-match resolution is not an exact current-symbol record: {gene}")
            options = frozen_initial["matches"]
            resolution = "HGNC_current_symbol_id"
        else:
            require(frozen_initial["status"] == "no_match" and
                    gene in (approval.get("prev_symbol") or []) and
                    approval in item["hgnc_previous_symbol"]["records"],
                    f"Previous-symbol resolution lacks exact HGNC history for {gene}")
            options = sorted(candidates.get(approval["symbol"], set()))
            resolution = "HGNC_previous_symbol_id"
        chosen = [tuple(match) for match in options
                  if str(match[0]).split(".", 1)[0] == stable_id]
        historical = normalize_matches(item["gencode_matches"])
        require(len(chosen) == 1 and chosen == historical,
                f"Ensembl stable ID does not identify one matching GENCODE interval for {gene}")
        gene_id, chrom, start, end = chosen[0]
        require(start >= 0 and end > start and end <= lengths[chrom],
                f"Resolved source coordinates are out of chromosome bounds for {gene}")
        resolved[gene] = {
            "gene_id": gene_id, "chrom": chrom, "start": start, "end": end,
            "annotation_symbol": approval["symbol"], "resolution": resolution,
        }

    inputs.append(check("eight history mappings satisfy HGNC and GENCODE rules",
                        len(resolved) == 8, {"resolved": sorted(resolved),
                                             "unplaced": sorted(unplaced_genes)}))

    placements = {}
    for gene in roster:
        exact = initial_by_gene[gene]
        if exact["status"] == "placed":
            gene_id, chrom, start, end = exact["matches"][0]
            placements[gene] = {
                "gene": gene, "annotation_symbol": gene, "gene_id": gene_id,
                "chrom": chrom, "source_start": start, "source_end": end,
                "resolution": "exact_name",
            }
        elif gene in resolved:
            match = resolved[gene]
            placements[gene] = {
                "gene": gene, "annotation_symbol": match["annotation_symbol"],
                "gene_id": match["gene_id"], "chrom": match["chrom"],
                "source_start": match["start"], "source_end": match["end"],
                "resolution": match["resolution"],
            }

    require(len(placements) == 390 and set(placements) == set(roster) - EXPECTED_UNPLACED,
            "Final placement set must contain 382 exact matches and 8 approved mappings")
    gene_rows = []
    for gene in roster:
        if gene not in placements:
            continue
        row = placements[gene]
        chrom, source_start, source_end = row["chrom"], row["source_start"], row["source_end"]
        start = max(source_start - PAD, 0)
        end = min(source_end + PAD, lengths[chrom])
        require(0 <= start < end <= lengths[chrom], f"Invalid padded territory for {gene}")
        gene_rows.append((chrom, start, end, gene, row["annotation_symbol"],
                          row["gene_id"], row["resolution"]))

    union_rows = merge_intervals([row[:3] for row in gene_rows])
    unplaced_rows = [(gene, "no_match", "unresolved",
                      "No qualifying approved HGNC history mapping identifies one compatible GENCODE v46 autosomal gene interval.")
                     for gene in roster if gene in EXPECTED_UNPLACED]

    require(not output.exists(), f"Output directory already exists; refusing to overwrite: {output}")
    output.mkdir(parents=True, exist_ok=False)
    bed_path = output / "gene_intervals.bed"
    territory_path = output / "territory.bed"
    unplaced_path = output / "unplaced.tsv"
    with bed_path.open("x", encoding="utf-8", newline="") as stream:
        for row in gene_rows:
            stream.write("\t".join(map(str, row)) + "\n")
    with territory_path.open("x", encoding="utf-8", newline="") as stream:
        for row in union_rows:
            stream.write("\t".join(map(str, row)) + "\n")
    with unplaced_path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("gene", "initial_status", "history_status", "reason"))
        writer.writerows(unplaced_rows)

    written_gene_rows = []
    for line in bed_path.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        require(len(fields) == 7, "Malformed generated gene BED row")
        chrom, start, end, gene, annotation_symbol, gene_id, resolution = fields
        written_gene_rows.append((chrom, int(start), int(end), gene, annotation_symbol, gene_id, resolution))
    require(written_gene_rows == gene_rows and len(written_gene_rows) == 390,
            "Generated individual BED does not match the validated placements")
    coordinate_checks = []
    for row in written_gene_rows:
        chrom, start, end, gene, annotation_symbol, gene_id, resolution = row
        raw = placements[gene]
        expected_start = max(raw["source_start"] - PAD, 0)
        expected_end = min(raw["source_end"] + PAD, lengths[chrom])
        coordinate_checks.append(start == expected_start and end == expected_end and
                                 0 <= start < end <= lengths[chrom])
    require(all(coordinate_checks), "Generated padded BED coordinates failed source and bounds checks")

    written_union = []
    for line in territory_path.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        require(len(fields) == 3, "Malformed generated union BED row")
        written_union.append((fields[0], int(fields[1]), int(fields[2])))
    require(written_union == merge_intervals([row[:3] for row in written_gene_rows]),
            "Generated territory union differs from individual gene intervals")
    with unplaced_path.open(encoding="utf-8", newline="") as stream:
        unplaced_check_rows = list(csv.DictReader(stream, delimiter="\t"))
    require([row["gene"] for row in unplaced_check_rows] == [gene for gene in roster if gene in EXPECTED_UNPLACED],
            "Generated unplaced list differs from the five frozen unresolved names")

    README = output / "README.md"
    resolved_lines = ", ".join(f"{gene} → {resolved[gene]['annotation_symbol']}" for gene in roster if gene in resolved)
    unplaced_lines = ", ".join(gene for gene in roster if gene in EXPECTED_UNPLACED)
    readme_text = f"""# Final CMRG gene territory v2

This output applies the frozen exact-name receipt and the retained HGNC gene-history receipt to the 395-name CMRG roster. It uses GENCODE v46 gene features on chr1–chr22 and the pinned hg38 FASTA index. It does not use reads, truth VCFs, or variant coordinates.

## Placement

- 382 names have one exact GENCODE symbol match.
- 8 names have one approved HGNC mapping whose Ensembl stable ID selects one compatible GENCODE interval: {resolved_lines}.
- 5 names remain unplaced: {unplaced_lines}.
- Total: 390 individual gene intervals. The separate territory BED contains {len(union_rows)} merged intervals spanning {sum(end - start for _, start, end in union_rows):,} bases.

The protocol requires the exact previous symbol to appear in an approved HGNC history record and the Ensembl stable gene ID (version suffix ignored) to identify one compatible GENCODE interval. For the one exact-name multi-match, the approved current-symbol Ensembl ID must select one of the recorded candidates. The five remaining names do not satisfy these rules and are listed in `unplaced.tsv`.

## Coordinates and files

GENCODE start coordinates are converted from 1-based inclusive to 0-based half-open. Each gene interval is expanded by 2,000 bp on both sides and clipped to the chromosome length in the pinned FAI.

- `gene_intervals.bed`: one row per placed roster name; columns are chromosome, start, end, roster name, GENCODE symbol, Ensembl gene ID, and resolution rule.
- `territory.bed`: merged 0-based half-open territory intervals.
- `unplaced.tsv`: the five names excluded from territory.
- `validation.json`: input and output validation checks.
- `receipt.json`: source, input, script, count, coordinate, and output hashes.

## Reproduce

Run from the repository root:

```sh
python3 analysis/prepare_cmrg_gene_territory_v2.py \\
  --cache /path/to/source-cache \\
  --out results/cmrg_gene_territory_20261205_run01
```

The script downloads either pinned source only when it is absent from the cache. It verifies the recorded GENCODE MD5 and SHA256 and the FAI SHA256 before reading them. It refuses to overwrite an existing output directory.
"""
    README.write_text(readme_text, encoding="utf-8")

    checks = inputs + [
        check("final placement count", len(written_gene_rows) == 390,
              {"exact_name": 382, "history_resolved": 8, "total": len(written_gene_rows)}),
        check("unplaced roster names", [row["gene"] for row in unplaced_check_rows] ==
              [gene for gene in roster if gene in EXPECTED_UNPLACED],
              {"names": [row["gene"] for row in unplaced_check_rows], "count": len(unplaced_check_rows)}),
        check("0-based half-open padded coordinate bounds", all(coordinate_checks),
              {"checked_gene_intervals": len(coordinate_checks), "padding_bp": PAD,
               "clipped_to_fai": True}),
        check("union reproduces individual intervals", written_union ==
              merge_intervals([row[:3] for row in written_gene_rows]),
              {"individual_intervals": len(written_gene_rows), "union_intervals": len(written_union),
               "union_bases": sum(end - start for _, start, end in written_union)}),
    ]
    validation = {
        "status": "passed", "checks_passed": len(checks), "checks_failed": 0,
        "checks": checks,
    }
    validation_path = output / "validation.json"
    validation_path.write_text(json.dumps(validation, indent=2) + "\n", encoding="utf-8")

    output_files = [bed_path, territory_path, unplaced_path, README, validation_path]
    receipt = {
        "analysis": "final_cmrg_gene_territory_v2",
        "protocol": {"path": str(PROTOCOL.relative_to(ROOT)), "sha256": sha256_file(PROTOCOL)},
        "script": {"path": str(Path(__file__).resolve().relative_to(ROOT)), "sha256": sha256_file(Path(__file__))},
        "inputs": {
            "roster": {"path": str(ROSTER.relative_to(ROOT)), "sha256": roster_sha},
            "roster_receipt": {"path": str(ROSTER_RECEIPT.relative_to(ROOT)), "sha256": sha256_file(ROSTER_RECEIPT)},
            "prior_exact_name_receipt": {"path": str(INITIAL_RECEIPT.relative_to(ROOT)), "sha256": initial_sha},
            "prior_exact_name_script": {"path": str(INITIAL_SCRIPT.relative_to(ROOT)), "sha256": sha256_file(INITIAL_SCRIPT)},
            "prior_exact_name_beds": {name: digest for name, digest in initial["bed_sha256"].items()},
            "gene_history_receipt": {"path": str(HISTORY_RECEIPT.relative_to(ROOT)), "sha256": history_sha},
            "gene_history_script": {"path": str(HISTORY_SCRIPT.relative_to(ROOT)), "sha256": sha256_file(HISTORY_SCRIPT)},
            "sources": sources,
        },
        "coordinates": {
            "reference": "GRCh38/hg38", "feature": "GENCODE v46 autosomal gene",
            "input_gtf": "1-based inclusive", "output_bed": "0-based half-open",
            "padding_each_side_bp": PAD, "chromosome_bounds_source": SOURCES["reference_index"]["filename"],
        },
        "counts": {
            "roster_names": len(roster), "exact_name_placed": 382,
            "history_resolved": len(resolved), "placed_total": len(written_gene_rows),
            "unplaced_total": len(unplaced_check_rows), "unplaced_names": [row["gene"] for row in unplaced_check_rows],
            "individual_intervals": len(written_gene_rows), "union_intervals": len(written_union),
            "union_bases": sum(end - start for _, start, end in written_union),
        },
        "resolution_map": [
            {"roster_name": gene, "annotation_symbol": resolved[gene]["annotation_symbol"],
             "ensembl_gene_id": resolved[gene]["gene_id"], "method": resolved[gene]["resolution"]}
            for gene in roster if gene in resolved
        ],
        "outputs": {path.name: {"sha256": sha256_file(path), "bytes": path.stat().st_size}
                    for path in output_files},
        "validation": {"path": validation_path.name, "status": "passed",
                       "checks_passed": len(checks), "checks_failed": 0},
    }
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "counts": receipt["counts"],
                      "validation": receipt["validation"]}, indent=2))


if __name__ == "__main__":
    main()
