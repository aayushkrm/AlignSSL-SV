# Reference byte verification

SLURM job `1656719` completed with exit 0 in 57 seconds. The compressed NCBI
reference matched the pinned publisher MD5 and passed gzip validation. Its
uncompressed SHA-256 matched the separately stored FASTA, and all 179 entries
in the setup artifact checksum list matched. The checked BWA source worktree
was clean and its committed version literal includes `-dirty`. The samtools
binary digest was recorded.

This verifies current bytes against the recorded source and artifact hashes;
it does not independently attest BWA binary build provenance, index
construction, or the dynamic libraries. The [alignment workflow review](../../docs/research/2026-12-05-alignment-workflow-review.md)
still applies. The large FASTA and indexes remain outside Git.

A subsequent dictionary check compared ordered `chr1`–`chr22` names and
lengths from this NCBI `.fai` with the Broad `.fai` used to bound the gene
territory. Both produced SHA-256
`42d88043a621b934673df058055a906af89d79029083ef6438c8020f2bf593ff`
for the ordered `name<TAB>length<NEWLINE>` list. This establishes coordinate
length compatibility only; it is not a base-by-base sequence comparison.
