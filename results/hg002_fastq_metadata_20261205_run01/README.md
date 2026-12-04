# HG002 NovaSeq FASTQ object metadata

HTTP HEAD on the two generation-pinned public FASTQs returned the expected
sizes, 25,664,092,287 and 26,634,286,830 bytes. The receipt records the
provider's CRC32C headers and ETags. This check did not download or validate
any read bytes; an ETag is not assumed to be a content MD5. Verify the
publisher CRC32C and record a local cryptographic digest after download,
before alignment. This does not establish read identity with any existing
BAM or benchmark callset.

Reproduce the metadata check with `python3 analysis/check_hg002_fastq_metadata.py NEW_RECEIPT.json`.
The run directory date uses local time; the receipt records UTC.
