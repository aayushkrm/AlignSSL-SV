# Final CMRG gene territory v2

This output applies the frozen exact-name receipt and the retained HGNC gene-history receipt to the 395-name CMRG roster. It uses GENCODE v46 gene features on chr1–chr22 and the pinned hg38 FASTA index. It does not use reads, truth VCFs, or variant coordinates.

## Placement

- 382 names have one exact GENCODE symbol match.
- 8 names have one approved HGNC mapping whose Ensembl stable ID selects one compatible GENCODE interval: CIRH1A → UTP4, CYP2G1P → CYP2G1P, DYX1C1 → DNAAF4, HEATR2 → DNAAF5, TCEB3C → ELOA3P, TMEM5 → RXYLT1, TMEM8A → PGAP6, TTC37 → SKIC3.
- 5 names remain unplaced: CCL3L1, CCL4L1, GSTT1, PRSS3P2, TAS2R45.
- Total: 390 individual gene intervals. The separate territory BED contains 375 merged intervals spanning 24,166,203 bases.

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
python3 analysis/prepare_cmrg_gene_territory_v2.py \
  --cache /path/to/source-cache \
  --out results/cmrg_gene_territory_20261205_run01
```

The script downloads either pinned source only when it is absent from the cache. It verifies the recorded GENCODE MD5 and SHA256 and the FAI SHA256 before reading them. It refuses to overwrite an existing output directory.
