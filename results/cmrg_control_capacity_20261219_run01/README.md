# Can the provisional HG002 pool meet the draft size quotas?

Run from the repository root. The script requires the preflight and dosage
receipts to reproduce before it counts assignments.

```sh
python3 analysis/cmrg_control_capacity.py ../runs/cmrg-shared-scope-20261122-run01 results/giab_v36_GRCh38_repeat_segdup_audit_20261206_run01/inputs results/cmrg_gene_territory_20261205_run01/territory.bed
```

The 60 identical-allele, same-dosage rows occupy 44 territory intervals.
An interval can support more than one size range.

| Deletion size (bp) | Draft quota | Intervals | Chromosomes |
|---|---:|---:|---:|
| 50–99 | 3 | 24 | 13 |
| 100–499 | 4 | 19 | 12 |
| 500–2,000 | 3 | 5 | 4 |

We counted assignments of intervals to size ranges. Within each chromosome,
each interval contributes zero or one choice. Rows in the same interval and
size range contribute one option together. We discard chromosome totals
above two and combine counts across chromosomes up to the three quotas.
An exhaustive small fixture checks all 27 quota combinations from 0 to 2.

The caps allow 32,539,583 assignments. Removing each interval in turn left
at least 9,340,699. These counts describe possible allocations before ranking.
They do not show that greedy selection succeeds or that loci are independent.

Check all five large intervals for repeat shifts, FASTA agreement, unique
junctions and read support first. Losing three of these five would make
the large quota infeasible within this pool. The screen uses encoded
placements and omits unresolved records. It cannot establish final eligibility
or exclude any row from primary bounds. No caller data entered this analysis.
No controls were selected.
