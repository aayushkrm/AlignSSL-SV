# Synthetic Manta verifier review

6 December 2026. A separate reviewer was requested as `gpt-6.1-terra` with
high effort; backend routing is not independently attested. The first proposed
strict verifier is **not accepted**. The retained outputs pass its checks,
but the reviewer reproduced four gaps:

1. Missing VCF declarations and a contradictory contig length or malformed
   END declaration could pass.
2. Contradictory `reference_control.deletion_pairs` and a missing coordinate
   convention could pass; empty outputs do not establish control composition.
3. A scored `1/1` genotype passed although the fixed run02 observation was
   `0/1` and the error text implied that stricter condition.
4. An invalid deflate stream raised `zlib.error` instead of producing the
   verifier's structured failure report.

The reviewer separately confirmed that changed REF, shifted POS and scored
LowQual were rejected. The author's 15 tests passed, demonstrating that those
tests did not cover all the failures above. Corrections and independent
re-review are required before this verifier is used as a gate.

The retained outputs support only a narrow synthetic observation: candidate
and scored files contain a planted deletion matching reconstructed reference,
the scored record is PASS and `0/1`, and both control outputs contain no
records. The verifier does not establish original FASTA bytes, alignments,
control composition, caller execution, provenance or real-data sensitivity.

## Second review

The reviewer confirmed the four reproduced cases above fail after revision;
86 tests passed on the reviewed files. Two further cases remain: missing or
zero `positive_sample.deletion_pairs` can pass, and oversized numeric VCF or
JSON values can escape as exceptions instead of structured failure. The
verifier remains unaccepted while these cases are corrected and rechecked.
Its result is content consistency, not authentication of the source job or
saved artifact hashes.
