# HG002 NovaSeq timing pilot

On 19 December 2026, Slurm job 1726024 ran the [pilot](../../cluster/README_hg002_timing_20261206.md)
from commit 6bc72d4 on attempt03. It used 8 CPUs and requested 64 GiB.
The [receipt](verification.txt) combines Slurm accounting, stage times, exit
status, flagstat, the checksum replay and its manifest. All 13 entries passed.
The first million pairs produced 2,000,000 primary records. Wall time was
393 seconds and the batch step reported 7,002,704 KiB peak RSS.

| Stage | Seconds |
|---|---:|
| Verify full compressed inputs and sample prefix | 116 |
| BWA and first sort | 212 |
| Collate, fixmate and second sort | 35 |
| Mark duplicates | 13 |
| Index and quality checks | 3 |

The four processing stages took 263 seconds. Multiplying by 355.791257
gives 26.0 hours for planning. The 116 seconds include a full input pass
and do not scale by that factor. Production also copies both files, validates
every pair, uses a different CRC32C runtime and may spill sorts to disk.
The prefix can overrepresent particular lanes or tiles. One observation
cannot establish a runtime distribution, sample identity or SV sensitivity.
