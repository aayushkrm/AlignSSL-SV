# HG002 NovaSeq input staging

The generation-pinned FASTQ pair was staged in the dedicated cluster scratch
workspace. Both array tasks completed with exit code zero. The staging script
compared the bytes and CRC32C of each object to the [publisher metadata](../hg002_fastq_metadata_20261205_run01/receipt.json)
and recorded SHA-256 digests. The [receipt](receipt.json) transcribes those
cluster receipts and the scheduler accounting. The FASTQs remain outside Git.

This establishes successful transfer of the pinned objects, not alignment,
independent sample fingerprinting, or identity with another callset. The
workspace expires 2027-01-04 at 01:14:13 cluster time; preserve required data
or extend it before expiry. Alignment requires the pinned reference and a
reviewed workflow.
