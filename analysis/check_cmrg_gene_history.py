#!/usr/bin/env python3
"""Check unresolved CMRG gene symbols against HGNC and frozen GENCODE."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

from prepare_cmrg_gene_territory import AUTOSOMES, read_candidates

HGNC = "https://rest.genenames.org/fetch/"
SAVED = Path(__file__).resolve().parent.parent / "results/cmrg_gene_territory_20261122_run01/receipt.json"


def lookup(field, symbol):
    url = f"{HGNC}{field}/{quote(symbol, safe='')}"
    with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=20) as response:
        body = response.read(131073)
    if len(body) > 131072:
        raise ValueError(f"Unexpected HGNC response size for {field}: {symbol}")
    payload = json.loads(body)["response"]
    if payload["numFound"] != len(payload["docs"]):
        raise ValueError(f"Incomplete HGNC response for {field}: {symbol}")
    fields = ("symbol", "hgnc_id", "status", "prev_symbol", "ensembl_gene_id")
    return {"url": url, "sha256": hashlib.sha256(body).hexdigest(),
            "records": [{k: record.get(k) for k in fields} for record in payload["docs"]]}


def inspect(row):
    symbol = row["gene"]
    direct = lookup("symbol", symbol)
    previous = lookup("prev_symbol", symbol)
    chosen = direct if row["status"] == "multi_match" else previous
    approved = []
    for record in chosen["records"]:
        exact = (record["symbol"] == symbol if chosen is direct else
                 symbol in (record["prev_symbol"] or ()))
        if exact and record["status"] == "Approved":
            approved.append(record)
    return {"gene": symbol, "initial_status": row["status"], "initial_matches": row["matches"],
            "hgnc_symbol": direct, "hgnc_previous_symbol": previous, "qualifying_approved_records": approved}


def digest_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    saved = json.loads(SAVED.read_text())
    gtf = args.cache / "gencode.v46.annotation.gtf.gz"
    fai = args.cache / "Homo_sapiens_assembly38.fasta.fai"
    for path, key in ((gtf, "gencode"), (fai, "reference_index")):
        if saved["sources"][key]["sha256"] != digest_file(path):
            raise ValueError(f"Source hash mismatch for {path.name}")
    lengths = {}
    for line in fai.read_text().splitlines():
        name, length, *_ = line.split("\t")
        if name in AUTOSOMES:
            lengths[name] = int(length)
    pending = [row for row in saved["rows"] if row["status"] != "placed"]
    if len(pending) != 13:
        raise ValueError("Expected the frozen set of 13 unresolved symbols")
    with ThreadPoolExecutor(max_workers=2) as pool:
        reviewed = list(pool.map(inspect, pending))
    symbols = {a["symbol"] for item in reviewed for a in item["qualifying_approved_records"]}
    gencode = read_candidates(gtf, symbols, lengths)
    for item in reviewed:
        approved = item["qualifying_approved_records"]
        matches = []
        if len(approved) == 1 and approved[0]["ensembl_gene_id"]:
            a = approved[0]
            candidates = item["initial_matches"] if item["initial_status"] == "multi_match" else gencode[a["symbol"]]
            matches = sorted(x for x in candidates if x[0].split(".", 1)[0] == a["ensembl_gene_id"])
        item["gencode_matches"] = matches
        item["status"] = "resolved" if len(matches) == 1 else "unresolved"
    output = {"protocol_commit": "49da3b4", "initial_receipt_sha256": digest_file(SAVED),
              "script_sha256": digest_file(Path(__file__)),
              "counts": dict(Counter(row["status"] for row in reviewed)), "items": reviewed}
    with args.out.open("x") as stream:
        json.dump(output, stream, indent=2)
        stream.write("\n")
    print(output["counts"])


if __name__ == "__main__":
    main()
