# Single-end BWA-MEM probe of simulated HG002 deletion junctions

Job 1726032 completed in four seconds. We reused all 8,706 simulated
forward 151-base starts from the exact scan. We used the production BWA
index and default single-end mapping. No mate, sequencing error, adjacent
variant, caller output or observed HG002 read entered this probe.

For a start at offset t from the leftmost equivalent cut L, query base j
has expected left coordinate x = L + t + j when x < L. Its expected right
coordinate is x + deletion length when x is at least the rightmost cut.
We ignore the ambiguous middle. We count distinct query positions that
align to those coordinates on the forward strand across primary and
supplementary records. We exclude secondary mappings. Hard clips retain
their original query offsets.

Across all rows, 533 starts mapped to neither expected flank, 6,712 to
one and 1,461 to both. The table counts possible-context rows with at
least one two-sided start. The last column also requires 20 bases per
side and primary MAPQ ≥30 (excluding 255). These descriptive thresholds
do not establish uniqueness or supplementary alignment quality.

| Size (bp) | Possible rows | Both sides | Both 20 and primary MAPQ ≥30 |
|---|---:|---:|---:|
| 50–99 | 32 | 7 | 7 |
| 100–499 | 28 | 6 | 6 |
| 500–2,000 | 6 | 2 | 2 |

Only the 976 and 732 bp large deletions had such starts. Requiring this
probe as a gate would make the draft quota of three large controls
infeasible even before other exclusions. This rule was never frozen.
Do not change quotas or infer real caller failure. Review paired evidence,
soft clips and local assembly separately before control selection.
Retain every row in the primary analysis.

To replay, stage the frozen queries from the [exact scan](../cmrg_exact_scan_20261219_run01/README.md)
and cluster/cmrg_bwa_probe.sh in a fresh sibling of setup_20261205_attempt03.
Run `sbatch cmrg_bwa_probe.sh`. The compressed table stores QNAME, FLAG,
RNAME, POS, MAPQ and CIGAR. The receipt hash covers the uncompressed bytes.

```sh
gzip -dc results/cmrg_bwa_probe_20261219_run01/mapping.1726032.gz > /tmp/mapping.1726032
python3 analysis/cmrg_bwa_probe.py /tmp/mapping.1726032
```
