# Headroom input audit

6 December 2026. A separate agent was requested as `gpt-6-luna` with maximum
effort; backend routing is not independently attested. This is a read-only
audit of existing evidence, not a headroom result.

The earlier [shared-scope receipt](../../results/cmrg_shared_scope_20261122_run02/README.md)
pins the truth inputs, but its 84 shared deletions are not the denominator
for the newer design. It did not establish allele-specific GT, REF agreement,
repeat-shift eligibility or independent locus groups. The two releases refer
to the same donor and are not independent replication.

Before a real-data decision, the audit identifies these open gates:

- Pin the exact GIAB v3.6 GRCh38 repeat and segmental-duplication files,
  hashes, coordinate conventions and contig completeness. The reference
  adapter assumes a supplied track is complete; a failed contig join must not
  be interpreted as a complete empty track.
- Verify the fresh setup, align reads to the pinned reference and validate the
  resulting BAM, including an independent sample fingerprint. The public BAM
  header establishes dictionary compatibility, not exact reference sequence.
- Resolve the five unplaced gene names or explicitly restrict inference to the
  390 placed names. Do not treat unplaced genes as proven empty.
- Implement and freeze complete truth reconciliation, locus grouping and
  exact/possible one-to-one matching. Keep uncertain alleles and one-source
  records in conservative upper-bound accounting. `FILTER=.` is not PASS.
- Freeze the caller image, region scope, output hashes and 10 positive plus
  10 repeat-matched reference controls before scoring. Reconcile candidate,
  scored and PASS non-reference stages and audit decision-changing edges.

Missing or failed gates mean **inconclusive**. Only a validated upper bound
below three with all gates passed can stop this particular opportunity; a
lower bound of three advances to stronger comparisons, not a performance
claim. HG002 is development data, not an untouched donor.
