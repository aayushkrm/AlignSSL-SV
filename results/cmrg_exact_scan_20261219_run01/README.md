# Exact GRCh38 competition for ideal deletion junction reads

Job 1726029 completed in 35 seconds with exit 0 on one CPU. It scanned
195 contigs (3,099,922,541 bases) of the pinned GRCh38 no-alt analysis set.
The FASTA SHA256 matches the setup receipt. The scanner indexes query
suffixes of length 12 on both strands and checks all 151 bases on each
potential hit. It resets at each contig and checks names and lengths
against the index.

Of 8,706 starts across 87 rows, 211 had an exact reference match.
All 8,495 locally absent starts remained absent genome-wide. No row lost
a start. The five concordant large candidates retain at least 139 each.
These are overlapping synthetic starts. They do not measure independent
fragments, near matches, alternate haplotypes or unique flank mapping.
Keep the control gate open pending mapping and real read checks.

Generate the scratch query file from the repository root.

```sh
python3 analysis/cmrg_emit_queries.py ../runs/cmrg-shared-scope-20261122-run01 /tmp/queries
```

Stage that file as queries with analysis/cmrg_exact_scan.cpp and
cluster/cmrg_exact_scan.sh in a fresh sibling of setup_20261205_attempt03
on the cluster. Run `sbatch cmrg_exact_scan.sh` there. The receipt lists
input and output hashes. The output stores zero-based local receipt row,
start relative to the leftmost cut and exact reference presence (1 or 0).
No sequences are stored here. Replay the summary from the repository root.

```sh
python3 analysis/cmrg_exact_summary.py results/cmrg_exact_scan_20261219_run01/matches.1726029
```
