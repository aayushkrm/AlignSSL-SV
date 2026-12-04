# HPRC panel provenance: development check

5 December 2026. A read-only literature and metadata scout was dispatched as
`gpt-6-luna` at `max` effort. It inspected the proposed HPRC Minigraph-Cactus
panel and did not download its graph, VCF or assemblies. Backend configuration
is not independently attested.

The [HPRC study](https://doi.org/10.1038/s41586-023-05896-x) describes a
44-donor graph with HG002, HG005 and NA19240 held out for evaluation. The
[PanGenie data record](https://zenodo.org/records/6797328) identifies a
catalog derived from an HPRC v1.0 GRCh38 graph. The later [Cactus v1.1 build
recipe](https://github.com/ComparativeGenomicsToolkit/cactus/blob/master/doc/mc-pangenomes/hprc-v1.1-mc.md)
explicitly excludes those samples before graph construction and distinguishes
its CHM13 handling from v1.0. The associated v1.1 [assembly seqfile](https://github.com/ComparativeGenomicsToolkit/cactus/blob/master/doc/mc-pangenomes/hprc-v1.1-mc.seqfile)
contains neither HG002 nor its parents HG003 and HG004. This supports donor
exclusion but the v1.1 recipe alone is not an execution receipt for the exact
v1.0 PanGenie catalog. Verify exact source and processing hashes before use.

The scout compared the roster with the [1000 Genomes Phase 3 pedigree](https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/technical/working/20130606_sample_info/20130606_g1k.ped):
42 of 44 roster IDs were found; HG02109 and NA21309 were not. The HG002 trio
and their NA aliases were also absent from that pedigree file. It therefore
cannot prove that no extended relative of HG002 contributed to the catalog.
A [2026 study](https://genome.cshlp.org/content/early/2026/03/05/gr.280989.125.full.pdf)
reports a relatedness check and use of the 44-donor panel, but the scout did
not find its kinship statistic or cutoff in the main text.

Treat the released panel as a promising **donor-excluded** comparator, not a
verified extended-family-excluded panel. Before using it for a novelty claim,
verify the exact released graph/catalog chain and audit kinship upstream of
graph construction. If that cannot be established, report the limitation or
construct a separately screened panel. Removing columns after graph creation
does not remove alleles contributed during catalog discovery.
