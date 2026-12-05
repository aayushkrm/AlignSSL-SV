# Independent scientific review of the headroom gate

6 December 2026. A separate agent was dispatched as `gpt-6.1-terra` at
`high` effort; backend routing is not independently attested. It inspected the
committed design and synthetic primitives, not real truth rows or caller
outputs. No validated end-to-end headroom result exists.

The reviewer identified five false-stop risks:

1. An allele that may be eligible and may be absent from Manta must remain in
   the upper bound. An imprecise possible match prevents a confirmed miss in
   the lower bound but does not prove coverage in the upper bound.
2. A previous released-screen synthetic control permits one caller record to
   match three truth rows. Its lenient result cannot validate the proposed
   exact one-to-one matcher.
3. The adaptive adapter assumes supplied non-missing tracks are complete per
   contig. A failed contig join or partial BED must fail an input gate rather
   than be represented as an empty track.
4. Transitive locus grouping and call-region edges can make an upper bound too
   small. Allow separate groups where independence remains plausible; a
   decision-changing unresolved caller edge requires a whole-genome audit or
   an inconclusive outcome.
5. The planted synthetic Manta control does not validate alignment from reads,
   and its automated pass rule is weaker than the independently inspected VCF
   outcome. Real-data controls and stronger automated checks remain necessary.

HG002 is development evidence: truth and parts of its gene frame were exposed
before this test. Hashing files does not undo that exposure. Freeze rules and
control selection before the new comparison, count every nomination against
budget, and use an untouched unrelated donor for replication. Stop the stated
three-locus opportunity only if all input, execution and control gates pass
and a validated conservative upper bound is below three. Otherwise retain an
inconclusive outcome where the bounds or evidence warrant it.
