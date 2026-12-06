# HG002 sample identity: options

6 December 2026. A separate `gpt-6-luna` agent was requested at maximum
effort; backend routing is not independently attested. No identity test was
run. The staged FASTQs passed byte and mate-order checks, but those do not
establish biological identity.

A proposed low-compute check is to align a reproducible paired-read subset
to the verified GRCh38 reference and compare its SNP fingerprint with
independent HG002, HG003 and HG004 profiles using
[Somalier](https://github.com/brentp/somalier). Include a suitable unrelated
control; record shared callable sites and assess whether the method can
distinguish the parents from HG002 at the observed depth. Pin the tool, marker
panel, reference and comparison profiles. Do not infer homozygous reference
from an absent variant-only VCF record without appropriate callability
evidence. The subset sampling and benchmark provenance must be reviewed.

The public NovaSeq BAM may support within-source consistency, but a match to
the same library alone is not independent identity evidence. The existing
long-read BAM is acquisition-only and needs a separate provenance check before
use as a comparator. A separate contamination estimator such as
[VerifyBamID2](https://github.com/Griffan/VerifyBamID) may be useful for the
full BAM; it does not identify a contaminant or prove HG002 identity. Related
contamination can be harder to detect. These are candidate methods, not
validated commands, thresholds or results for this project.
