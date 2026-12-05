# BWA reference-index smoke check

The first job, `1657511`, exhausted its 4 GiB allocation and did not produce
a mapping. The retry, `1657512`, used 16 GiB and completed with exit 0. A
150-base sequence from the pinned FASTA at `chr22:20000001–20000150` mapped
back to `chr22:20000001` with MAPQ 60 and CIGAR `150M`. The retained result
omits the sequence itself.

This confirms one reference-derived sequence is retrievable and maps as
expected through the staged index. It does not establish full reference/index
identity, clinical sample identity, or variant-calling performance. No HG002
reads or truth records were used. Both scripts and the failed attempt remain
recorded in Git and cluster accounting.
