# Cluster and input check

5 December 2026, approximately 00:56 cluster time. A `gpt-6-luna` agent
requested at `max` effort performed a read-only check. It reported an empty
`igorno` queue. Accounting showed `1000g_wget` array task `1637246_1` failed
on 23 November with exit code 1; other array tasks were cancelled. That job
was associated with the separate Alice workflow. No job was changed.

The previously user-extended `pairsv-baseline` workspace held about 64 GiB
and expires 22 December 2026 at 19:44:39 cluster time; no renewals remain.
`Alice_cnn_baseline` expires 13 December at 01:56:59 with one renewal
available. Its ownership and contents are not grounds for modifying it.
Filesystem free space was approximately 41 TiB on scratch and 60 TiB on
datasets; these figures are not a user quota or an allocation guarantee.
Manta 1.6.0 and Singularity were present, but earlier fixture runs failed with
signal 53. A new successful fixture is required before interpreting a caller
run. CPU availability is a momentary queue observation.

The existing NovaSeq BAM's name/length dictionary matches the staged GRCh38
reference index, but no per-contig M5 fields establish identical sequence.
The staged Revio BAM is a different platform and cannot replace the proposed
Illumina library. A separately budgeted realignment of the pinned NovaSeq
FASTQs to a pinned reference can establish reference provenance. The FASTQ
[metadata receipt](../../results/hg002_fastq_metadata_20261205_run01/) records
publisher checksums, not a downloaded-data verification. No read transfer,
alignment, pilot run, or data deletion was performed in this check.
