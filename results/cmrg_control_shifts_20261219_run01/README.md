# Repeat placement sensitivity in the HG002 control pool

Run with the cluster helper and the indexed GRCh38 reference from the pair
screen. The program verifies the earlier preflight and concordance receipts.

```sh
python3 analysis/cmrg_control_shifts.py ../runs/cmrg-shared-scope-20261122-run01 results/giab_v36_GRCh38_repeat_segdup_audit_20261206_run01/inputs results/cmrg_gene_territory_20261205_run01/territory.bed
```

All 60 REF fields matched the FASTA. For a deletion of length n,
moving the start from x to x+1 preserves the alternate sequence exactly
when bases x and x+n agree. We extend both ways to the first mismatch.
We reject open or ambiguous boundaries. The receipt gives inclusive
zero-based start extremes. Each window hash covers uppercase reference
bases with 4,096 bases on either side of the VCF REF field.

58 rows allowed multiple placements. Across 4,293 placements, all met
both 200 bp mask margins and the 2 kb territory margin. The five large
deletions had 2, 9, 1, 2 and 12 placements in descending size order.
Each placement had at least one cut in a tandem repeat or segmental duplication.

One 171 bp deletion at chr21 POS 36144484 changed context. Only 187 of
214 placements had a cut in either track. Thus even a sequence-preserving
shift can change the difficulty label. Flag this row as context-sensitive.
Keep it in primary uncertainty bounds.

As a sensitivity check, requiring track support at every placement leaves
59 rows and 24,879,983 possible territory assignments under the draft
caps. This does not freeze an eligibility rule. This pool already required
track overlap at the encoded placement. It cannot reveal rows missed by
that initial screen or estimate context instability across the benchmark.
No unique mapping, junction support or independent truth is established.
