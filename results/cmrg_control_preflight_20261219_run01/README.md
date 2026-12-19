# HG002 positive control feasibility

Before looking at caller outputs, we asked whether the draft 3/4/3
diversity targets have any obvious shortage at the encoded placement.
Run this command from the repository root with the six inputs in counts.json.

```sh
python3 analysis/cmrg_control_preflight.py ../runs/cmrg-shared-scope-20261122-run01 results/giab_v36_GRCh38_repeat_segdup_audit_20261206_run01/inputs results/cmrg_gene_territory_20261205_run01/territory.bed
```

| Size (bp) | CMRG rows | Both masks | Territory interior | Either cut in a track |
|---|---:|---:|---:|---:|
| 50–99 | 35 | 34 | 34 | 32 |
| 100–499 | 44 | 41 | 40 | 27 |
| 500–2,000 | 8 | 8 | 8 | 6 |

Columns apply cumulative restrictions. We counted autosomal literal pure
deletions with a called diploid alternate genotype and PASS or unassessed
filter status. We trimmed the common prefix first. We required 200 bases
on both sides in both masks and 2 kb on both sides in the territory. We
then checked either cut in the union of tandem repeats and segmental duplications.

The largest bin has six rows for three proposed slots. Check that bin first
for feasibility. We did not validate REF, enumerate repeat shifts, compare
v5.0q genotypes, deduplicate loci, enforce diversity caps or measure junction
support and mappability. Counts can change in either direction. No controls
were selected. These counts cannot support a headroom decision.
