# Substitution sensitivity of ideal HG002 junction reads

We reused the 8,706 starts from the exact scan. We searched for ungapped
151-base windows on both strands of the GRCh38 no-alt analysis set.
Three disjoint 24-base seeds guarantee that at least one survives any two
substitutions. The scanner verifies full strings after seed lookup. It
counts ambiguous reference characters as mismatches. Category 3 means
at least three differences. The method does not search gapped alignments.

To replay, stage the same scratch queries as the
[exact scan](../cmrg_exact_scan_20261219_run01/README.md) in a fresh
sibling directory of setup_20261205_attempt03. Copy
analysis/cmrg_hamming_scan.cpp and cluster/cmrg_hamming_scan.sh there.
Run `sbatch cmrg_hamming_scan.sh`. The output columns give zero-based
row, start offset and minimum distance capped at three. To verify query
order and exact calls and regenerate counts, run from the repository root.

```sh
python3 analysis/cmrg_hamming_summary.py results/cmrg_hamming_20261219_run01/matches.1726030
```

Job 1726030 completed in 35 seconds. All 8,706 exact presence calls
agreed with job 1726029. The minimum distance counts were 211 exact,
1,438 at one substitution, 857 at two and 6,200 at three or more.

Of 66 possible context rows, 55 had at least one start absent from the
exact reference. Only 47 had a start at distance three or more. The
additional eight rows with no such start include the newly recovered
chr16 POS 89421265 deletion. All 71 crossing starts there were one
substitution from a reference window.

| Large concordant deletion (bp) | Crossing starts | Distance ≥3 |
|---|---:|---:|
| 1,733 | 149 | 134 |
| 976 | 142 | 126 |
| 732 | 150 | 141 |
| 714 | 149 | 8 |
| 660 | 139 | 105 |

The 714 bp chr16 deletion at POS 89429172 has only eight such starts,
despite 144 starts absent in the exact scan. Distance three separates
one-substitution neighborhoods under a substitution-only model by the
triangle inequality. It does not establish reliable mapping. These starts
overlap and are not independent observations. Keep this sensitivity
analysis separate from control selection and retain all primary rows.
