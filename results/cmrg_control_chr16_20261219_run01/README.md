# HG002 chr16 dosage conflict

This post hoc check covers the one identical-allele dosage conflict in
the 65-row feasibility screen. It uses no caller output. Run from the
repository root with the cache and cluster helper used in the four-pair check.

```sh
python3 analysis/cmrg_control_haplotypes.py ../runs/cmrg-shared-scope-20261122-run01 --dosage-conflict > comparison.json
```

Both benchmark BEDs contain the entire padded interval [30748839, 30749291)
on GRCh38 chr16. The containing intervals in zero-based half-open coordinates
are [30748293, 30761176) for CMRG and [30691644, 30844298) for v5.0q.

| Window | CMRG net loss by column (bp) | v5.0q net loss by column (bp) | Equal column pairs |
|---|---|---|---|
| REF span at POS 30749040 | 51, 51 | 0, 51 | 2 of 4 |
| Plus 200 bp each side | 51, 51 | 15, 42 | 0 of 4 |

In the core, both identical CMRG columns match the same second v5.0q
column. This is one shared deletion sequence. The two matches cannot
establish two deleted copies. The padded window adds five v5.0q records
and no CMRG records. Neither window gives diploid equality.

We fill unreported sequence with reference bases. The two resources can
report different classes of variants. A padded mismatch alone would miss
the shared core allele. Record allele presence, dosage and local sequence
agreement separately. Keep dosage unresolved pending independent evidence.
Retain this locus in primary bounds. No controls were selected.
