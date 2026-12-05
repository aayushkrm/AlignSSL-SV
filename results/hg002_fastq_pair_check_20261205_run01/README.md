# Paired FASTQ order check

Job `1656717` completed with exit 0 in 18:11. The committed C checker read
both gzip streams through their ends and reported 355,791,257 pairs with
matching normalized names and mate order. Both read-length ranges were
151–151 bp. The checker source SHA-256 matched the committed file. Its
[synthetic tests](../../tests/test_hg002_fastq_pair_checker.py) cover name,
mate, truncation and length errors.

This confirms record order and basic FASTQ structure for the staged pair; it
does not independently fingerprint the sample or validate sequencing bases.
No read records are stored in this result packet.
