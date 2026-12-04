# Manta headroom diagnostic: design decision

5 December 2026. A `gpt-6.2-sol` agent was requested with `high` reasoning
for this high-impact design decision. Dispatch settings are recorded; backend
model/effort are not independently attested. The agent reviewed the decision,
source code and available receipts. It did not join truth to caller records or
run Manta. This document fixes direction; executable details and controls must
be completed and independently reviewed before scoring.

Use Manta as an early test of **emitted** candidate headroom, not proof about
its internal hypothesis generation. A different allele at the same locus does
not cover an eligible allele. Count a locus group with at least one eligible
allele absent from both emitted candidate and scored outputs. For the upper
bound, give the raw method every plausible eligible miss and permit separate
locus groups where independence remains possible. Stop this three-locus
opportunity only if that upper bound is below three. A lower bound of at least
three, using confirmed eligible misses and demonstrably separate groups,
justifies a stronger caller-union and family-excluded panel test, not a
performance claim. If the bounds straddle three or input, execution or control
gates fail, report inconclusive. Treat candidate and call-region edge
ambiguities conservatively; audit whole-genome output if a possible edge
censoring can change the decision.

The raw scanner indexes adjacent reference 31-mers in the padded gene
territory. Both anchors must fit in the union, even if in different intervals;
the deleted sequence and 200-bp evaluation flanks need not fit in the gene
BED. For a primary deletion, require a sequence-equivalent placement satisfying
together: a simple 50–2,000-bp zero-insertion deletion; a cut in a pinned GIAB
v3.6 tandem-repeat or segmental-duplication track; and the deletion plus
200-bp flanks inside **each** benchmark mask. Establish alternate allele
presence in both HG002 releases. Repeat shifts must be considered before
these tests. For this diagnostic, a cut `c` is in a track interval `[start, end)`
when `start <= c < end`; see the [evaluator primitive review](2026-12-05-evaluator-primitive-review.md).
Keep plausible one-source, mask-edge and complex cases in the
upper-bound accounting, rather than silently treating them as absent biology.
The 84 shared deletions from the earlier crosswalk are a descriptive count,
not this denominator: that code excludes exactly 50 bp, does not verify REF
against the FASTA or read GT, and does not resolve all repeat-shift and
uniqueness cases. Preserve that historical result.

Compare exact alternate sequence between common flanks, with one-to-one
matching and repeat-shift equivalence. Symbolic deletions require a valid pure
sequence reconstruction from the caller's representation. Breakpoint ranges
or compatible orientations only establish possible matches. Preserve uncertain
and multiallelic records. Report unfiltered emitted candidates, scored calls,
and PASS non-reference calls separately; reconcile any scored-only records.
Count all nominations against the later review budget, including out-of-mask and
ambiguous calls. Report gains, displaced confirmations, and paired net gain.

Before execution, freeze the BED and source hashes, exact reference and input,
caller image, grouping algorithm, matching implementation, and ten specified
positive and ten reference controls. Test the evaluator for size endpoints,
repeat shifts, symbolic alleles, genotypes, filters and BED boundaries. A
successful instrumented Manta fixture is needed after the recorded signal-53
failures. An exact mapping FASTA or verified same-read realignment is required.
HG002 and parts of its truth have already been exposed and its gene roster was
partly selected using HG002 coverage. This is development evidence, not a
sealed independent test. A positive result requires stronger controls and
untouched donor replication.
