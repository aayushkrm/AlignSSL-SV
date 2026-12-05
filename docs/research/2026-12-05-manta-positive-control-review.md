# Review of planted Manta control

An independent `gpt-6.1-terra` agent requested at high effort inspected the
failed synthetic control `1656715`. Backend model routing is not independently
attested. The positive candidate VCF had no records. Retained graph statistics
reported no indel, anomalous-pair or split-read evidence; the reviewer found
approximately 94–100× local depth at the planted breakpoint against a 1×
chromosome-depth estimate. Manta's graph-builder checks a local depth limit
before incrementing evidence counters. This makes high-depth filtering a
plausible explanation, but the logs do not trace each discarded read and the
fragment-size estimate also failed to converge. See [Manta graph code](https://raw.githubusercontent.com/Illumina/manta/v1.6.0/src/c%2B%2B/lib/applications/EstimateSVLoci/SVLocusSetFinder.cpp)
and [scanner code](https://raw.githubusercontent.com/Illumina/manta/v1.6.0/src/c%2B%2B/lib/manta/SVLocusScanner.cpp).

A separate test `1656716`, configured with Manta `--exome`, tests the depth
filter hypothesis on the same deterministic fixture. This is a different
caller mode, not a validation of whole-genome-mode sensitivity. It uses
source from commit `640d985`; a failed control now exits nonzero after saving
its assessment. The original failed job and result remain unchanged. A more
representative fixture needs uniform background coverage, varied insert
lengths and separately generated discordant and split-read evidence.

## Exome-mode diagnostic outcome

Job `1656716` failed with exit 1 after 3:26. Its logs show a candidate
containing 100 deletion-CIGAR observations, followed by a Manta scoring
exception: spanning likelihood was zero for all alleles. This observation is
consistent with graph evidence being admitted when the high-depth filter was
disabled, but it does not prove that filter was the only cause of the original
empty VCF. The deterministic fixture's fragment-size distribution and read
geometry remain unrealistic. No valid positive control has been established.
The [retained logs](../../results/manta_synthetic_deletion_positive_control_20261205_run01/job_1656716/)
are synthetic engineering evidence, not a biological result.
