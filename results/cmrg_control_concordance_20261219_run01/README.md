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

## Post hoc sequence check

For each unmatched row we examined the nearest v5.0q record with an
absolute allele length difference of at least 30 bp within 3 kb. Run
`python3 analysis/cmrg_control_pairs.py ../runs/cmrg-shared-scope-20261122-run01 /path/to/indexed.fna`
with samtools and the NCBI GRCh38 no-alt analysis set GCA_000001405.15.
Omit the FASTA to use the project cluster helper. The script fixes
the four pairs for replay. [nearby.json](nearby.json) lists CMRG first.

All eight REF fields matched. Applying one record per release to the
same reference window with 200 bp flanks produced different alternate
strings in all four pairs. Net losses were 52 versus 51 bp on chr14,
72 versus 72 on chr17, 1,500 versus 1,500 on chr2 and 179 versus 179 on
chr22. Simple shifts alone cannot explain these pairwise differences.
Other records and phased combinations remain untested.
