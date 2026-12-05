# Review of synthetic matching bounds

An independent agent requested as `gpt-6.1-terra` at high effort reviewed the
synthetic-only matcher; backend routing is not independently attested. The
first implementation could overstate the lower bound by discarding possible
edges on exact-associated calls. A revision still prioritized exact edges in a
way that could produce the same problem under a more conservative matching
interpretation. The final lower bound permits all exact and possible edges in
maximum-cardinality one-to-one matching. The upper bound uses exact edges only.
Both three-group counterexamples now return lower 0, upper 3 and inconclusive.

The reviewer enumerated 98,415 small graphs, group partitions and eligibility
states against a matching oracle, with no unsafe bounds under the stated
assumptions. All 20 focused tests passed. This finite check does not prove
correctness for all graph sizes. In particular, sound exact-edge labels,
complete inputs, one-source records marked unresolved, and truthful gate
attestations are upstream requirements. The code has not been used on real
truth or caller records and is not an end-to-end evaluator.
