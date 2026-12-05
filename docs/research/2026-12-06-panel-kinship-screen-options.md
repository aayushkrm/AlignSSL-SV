# Options for a panel kinship screen

6 December 2026. A `gpt-6-luna` agent requested at maximum effort surveyed
public resources; backend routing is not independently attested. It did not
run a relatedness analysis or download the large data. Extended-family
exclusion remains unverified.

Possible inputs are the [GIAB trio small-variant releases](https://www.nist.gov/programs-projects/genome-bottle),
[1000 Genomes Phase 3 calls](https://www.internationalgenome.org/data-portal/data-collection/phase3),
and the [HPRC PanGenie panel](https://zenodo.org/records/6797328). A screen
could compare autosomal biallelic SNP genotypes from HG002, HG003 and HG004
with panel donors using a method such as [KING-robust](https://doi.org/10.1093/bioinformatics/btq559).
Record shared marker counts and use the known trio relationships as positive
controls. The graph-based catalog is ascertained from its contributing
assemblies, so its coverage and selection can bias the screen. The Phase 3
pedigree misses two panel IDs and the trio aliases in the earlier check.

Before running such a screen, verify exact sample headers, assembly versions,
variant normalization and genotype comparability. In particular, do not
convert a missing VCF row into a homozygous reference genotype unless the
specific release's callable-region and benchmark semantics justify that
inference. Predefine marker selection and minimum overlap, validate the trio
controls, and report low-coverage comparisons as unresolved. Standard
[PLINK 2 guidance](https://www.cog-genomics.org/plink/2.0/distance) is a lead
for thresholds, not a validated threshold for this ascertained cross-source
comparison. This is a feasibility route, not evidence that the panel is
family-excluded.
