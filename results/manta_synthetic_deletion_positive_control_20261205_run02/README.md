# Revised synthetic Manta positive control

This engineering fixture changes the failed run01 design before seeing this
run's output. It uses 20,000 pairs distributed across the 200-kb synthetic
reference, 81 background fragment lengths (310–390 bp), and 20 deletion
pairs. It retains a separate reference-only sample. The aim is to address the
prior fixture's extreme local-to-global coverage and degenerate insert-size
model. Alignments are generated directly; this does not model a sequencing
instrument or validate real-world Manta sensitivity. The original two failed
runs remain intact.

Job `1656718` completed with exit 0. Manta emitted one deletion record at
the planted coordinates in both candidate and scored outputs; the scored
record was PASS with GT 0/1. Neither reference-only output contained a record.
A separate local-to-cluster check compared the emitted literal REF and ALT
against the synthetic FASTA and found an exact sequence match. The [assessment
and VCFs](job_1656718/) are retained. This is one constructed engineering
case, not an estimate of sensitivity, specificity, or real-genome performance.
