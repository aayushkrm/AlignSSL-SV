# HG002 local sequence comparison

We checked all four nearby pairs from the prior dosage screen. This is
a selected set of unresolved records. It cannot estimate an error rate.

Run from the repository with the two hash-checked VCFs in the cache
and the cluster helper and indexed GRCh38 reference used by the pair screen.

```sh
python3 analysis/cmrg_control_haplotypes.py ../runs/cmrg-shared-scope-20261122-run01/ > comparison.json
pytest -q tests/test_cmrg_control_haplotypes.py
```

The first matrix axis is CMRG SV v1.00 and the second is v5.0q.
Each cell compares a pair of recorded genotype columns. A positive net
deletion means fewer bases than the reference. Both column orders failed
at all four loci. Adding 200 bp on each side included no extra records,
so the two window sizes do not provide independent evidence.

| Chromosome | CMRG net deletion (bp) | v5.0q net deletion (bp) |
|---|---|---|
| chr14 | 52, 0 | 52, 0 |
| chr17 | 72, 72 | 72, 72 |
| chr2 | 1500, 1500 | 1500, 1500 |
| chr22 | 0, 179 | −4, 179 |

Only the two reference columns on chr14 matched. On chr22, one v5.0q
column gained four bases. Even the two 179 bp deletion columns differed.

The reconstruction fills unreported bases with reference sequence.
Variant classes and reporting scope can differ across releases. This
check cannot determine which biological sequence is correct. Keep the
four cases unresolved for control selection and retain them in the
primary uncertainty analysis. The separate chr16 dosage conflict remains open.
