# HG002 control dosage check

Run from the repository root using the cached inputs.

```sh
python3 analysis/cmrg_control_concordance.py ../runs/cmrg-shared-scope-20261122-run01 results/giab_v36_GRCh38_repeat_segdup_audit_20261206_run01/inputs results/cmrg_gene_territory_20261205_run01/territory.bed
```

The script checks the previous preflight receipt and the v5.0q file hash.
It requires identical CHROM, POS, REF and ALT and compares unphased diploid
genotypes. Both sources report unassessed FILTER (`.`) for all 61 matches.

| bp | Same dosage | Different dosage | No identical record |
|---|---:|---:|---:|
| 50–99 | 29 | 1 | 2 |
| 100–499 | 26 | 0 | 1 |
| 500–2,000 | 5 | 0 | 1 |

A separate scan of both source VCFs confirmed a 51 bp deletion at GRCh38
chr16 POS 30749040. CMRG reports 1|1 and v5.0q reports 0|1. Both support
alternate presence. Keep dosage disputed. Do not infer which source is correct.

Four unmatched records require sequence and repeat-shift reconciliation.
The sources share a donor and may share evidence. This check does not
establish independent replication, FASTA agreement, locus uniqueness or
read support. Do not remove unresolved rows from primary bounds. No caller
output entered this screen and no controls were selected.
