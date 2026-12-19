# Paired flank mapping in HG002 development territory

Job 1726033 measured absolute TLEN for 851,077 first mates in pilot
1726024. We required proper pairing, same contig, nonzero length and
first-mate MAPQ ≥30. We excluded flagged unmapped, secondary, supplementary,
duplicate and QC-failed records. This selected first-million-pair sample
can bias the length distribution. The nearest-rank P10, median and P90
were 220, 370 and 649 bp. The mean and population SD supplied to BWA-MEM
were 406.7107 and 172.3514 bp.

Job 1726034 generated ideal forward/reverse pairs of 151 bases each.
For fragment length F and equivalent cut width W (maximum minus minimum
start), offsets run from W+151−F through −151 in steps of five. This
keeps each mate completely outside the ambiguous junction. At 220 bp
there are no valid offsets. A correct pair needs both primary records at
the generating coordinates, expected orientations and 151M CIGARs.
The MAPQ screen requires 30–254 on both. Proper pairing is not required
for simulated deletions. The table counts rows with at least one start.

| Fragment bp | Possible rows | Geometry permits | Correct | Correct and MAPQ screen |
|---|---:|---:|---:|---:|
| 370 | 66 | 39 | 36 | 36 |
| 649 | 66 | 65 | 63 | 63 |

Large deletions by correct high-MAPQ starts over tested starts

| Deletion bp | 370 bp | 649 bp |
|---|---:|---:|
| 1,733 | 0/14 | 0/70 |
| 1,500 | 0/8 | 0/64 |
| 976 | 13/13 | 68/68 |
| 732 | 14/14 | 70/70 |
| 714 | 14/14 | 6/70 |
| 660 | 12/12 | 44/68 |

The 714 and 660 bp deletions lacked two-sided single-read placements
but have paired anchors in this simulation. These are different evidence
types. Correct flank placement does not establish a deletion, unique
mapping, discordance or caller detection. Overlapping starts are dependent.
Do not use this diagnostic to relax the junction gate. Check observed
independent fragments and review control design before selection.

## Replay

Stage cluster/cmrg_pair_lengths.sh and cluster/cmrg_pair_probe.* beside
the full shift receipt placements.json in a fresh sibling directory of
timing_20261206.1726024 and setup_20261205_attempt03. Submit the length
script via sbatch, verify lengths.txt against receipt.txt, then submit
the probe script. The receipt hashes uncompressed output. Replay locally
from the repository root.

```sh
gzip -dc results/cmrg_pair_probe_20261219_run01/pairs.1726034.gz > /tmp/pairs.1726034
python3 analysis/cmrg_pair_summary.py /tmp/pairs.1726034
```
