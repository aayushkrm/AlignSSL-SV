# Review of VCF record primitives

5 December 2026. A separate agent was dispatched as `gpt-6.1-terra` with
`high` effort; backend routing is not independently attested. It reviewed
synthetic-only record primitives, not real truth or caller output.

The first revision could report a deletion from malformed right-padded input
away from the contig start and could treat malformed multiallelic ALT fields
as valid. The author corrected those cases and added explicit target-allele
GT evaluation. A second review found that malformed ALT fields could still
produce a definite absent GT and that invalid insertion padding could be
classified as a valid non-deletion. The author corrected both. The reviewer
accepted the revised scope after checking the reproducers and target-specific
multiallelic GTs. The focused run passed 21 tests and eight subtests.

These functions interpret literal records with a supplied reference string;
they do not perform repeat-shift matching, score Manta calls or validate a
full VCF. Symbolic and complex alleles remain unknown. A trimmed coordinate
is not necessarily a unique biological breakpoint. The broader suite had an
existing end-to-end accuracy failure in a temporary environment; see the
[triage](2026-12-05-e2e-test-triage.md).
