# Independent review of revised Manta synthetic control

An independent agent requested as `gpt-6.1-terra` at high effort regenerated
the run02 synthetic FASTA and SAMs and matched their recorded hashes. It
checked all regenerated read sequences against their CIGARs and the synthetic
reference. Both retained positive VCF records match the 600-bp literal
reference deletion; the scored record is PASS, GT 0/1. Both reference-only
VCFs are empty. These observations support the retained narrow engineering
outcome, not a real-data performance claim. Backend model routing is not
independently attested.

Two metadata fields are wrong in the historical fixture: its truth JSON says
left anchors 40–110 bp although the 20 generated deletion reads have anchors
40–59 bp; `SOURCE.txt` says 100 deletion pairs although 20 were generated.
Do not use those fields as evidence of actual coverage. The historical files
remain unchanged. Also, the automated evaluator checks deletion type and
coordinates and requires a hit in either positive output; it does not itself
verify allele sequence, SVLEN, PASS, or GT. The stronger statements above
come from separate VCF inspection, not its pass rule. Future fixtures should
correct the metadata and strengthen their validation before execution.

Run01 and run02 differed in several design choices at once, so their results
do not isolate the cause of the earlier failure. The run02 reads were directly
constructed SAM alignments; no read aligner or sequencing process was tested.
The original FASTA, SAMs, BAMs and execution logs were not independently
inspected by the reviewer; regenerated synthetic inputs and saved hashes were
checked. See [retained results](../../results/manta_synthetic_deletion_positive_control_20261205_run02/).
