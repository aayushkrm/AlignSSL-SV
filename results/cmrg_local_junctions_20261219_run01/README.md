# Can one exact 151-base read distinguish the deletion locally?

Run from the repository root with the same cache and cluster helper as the
placement audit.

```sh
python3 analysis/cmrg_local_junctions.py ../runs/cmrg-shared-scope-20261122-run01
```

The script checks the placement receipt hash, each GRCh38 window hash
and both shift limits. Each window includes the VCF REF and 4,096 bases
on either side. Apply only the indicated deletion. Use chromosome, POS
and size together because some positions have multiple deletions.

If a read fails to cross any one equivalent cut, that representation
puts the entire read on a reference flank. Thus a locally absent read
must cross every equivalent cut. For inclusive cut extremes L and H,
possible starts range from H−150 through L−1 on the alternate sequence.
Count starts whose exact 151 bases occur on neither reference strand.
The best minimum flank measures bases outside the ambiguous span on
the shorter side of the best such read. Zero means no such read.

A second implementation applied the rightmost deletion and compared
every alternate start with a set of all forward and reverse reference
151-mers. All 87 counts agreed.

| Size (bp) | Possible context rows | At least one locally absent start |
|---|---:|---:|
| 50–99 | 32 | 28 |
| 100–499 | 28 | 22 |
| 500–2,000 | 6 | 5 |

Among 66 possible rows, nine have no start spanning all cuts. Two more
have only local reference matches. These are chr2 POS 241765455 (1,500 bp,
120 starts) and chr17 POS 1006907 (65 bp, 86 starts). Ten of 64 stable
rows have zero locally absent starts. Rows can share loci.

The five previously concordant large candidates each have at least 139
locally absent starts. Check genome-wide competition and actual independent
read support next. No controls were selected. Keep all rows in the primary
analysis. This idealized single-read check ignores other variants, errors,
paired reads and depth. It cannot establish mapping uniqueness, caller
failure or biological impossibility.
