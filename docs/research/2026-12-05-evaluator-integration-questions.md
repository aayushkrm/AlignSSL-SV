# Headroom evaluator: remaining integration questions

5 December 2026. A `gpt-6-luna` agent requested at `max` effort reviewed the
committed synthetic primitives and the headroom design. It did not read real
VCF rows or caller outputs. The following must be fixed and reviewed before
scoring; they are not results.

- Pin the paired VCF/BED release files, HG002 sample identity, reference,
  track hashes, caller run configuration and input/output checksums. Treat the
  two HG002 truth releases as cross-support, not independent donors.
- Preserve allele-specific GT, raw FILTER and sample FT states. A missing row
  is not proof of biological absence. A scored-only Manta allele is a
  reconciliation or provenance anomaly until explained.
- Define exact haplotype equivalence, duplicate collapse and one-to-one
  assignments separately from locus grouping. Nearby but different alleles
  are not exact matches. Symbolic, imprecise and complex records must remain
  possible matches unless a frozen reconstruction rule proves identity.
- Use adaptive reference windows for repeat shifts; cropped or ambiguous
  boundaries remain unknown. Define call-region edge handling, and use a
  whole-genome caller audit or an inconclusive outcome if edge censoring can
  change the decision.
- Count candidate, scored and PASS non-reference stages separately; retain
  all candidate burden, including out-of-mask calls. The upper bound must
  include plausible unresolved eligible misses. Only an upper bound below
  three permits the stated early stop; a lower bound of at least three only
  permits the stronger comparator stage.

The earlier design calls for ten junction-supported positive controls and
ten callable repeat-matched reference controls before real-data scoring.
Synthetic examples are necessary software checks, but they do not substitute
for those data controls. The completed empty-output Manta fixture checks
runtime plumbing, not sensitivity to a planted deletion. A planted-positive
fixture and the real-data control selection still need specifications and
validation. See [headroom design](2026-12-05-manta-headroom-design.md) and
[independent review](2026-12-05-independent-pilot-review.md).
