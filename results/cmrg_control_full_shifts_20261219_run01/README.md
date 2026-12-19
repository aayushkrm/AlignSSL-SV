# Does the encoded cut screen miss HG002 deletions?

We checked all 87 autosomal CMRG preflight rows before mask, territory,
repeat and cross-release filters. The input still requires a literal pure
deletion of 50–2,000 bp and a usable non-reference genotype. This scope
excludes symbolic and complex alleles. It cannot estimate caller sensitivity.

```sh
python3 analysis/cmrg_control_shifts.py --full ../runs/cmrg-shared-scope-20261122-run01 results/giab_v36_GRCh38_repeat_segdup_audit_20261206_run01/inputs results/cmrg_gene_territory_20261205_run01/territory.bed
```

The run checked all REF fields against GRCh38 and reproduced every
encoded preflight count. For each of 5,109 equivalent placements we
required both benchmark margins, the territory margin and a repeat or
segmental duplication cut at that same placement. Counts below are rows.

| Size (bp) | Input | Encoded passes | Any placement passes | Every placement passes |
|---|---:|---:|---:|---:|
| 50–99 | 35 | 32 | 32 | 32 |
| 100–499 | 44 | 27 | 28 | 26 |
| 500–2,000 | 8 | 6 | 6 | 6 |
| Total | 87 | 65 | 66 | 64 |

Two records change classification. Only the track overlap changes.

- chr21 POS 36144484 passes at the encoded cut and 187 of 214 placements.
- chr16 POS 89421265 fails at the encoded cut but passes at 70 of 80
  placements. A separate exact POS lookup in both cached VCFs found
  identical REF and ALT, GT `1|1` and FILTER `.` in each. This 150 bp
  deletion shares territory [89265629, 89492561) with the 714 bp deletion
  at POS 89429172. It adds no new territory to the provisional pool.

Keep both rows in the possible set when checking a conservative upper
bound. Do not count either as certainly in context. These are placement
categories before locus grouping and caller matching. No controls were
selected. The two releases use the same sample.
