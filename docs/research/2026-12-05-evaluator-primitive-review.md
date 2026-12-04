# Review of deletion eligibility primitives

5 December 2026. A separate agent was dispatched as `gpt-6.1-terra` with
`high` effort; backend routing is not independently attested. It reviewed the
uncommitted synthetic-only primitives and did not inspect real truth data.

The reviewer found that a cropped reference window could be treated as a full
contig and produce an incorrect ineligible result. Reference-window boundary
completeness must be explicit, with uncertain cases retained. Ambiguous bases
or shifts could also produce an unknown even where an empty known mask or
track proves eligibility impossible; this is conservative but can inflate the
upper bound. Interval tracks were repeatedly sorted per shift, which could be
slow on real annotations. Fix these before data use and retain adversarial
tests. The cut convention is fixed for this diagnostic as `start <= cut < end`
for each BED interval; this is an operational convention, not a biological
claim about which base a breakpoint belongs to.

The supplied 12 synthetic tests passed. The reviewer also compared shift
enumeration with a brute-force alternate-sequence oracle on 5,000 random
canonical reference strings. This check covers shift equivalence, not VCF
parsing, genotypes, truth presence, sample independence or full benchmarking.
The code author was asked to address the findings before integration.
