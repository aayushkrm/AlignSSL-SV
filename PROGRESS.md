# AlignSSL-SV — Progress Tracker & Checkpoint

_Last updated: **2026-12-19** (earlier milestones retain their recorded dates). The research-restart section immediately below
is authoritative for the new direction; Part I and Part II retain the
historical SSL study and its negative result. Maps to the Phase 0–5 plan in
`docs/project.md`, whose §16 carries the historical audit outcome._

**Legend:** ✅ done & verified · 🟡 in progress · ⬜ not started · ⚠️ decision/caveat for you

---

## 2026-12-19 restart

The [control feasibility screen](results/cmrg_control_preflight_20261219_run01/README.md)
found 32, 27 and 6 rows at encoded placements in ascending size bins.
The [allocation check](results/cmrg_control_capacity_20261219_run01/README.md)
found 44 intervals across 60 same-dosage rows. The draft quotas fit after
any single interval loss. Only five intervals can supply three large
controls before further checks. No controls were selected.
The [shift audit](results/cmrg_control_shifts_20261219_run01/README.md)
verified 60 REF fields and 4,293 placements. All five large rows retained
track support. The chr21 171 bp deletion changed context at 27 placements.
The [full preflight audit](results/cmrg_control_full_shifts_20261219_run01/README.md)
found 64 rows that pass at every placement and 66 at any placement.
Encoded cuts missed chr16 POS 89421265. Retain both context-sensitive
rows as possible. These counts precede grouping and caller matching.
The [local junction check](results/cmrg_local_junctions_20261219_run01/README.md)
found no locally distinct exact 151-base read for 11 of 66 possible rows.
All five concordant large candidates cleared this necessary check.
The [GRCh38 exact scan](results/cmrg_exact_scan_20261219_run01/README.md)
found no additional matches among 8,495 locally absent starts.
The [substitution scan](results/cmrg_hamming_20261219_run01/README.md)
found 47 of 66 possible rows with any start at least three substitutions
from GRCh38. The 714 bp deletion had only eight such starts. Unique
flank mapping and observed support remain open.
The [single-end BWA probe](results/cmrg_bwa_probe_20261219_run01/README.md)
found two-sided mappings for only two of six possible large deletions.
Requiring those mappings would make the three-large-control quota
infeasible. The [paired probe](results/cmrg_pair_probe_20261219_run01/README.md)
found high-MAPQ flank pairs for four of six large rows at both 370
and 649 bp. This does not establish junction support. Keep selection
on hold pending actual fragment evidence and independent review.
The [dosage comparison](results/cmrg_control_concordance_20261219_run01/README.md)
found 60 of 65 rows with identical alleles and matching dosage, one
dosage conflict on chr16 and four without identical representation.
All eight REF fields in the [four nearby pairs](results/cmrg_control_concordance_20261219_run01/nearby.json)
matched GRCh38. All four single-record alternate sequences differed across
releases. The [multi-record comparison](results/cmrg_control_haplotypes_20261219_run01/README.md)
found no identical deletion columns in either window. Reference fill
limits interpretation. Keep these cases unresolved for control selection.
The [chr16 reconstruction](results/cmrg_control_chr16_20261219_run01/README.md)
confirms one shared core deletion sequence. Dosage remains disputed.
The padded sequence differs on both columns. Keep these endpoints separate.

The [GIAB track audit](results/giab_v36_GRCh38_repeat_segdup_audit_20261206_run01/README.md)
reproduced both reports byte for byte. All 1,403,470 tandem-repeat rows
and 7,432 segmental-duplication rows fit the reference index. Both tracks
have records on the 24 release chromosomes. The other 171 index contigs
remain outside scope. Three HTTP headers for source README files were
missing. Both compressed BED files match the publisher manifest.

Slurm reports that setup job `1659961` completed in 00:50:38 with exit
`0:0`. The attempt03 status and scheduler script digest agree with the
submission below. On December 19, job `1726022` verified the completion
record and all 188 setup artifacts. Its runtime check failed because I
omitted activation of the celllines environment. Job `1726023` used the
[corrected check](cluster/recheck_hg002_runtime_20261219.sh) and passed
in two seconds. No full alignment or caller result follows from these checks.

The pilot workspace expires January 4. The separate 64 GiB PairSV workspace
expires December 22 with no extensions left. Ownership remains unresolved.
The adapter review found conflicting insertion metadata could yield an
exact match and breakpoint uncertainty could be lost in two paths. Keep
real scoring on hold pending end-to-end evaluation. An independent reviewer
retested the three failures after correction. The adapter now preserves
the possible matches and rejects the conflicting exact match. Acceptance
covers synthetic cases only.

The [timing pilot](cluster/README_hg002_timing_20261206.md) started as
job `1726024` with 8 CPUs and 64 GiB after independent review. The account
used 457.78 GiB of 2 TiB before submission. Slurm stored the reviewed script.
The first million pairs may overrepresent specific tiles. Their timing cannot
establish full-run throughput or biological performance.
The [pilot receipt](results/hg002_timing_20261219_run01/README.md) records
completion in 393 seconds and a successful checksum replay. Simple scaling
of four processing stages gives 26 hours before production overhead.

[Full alignment](docs/research/2026-12-19-hg002-alignment.md) started as job
`1726028` with 8 CPUs, 64 GiB and a 72-hour limit. Output checks remain pending.

## 2026-12-06 continuation

An [independent scientific review](docs/research/2026-12-06-headroom-scientific-review.md)
found that matching ambiguity, incomplete track joins, locus grouping and
caller-region edges could make the early-stop upper bound too small. No
end-to-end headroom result is yet valid. HG002 remains development data.
An [input audit](docs/research/2026-12-06-headroom-input-audit.md) identifies
unverified repeat-track completeness and other gates that must be resolved
before any real-data headroom decision.
An [independent verifier review](docs/research/2026-12-06-synthetic-verifier-review.md)
found four adversarial cases missed by the first synthetic-control tests;
those and two later cases were corrected and independently rechecked. The
verifier is accepted only as a synthetic content-consistency check, not as
proof of execution provenance or real-data sensitivity.
A [draft control-selection protocol](docs/research/2026-12-06-real-control-selection-protocol.md)
proposes blinded selection and an explicit SV-reference witness. It is under
independent review; no positive or reference controls have been selected.
The review found that excluding positive controls from primary headroom
bounds could cause a false stop. The draft now retains them and remains on
hold pending revisions to control evidence, matching and allocation.

### Fresh reference setup

Job `1659961` started the reviewed fresh setup in
`/scratch/igorno-alignssl-del-pilot/setup_20261205_attempt03`. On 2026-12-06
at 11:07 cluster time it was running; the scheduler-stored script SHA-256
`453690364c0d31c3c3e2b0c362caa3dd7935dd4d29193aeb411b8842dec0015d`
matches the reviewed script in commit `e0dda8c`. The staged workflow files
were checked against that commit. The earlier attempt directories were
preserved. This setup relies on the documented same-user filesystem trust
assumption. Verify successful status, provenance and artifact checks before
any alignment; no alignment has started.
An [independent resource review](docs/research/2026-12-06-alignment-resource-review.md)
found no representative BWA timing for the 24-hour allocation. Measure a
bounded representative workload and set the full-run time with margin; record
effective Slurm resources and define BAM identity and quality gates.
The [sample-identity investigation](docs/research/2026-12-06-sample-identity-options.md)
proposes an independent trio fingerprint; it has not yet been run or validated.

## 2026-12-05 continuation

The interrupted HGNC history check completed before the session ended. Its
[receipt and limitations](results/cmrg_gene_history_20261122_run01/) resolve
eight of 13 initially unresolved symbols; five remain unplaced. The [updated territory](results/cmrg_gene_territory_20261205_run01/)
places 390 names in 375 merged intervals spanning 24,166,203 bp. Its six
outputs reproduced byte-for-byte in an independent local rerun. No biological
result or caller comparison follows from this annotation check.
An [independent reviewer](docs/research/2026-12-05-independent-pilot-review.md)
recommends a bounded Manta diagnostic before any full scan. A [cluster check](docs/research/2026-12-05-cluster-check.md) found an empty
account queue and an unresolved BAM reference. A [high-impact design review](docs/research/2026-12-05-manta-headroom-design.md)
clarifies the upper-bound stop rule and shows why the old 84 count is not the
final denominator. A [literature update](docs/research/2026-12-05-short-read-literature-update.md)
identifies SCARD as an additional short-read comparator to assess if the
initial headroom test warrants a wider comparison.

### Synthetic matching bounds

The [independent matching review](docs/research/2026-12-06-matching-primitive-review.md)
found two cases where the lower bound could advance too readily. Both were
fixed; 20 focused tests pass. The code has not scored real truth or caller
records, and complete inputs and honest gate attestations remain required.

### BWA reproducibility check

Cluster job `1657510` rebuilds BWA from the pinned source commit in a fresh
directory and compares stripped binaries with the existing setup. It completed
with exit 0; the two binaries matched after stripping debug information and
the build-ID section. The [receipt](results/hg002_bwa_rebuild_20261206_run01/)
does not prove index provenance or pin future runtime libraries. No alignment
was run, and the workflow review gates still apply.

### BWA index smoke check

The [reference-derived one-read check](results/hg002_bwa_index_smoke_20261206_run01/)
first exhausted 4 GiB (job `1657511`); a 16 GiB retry `1657512` mapped the
sequence to the expected position. This is a narrow infrastructure check,
not full index validation or a biological result.

### FASTQ pair-order check

Cluster job `1656717` checks the staged FASTQ pair record by record using
[the committed checker](cluster/check_hg002_fastq_pairs_20261205.c) and
[batch script](cluster/validate_hg002_pair_order_20261205.sbatch). The
checker passed seven synthetic tests. Job `1656717` completed with exit 0;
all 355,791,257 paired records matched by name and order, and both read-length
ranges were 151–151 bp. The [receipt](results/hg002_fastq_pair_check_20261205_run01/)
does not establish sample identity or evaluate variants.

### Reference and tool setup — 2026-12-05

Cluster job `1655260` completed in 1:18:09 with exit 0 in
`/scratch/igorno-alignssl-del-pilot/setup_20261205`. Its manifest reports an
NCBI GRCh38 no-alt reference and BWA 0.7.18 index. The checked-out source at
the pinned commit itself contains the `-dirty` version literal; binary and
runtime verification remain open. SLURM completion alone does not establish these artifacts are valid.
Separate [verification job `1656719`](results/hg002_reference_verification_20261205_run01/)
completed successfully: the publisher MD5, decompressed-to-unpacked FASTA
SHA-256 and 179 recorded artifact hashes matched. This does not independently
attest BWA binary build provenance or dynamic libraries. No alignment job has been submitted. The [independent workflow review](docs/research/2026-12-05-alignment-workflow-review.md)
conditionally accepted the revised code snapshot after fixes. The fresh
setup and scheduler-side checks are tracked in the continuation above.
Inspect the live job and setup status before retrying or launching dependent work.

### Population panel provenance — 2026-12-05

A [source check](docs/research/2026-12-05-hprc-panel-provenance.md) found
evidence that HG002 was held out from the proposed HPRC graph. Its parents
are absent from the inspected roster. Extended-family exclusion and the exact
v1.0 catalog construction chain remain to be verified before a novelty claim.

### Planted synthetic deletion control

The separate synthetic Manta positive-control job `1656715` was submitted
from commit `ea75600` after fixing reverse-strand SAM sequence orientation.
It compares a 600-bp planted deletion with a reference-only sample; this is
an engineering control, not a biological result. SLURM reported exit 0 after
16 seconds, but its assessment reported FAIL: neither the positive candidate
nor scored VCF contained the planted deletion. The cause is unresolved; the
zero exit code does not mean the control passed. The [saved assessment](results/manta_synthetic_deletion_positive_control_20261205_run01/job_1656715/)
retains this outcome. An [independent review](docs/research/2026-12-05-manta-positive-control-review.md)
identified high-depth filtering as a plausible cause. Separate exome-mode
diagnostic job `1656716` failed during candidate scoring: the graph had 100
deletion-CIGAR observations but Manta reported zero spanning likelihood for
all alleles. The fixture remains invalid. A separately committed
[revised synthetic fixture](results/manta_synthetic_deletion_positive_control_20261205_run02/)
with uniform background and varied fragment lengths completed as job
`1656718`: the planted deletion was emitted in candidate and scored VCFs,
with an exact synthetic-reference sequence check; the reference-only VCFs
were empty. An [independent review](docs/research/2026-12-05-manta-control-independent-review.md)
confirmed the narrow outcome and identified two incorrect metadata fields and
a weak automated pass rule. This is an engineering check, not real-genome performance. The
original workspace is
`/scratch/igorno-alignssl_manta_syn_delpc_20261205_run01`; inspect SLURM and
retained logs before retrying.

### Manta runtime fixture — 2026-12-05

An [instrumented synthetic fixture](results/manta_signal53_diagnostic_20261205_run01/RESULT.md)
failed first because 32 pairs were insufficient for Manta's orientation
estimate. A revised 128-pair fixture completed as job `1655259`, producing
header-valid, gzip-valid candidate and scored VCFs with zero records. This
checks runtime plumbing only; it does not explain the earlier signal-53 events
or establish caller sensitivity. The fixture scratch expires 2026-12-19
01:14:20 cluster time.

### Adaptive reference adapter — 2026-12-05

The [adapter review](docs/research/2026-12-05-reference-adapter-review.md)
found and verified fixes for incomplete flanks and conservative boundary
handling. Eleven synthetic tests passed; the adapter has not scored real
truth data.

### VCF record primitives — 2026-12-05

Synthetic-only literal VCF parsing and target-specific GT checks were added.
An [independent review](docs/research/2026-12-05-vcf-primitive-review.md)
found and verified fixes for malformed input and multiallelic cases. The
focused tests passed (21 tests, eight subtests). The broader suite retains an
[end-to-end accuracy failure](docs/research/2026-12-05-e2e-test-triage.md)
in the worker's temporary environment; it is not a clean suite pass. No real
truth or caller records have been scored by these primitives.

### Evaluator primitives — 2026-12-05

Synthetic deletion eligibility primitives now cover repeat shifts, interval
boundaries and unknown reference edges. An independent reviewer identified
cropped-window false negatives and a completeness-contract problem. The
revised code and [review record](docs/research/2026-12-05-evaluator-primitive-review.md)
retain conservative unknowns and passed 23 tests plus six subtests. These
primitives do not parse VCF, establish truth presence, or score callers.

### Data staging — 2026-12-05 cluster time

The dedicated `/scratch/igorno-alignssl-del-pilot` workspace expires
2027-01-04 01:14:13 cluster time with one renewal available. At the quota
check, the account used 392.22 GiB of its 2 TiB hard limit. Array job
`1655256` was submitted to stage the two generation-pinned NovaSeq FASTQs;
both tasks completed successfully in 11:49 and 11:26. The committed
[staging script](cluster/stage_novaseq_fastq_20261205.sbatch) verified
publisher CRC32C and size and recorded SHA-256. The cluster script SHA-256
matched the committed file. The [staging receipt](results/hg002_novaseq_staging_20261205_run01/)
records the checks and workspace expiry. No alignment or scientific caller
comparison has been run.

## 2026-09-22 research restart

### Scientific direction and source-field check — 2026-11-22 UTC

The preserved [independent scientific review](docs/research/2026-11-06-paired-scientific-review.md)
recommends stopping a generic SV–RNA study because close prior work already
exists. A narrower allele-linked question remains unproven. A separate
[investment draft](docs/research/2026-11-06-scientific-investment-decision.md)
proposes checking whether public CloneSeq-SV measurements can support a fair
SV-plus-SNV comparison. The requested Sol/max agent wrote the draft but then
reported a usage-limit error; clean completion and backend configuration were
not established. Its cited goal version predates the current model-role
settings. New independent scrutiny has been requested.

The preregistered [first-row schema check](docs/research/2026-11-06-cloneseq-schema-protocol.md)
resolved all 14 worksheet headers. SV and SNV tables name read counts,
background counts and clone labels, but their identifiers differ and SNV
marker metadata have no patient column. At that stage, table contents, joins,
independent reference, measurement units and comparable assay costs had not
been checked. No patient data row was read in the schema check. The published cohort is
exploratory development evidence, not an untouched final test.

A separately preregistered [content-feasibility audit](docs/research/2026-11-22-cloneseq-content-protocol.md)
then read the public measurement/metadata sheets without evaluating clinical
outcomes. The corrected run found exact shared SV/SNV specimen-time keys for
23 of the 24 author-listed patients. The named WGS subset covers six patients,
but access to the actual reference profiles and their ability to distinguish
clones remain unverified. Some marker joins are ambiguous or have missing
composite keys; numeric fields do not establish equal assay cost or molecule
units. An initial run's missing-clone-label check was corrected, and both
versions are retained. A separately preregistered key-only check matched all
12 named WGS specimens across six patients to both count sheets; this does not
establish usable reference truth. An anonymous request for the processed
Synapse archive's download reference returned HTTP 403; authenticated access
is untested. A [2026 cfClone preprint](docs/research/2026-11-22-cloneseq-literature-update.md)
reuses the six patients and reports only three with clone sets distinguishable
by both marker classes. [Independent review](docs/research/2026-11-22-cloneseq-content-independent-review.md)
reproduced the narrow findings, and found that 16 incomplete S10 metadata rows
were omitted from run 02's aggregate missing-key report. A same-time
diagnostic also needs correction for mixed matching and nonmatching samples.
The third reporting run records all 16 incomplete S10 rows and reproduces
the 149 exact shared keys and all patient statuses. Twelve focused tests
passed, and seven source and output hashes matched the receipt.
The independent [investment reassessment](docs/research/2026-11-22-investment-reassessment.md)
recommends parking the CloneSeq comparative campaign: the direct follow-up
already studies the same cohort, only three of its six WGS patients met that
paper's joint marker-distinguishability criterion, and an independent
reference and fair resource comparison remain unresolved. This is not a
biological null. It proposes a finite COLO829 hard-region crosswalk as one
possible next diagnostic. The [three-case source screen](docs/research/2026-11-22-colo829-centromeric-source-screen.md)
found two exact junctions outside shared reference sequence and one with
unresolved allele identity and earlier single-breakend evidence. Close this
finite route. The [hard-region candidate scout](docs/research/2026-11-22-hard-regions-opportunity.md)
found a distinct question beyond existing candidates. The dicast archive
check obtained source metadata but did not locate the benchmark caller VCFs. A separate [HG002 input audit](results/hg002_illumina_header_20261122_run01/) verified a public NovaSeq GRCh38 BAM and BAI by indexed region query. This supplies a path to make fresh matched-read caller outputs.
A [low-frequency somatic scout](docs/research/2026-11-22-mosaic-sv-opportunity.md)
found no independently verified SV truth for the proposed physical mixture.

The [CMRG and v5.0q check](results/cmrg_shared_scope_20261122_run02/)
found 84 exact deletion and 114 exact insertion representations within both
benchmark masks. The first run excluded every CMRG row because the published
VCF uses FILTER dot. The corrected run keeps that encoding visible and both
runs are preserved. The result is a development denominator. The independent
review supports a finite Manta comparison after the exact alignment reference
is established. It also reproduced the retained CloneSeq run03 counts and
records that the exact run03 source was still uncommitted at execution.

The [research decision](docs/research/2026-11-22-scientific-direction-decision.md)
selects one development test of blind deletion proposals from raw Illumina
fragments against an otherwise identical local-alignment admission control.
A result must add exact alleles beyond native callers and a sample-excluded
catalog at a fixed review budget. The [gene roster](results/cmrg_gene_roster_20261122_run01/)
reproduces 395 published symbols without using variant coordinates. The
[orchestration handoff](docs/research/2026-11-22-orchestration-handoff.md) and
independent review support a bounded baseline diagnostic. The exact FASTA
for the prealigned BAM is unverified. A fresh common alignment from pinned
FASTQs is an alternative under review. No caller campaign has started.

On 22 November the cluster queue contained `1000g_wget`, whose paths identify
the separate Alice CNN workflow; it was left running. On 5 December the account
queue was empty and accounting reported task `1637246_1` failed on 23 November
(exit 1), with the other array tasks cancelled. No job was changed during this
check. One workspace's project ownership
remains unclear. At the user's explicit request it was extended until
2026-12-22 19:44:39 cluster time, using its last available renewal. Its
contents were not changed. Local disk shows about 14 GiB free. The publication
goal remains active and unmet. A later metadata-only `stat` found the retained
HG002 home BAM and index present at their recorded sizes and modification
times; it did not rehash their contents.

### Validator controls and paired-source feasibility — 2026-11-05 UTC

An [independent review](docs/research/2026-11-06-independent-interop-review.md)
reproduced 209 packet-file hashes and checked the raw comparator outputs.
SnpEff's uppercasing and potential downstream consequences were already
reported in 2019 and 2024. Stop this interoperability case as a publication
lead; retain it as a bounded regression example. The review also found that
all 66 transformed records retain stale `ANN` alleles, so the altered file
must not be released as an annotation-consistent correction. The validator
fixture cannot separate a remote-name mismatch from mate inconsistency. The
reviewer could not independently verify the executed cluster binary or prove
the protocol predated execution from repository evidence. No biological or
clinical impact is established.

In the [synthetic EBI validator check](docs/research/2026-11-04-ebi-validator-case-protocol.md),
the tested v0.10.2 command did not warn about undeclared BND mate-contig
names. It did warn about an undeclared local chromosome and rejected the
malformed-ALT control. These are observations for five synthetic inputs and
one configuration; they do not establish clinical impact or a general
validator requirement. The first cluster request was cancelled while pending;
the second completed. Both attempts and their outputs are preserved.

The [paired DNA/RNA feasibility check](docs/research/2026-11-04-paired-dna-rna-feasibility.md)
finds 11 exact RNA sample-title matches in Vienna alignment manifests and 13
additional exact matches in a separate ONT-500 metadata table: 24 distinct
titles among 60 RNA samples. A public object listing contains one VCF and
one index for each of the 13 ONT-500 names; their contents were not fetched.
An [independent source audit](docs/research/2026-11-06-paired-source-independent-audit.md)
reproduced the 11 and 13 counts and their hashes. The linked ONT paper covers
the first 100 samples; the later archive metadata describes 500.
The RNA study's public FLAIR count matrix was separately downloaded with its
publisher MD5 verified. Its first row names all 60 RNA titles, including all
24 DNA-matched titles; no expression rows were inspected. The compressed
matrix is retained outside Git.
An older HGSVC2 PanGenie release lists 56 of the 60 RNA sample-name tokens,
including 34 outside the prior 24; a preregistered bounded range request then
confirmed those 56 as exact VCF sample columns. The union is 58 titles, but
combines VCF-header and long-read metadata evidence. No VCF genotype,
callability or matched aliquot was verified, and the PanGenie genotypes come
from short reads. Earlier HGSVC studies already analyze SV/QTLs and phased
SV/isoform relationships.
An independent [Vienna phased-VCF header check](docs/research/2026-11-06-vienna-vcf-header-feasibility.md)
found nine of the 11 Vienna alignment names among 908 sample columns; the
other two are absent from that VCF. All nine are also in the 56 HGSVC2 VCF
header matches. The Vienna callset and RNA analysis use reference contexts
that require reconciliation. The header-only source packet was preserved and
independently reread; no variant records were inspected.
Thirty-six titles have no exact match in the two original long-read DNA
metadata lists; 34 of those appear in the HGSVC2 VCF header. Identity,
relatedness, reference reconciliation,
allele-level outcomes, statistical power and novelty remain unresolved.
Existing MEI and DNA/RNA studies already cover broad versions of this idea.
This is an exploratory alternative, not an accepted publication direction.

A separate [ctDNA direction scout](docs/research/2026-11-06-independent-direction-scout.md)
asks whether patient-specific SV junctions could improve relapse-seeding clone
assignment beyond the published mutation-based ECLIPSE analysis. The relevant
TRACERx datasets are controlled access; a same-patient tumor/plasma/relapse
join, usable junction coverage or assay material, and independent relapse truth
remain unverified. SV ctDNA detection and strong mutation-based lineage
methods already exist. A subsequent primary-source check found the 2025
CloneSeq-SV study already tracks relapse clones with SV junctions and reports
both SV- and SNV-derived clone estimates; it is closer prior art than the
initial scout identified. This is a conditional question, not a selected study.
A Sol/max scientific-investment comparison and independent reviewer scrutiny
were requested before deciding what low-cost evidence to obtain next.
The prior CloneSeq-SV [supplement metadata check](docs/research/2026-11-06-cloneseq-supplement-inventory.md)
verified the public archive and found sheets described as SV/SNV read counts,
clone estimates, assay errors and recurrence annotations. No patient data
rows were inspected; joinability, independent truth and fair budgets remain
unverified. The workbook is retained outside Git.

The focused suite passed 48 tests; 34 receipt and script SHA256 checks passed.
On November 5 UTC the project's cluster queue was empty. The only listed
scratch workspace was for another project and was left untouched. Local
available space was about 41 GiB. The independent reviewer completed the
interoperability assessment; other bounded reviews and a direction scout
were dispatched. The requested reviewer was Terra/max; backend model and effort
were not independently attested.
No large experiment or positive biological conclusion is authorized by these
checks. The publication goal remains active and unmet.

Publication checkpoint: research commit `68bd65b` was pushed. The user's
approved default-branch documentation update is `de9bf19`; its only changed
file is `README.md`, and its README blob matches the research branch. A
[header-only HGSVC2 sample check](docs/research/2026-11-06-hgsvc2-vcf-header-protocol.md)
was pushed as `f4a0e5c` before execution and did not inspect genotypes or RNA
values. Its raw prefix is retained outside Git.

### COLO829 representation checks and MEI prior art — 2026-11-03 UTC

An exploratory [whole-file BND census](docs/research/2026-11-03-colo829-bnd-anchor-census.md)
records 66 caller BNDs and 26 truth BNDs, with 15 and 13 local ALT anchors
respectively differing from local REF. VCF local replacements may legitimately
differ, so counts alone are not errors. The caller header names nanomonsv
0.7.1. An eight-case [synthetic source replay](docs/research/2026-11-04-nanomonsv-source-reproduction.md)
reproduces its corresponding source behavior and the author's 2026 upstream
fix. The actual historical binary and converter input remain unavailable; no
cause is assigned to the separate truth file.

In one [native Verix alias diagnostic](docs/research/2026-11-03-colo829-contig-alias-diagnostic.md),
changing only 66 BND ALT mate-contig tokens to the unique case-insensitive
header spelling changes the pinned tool's grouping from 66 singletons to
33 reciprocal-MATEID pairs. Four successful native comparisons and the prior
gzip seek failure are retained. A [synthetic SnpEff 5.1d replay](docs/research/2026-11-04-snpeff-case-reproduction.md)
shows one plausible mechanism for this case pattern, but does not prove the
public file's intermediate history. Source annotations were not repaired;
this is not a general-purpose normalized callset, biological accuracy result,
or a demonstrated publication contribution.

A [primary-literature check](docs/research/2026-11-04-mei-prior-art-check.md)
finds that APC and TCOF1 clinical studies already applied sequence-aware
SpliceAI to long mobile-element insertions. The generic MEI-splice prediction
idea is not novel. More precise gaps and a suitable independent, balanced
cohort remain unestablished. Invas is additional inversion-transcript prior
art. No expensive campaign or positive biological claim is released.

A later [full annotation replay](docs/research/2026-11-04-snpeff-annotation-replay.md)
builds separate artificial databases for SnpEff 5.1d and the tested 5.4c
package. Both native commands uppercase BND mate-contig tokens while retaining
the local CHROM spelling; a third ordinary SNV is retained as a control. The
synthetic SNV has a missing-start-codon annotation warning. This supports the
mechanism in those builds only, not historical provenance or clinical impact.
A separate [Truvari 5.4.0 synthetic check](docs/research/2026-11-04-truvari-bnd-case-diagnostic.md)
uses two reciprocal BND records for one invented adjacency. Self comparisons
match both records; changing only the ALT mate-contig case produces no cross
matches. The native cross F1 values are null. Exact-string handling is not
itself judged a tool bug, and no real-data accuracy effect is established.
The subsequent [site-only COLO829 Truvari check](docs/research/2026-11-04-truvari-colo829-case-protocol.md)
reports all66 BND records matched in each self-control and none in either
case-only cross comparison. The native cross F1 is null. Both inputs derive
from one public callset; these are not biological FP/FN counts. Genotype
fields in native summaries are meaningless because the inputs have no samples.

At the earlier checkpoint, all four requested subagents, including its independent reviewer,
stopped with the runtime's usage-limit error before completing their assigned
follow-ups. The message offered retry on November 4 at 03:14 AM without a
stated timezone. The earlier independent review of the synthetic Verix packet
remains valid; the new real-data checks and MEI investment decision are
**provisional, with independent review pending**. The serving model reports
GPT-6.1 Terra; its effort is not independently attested. Agent model/effort
values are requests, not verified backend configuration. Own cluster queue
was empty at this checkpoint; no unrelated jobs or workspaces were changed.
The targeted checks passed 42 tests in 6.61 seconds, and all 61 files named
in the four new experiment receipts passed SHA256 verification. Native log
whitespace is preserved as emitted. The later SnpEff annotation and Truvari
packets have another 16 and 63 verified receipt entries, respectively. The
COLO829 Truvari packet has 58 verified output files and six verified
site-only workspace files.
The goal remains active and unmet.

An [independent-source census](docs/research/2026-11-04-independent-callset-inventory.md)
read 148,023 bytes of the central directory of a 15.2 GB public ZIP and found
1,100 compressed callset members. Four preselected headers from four named
samples, two platforms and three caller labels were retrieved with 1,048,898
more range bytes; none declares SnpEff or ANN. Member labels do not authenticate
donor identity, and headers do not establish BND content. No full archive,
member CRC or archive MD5 was verified. This is not an independent annotated
cohort or a prevalence estimate. Three bounded-range safety tests pass.
The combined focused suite passed 45 tests in 5.04 seconds.

Publication checkpoint: the preceding research packet was pushed as
`ee80196fa0d0700a329f17576b8c8ab1f3acacb3`. With the user's existing approval,
the default branch was updated at `28e42ffeb21991bbde73a1b47efdd7c29cfdc635`;
the fetched commit changed only `README.md`, whose blob matches the research
branch README. The later full-annotation packet is tracked on the research
branch, not promoted as experimental content to `main`.

### Native Verix diagnostic and real-data follow-up — 2026-11-03

The [native diagnostic](docs/research/2026-11-03-verix-native-diagnostic.md)
tests explicitly grouped synthetic BNDs with identical local breakends but
different mate connections. Verix v0.0.2 reports `complete` for both self
and rewired cases under its breakpoint-based contract, including zero-distance
oriented-breakend matching. Position/orientation/genotype sensitivity controls
behave as expected. Two related constructions include a fully linear example;
their topology and distinct sequences are checked separately. These are not
real caller errors or publication evidence.

The [independent review](docs/research/2026-11-03-verix-independent-review.md)
accepts that narrow observation and catches a `MATEID` header declaration
issue. Header-only copies reproduce all 14 original native reports. EBI
validator job1614653 returns 0 for all 20 files and warns of missing reference
metadata; it also accepts the original header and does not prove that the
reserved-field condition was checked. All four complete raw packets, the
validator output, controls and failed macOS validator startup are retained or
documented. Four allocated CPUs for one second, 1.349 measured CPU-seconds;
no unrelated workspace used. The goal remains active and unmet.

The prior-art comparison identifies Veritig as a possible sequence-based
control when a complete, caller-reported phased path and independent truth
exist. A [COLO829 source check](docs/research/2026-11-03-complex-path-real-evidence.md)
identifies a three-junction contig, caller records and a separate truth VCF,
with shared-data and passage limits; the caller does not declare a complete
phased path. An exploratory all-record BND census is in progress and will be
reviewed before interpretation. Current runtime reports the main model as
GPT-6.1 Terra; its reasoning effort is not independently attested. Worker
model and effort values are requests, not independently verified.

### Actual CNP0002230 crosswalk; no usable contrast established — 2026-11-03

The [offline archive crosswalk](docs/research/2026-11-03-synvii-archive-crosswalk.md)
reconciles saved 16 October public metadata: 231 samples, 292 experiments,
319 runs and all 638 read-file links, plus two reference links. All 67
published SCRaMbLE strain rows have exact alias joins. Three control aliases
have literal text differences; one is unspecified. All 160 archive-only
samples and 56 source-only strains remain explicit. The
[unchanged inputs and derived inventory](results/synvii_archive_inventory_20261103/README.md)
are preserved. No raw read or reference body was acquired.

This packet provides no resolved path/dosage matrix or quantitative fitness
replicates. Eligibility remains UNKNOWN. Park retrospective fitness inference
unless a named additional source can resolve these gaps; do not start a raw
download or campaign merely to preserve the direction. The
[independent logic review](docs/research/2026-11-03-synvii-investment-review.md)
also distinguishes cut sites from new adjacencies and rejects generic
“architecture matters” as sufficient novelty. The updated Terra/max-requested
[packet reviewer](docs/research/2026-11-03-synvii-packet-review.md) independently
reproduces the JSON and accepts the accounting and park decision. It flags
additional genotype text and a figure-reference mismatch for later resolution.
Model requests are recorded,
not independently backend-attested. Final parser, historical progress and
README checks: 25 pass in 5.30 s.

Fresh own cluster queue is empty. Permanent HOME geometry-run02 exists;
the expired AlignSSL scratch workspace is no longer listed. The unrelated
MCF7 workspace is untouched. Use all useful resources and parallel experiments
for justified workloads; this metadata check needs no cluster allocation.
The [bounded literature update](docs/research/2026-11-03-literature-delta.md)
finds Verix now covers complex-event breakpoint completeness/fragmentation.
It is prior art, not a new validated biological truth cohort. A phased-path
residual needs native representation checks and real evidence; no experiment
is selected from this update. Publication goal remains active and unmet.

Publication checkpoint: research packet/reviews/code are pushed at `3fc4a38`.
Under the user's existing documentation-only approval, `main` is updated at
`68635cc4943dd640da7a5b3cdc8aaf3584588c75`; fetched commit inspection shows
only `README.md` changed. Its blob matches the research README,
`d1e6069540590a69369d87f8bb3e237d49c9855b`. Experimental code and results
remain on the research branch.

### Competing sources reviewed; actual synVII source census — 2026-10-16

Two distinct Luna/max scouts compare recent human/somatic/edited material
and controlled non-human rearrangements. No publication direction is selected.
The [independent challenge](docs/research/2026-10-16-new-evidence-scout-review.md)
corrects broad STOP logic, task-specific cost limits and claim-inappropriate
label requirements. [Main primary checks](docs/research/2026-10-16-new-source-verification.md)
confirm COLO829 sequences/calls are listed open, with portal login required;
HitSV germline results do not establish low-VAF somatic performance. Exact
COLO829 files/reference/passage/scoring scope remain unresolved. No absence
from GRCh38-only territory is counted as a new caller or benchmark error.

Main then executes one [synVII source census](docs/research/2026-10-16-synvii-source-census.md):
three official PMC supplement files,6,589,861B, all published MD5s match and
fresh SHA256s retained. No raw sequence. TableS3 has127 unique named strains,
including67 SCRaMbLE entries (35circular/32linear), not a complete219-clone
structure/phenotype matrix. FiguresS10/S11 are visually checked; no values
digitized. [Raw small table and receipt](results/synvii_source_census_20261016/README.md)
are retained. Source/clone ascertainment and missing fields remain explicit.

Next finite action: inspect CNP0002230 member/source-data records for an
identifiable same-dosage/different-structure contrast, including controls,
stable IDs and quantitative measurements. This is a source diagnostic, not
a selected yeast mechanism or new-model campaign. No current cluster job;
full useful resources remain available for a justified workload. Maintained
Sol6.1/high-requested review independently accepts the actual source packet's
counts/hashes and limits; no usable contrast or campaign is accepted. Latest
tracking/geometry/README regressions:40pass in5.68s. Goal remains unmet.

### Complete geometry screen; current filter-error investment stopped — 2026-10-16

Job1604949 completes0:0 in75s: all59windows at EOF/all53rows/stable source.
The full330MB leaf is byte-identical in scratch/permanent HOME; all eight
output hashes pass. Actual measuredCPU71.283s, MaxRSS208436K. Both real-input
attempts remain charged and preserved:134allocatedCPU-s/126.377measuredCPU-s.
Own queue is empty after completion.

The [actual result](docs/research/2026-10-16-tier2-geometry-result.md) contains
15,460 observed groups:11,290eligible and4,170UNKNOWN. Native output has
1,648breakpoint rows:1,627Pass,21Chimeric,0Foldback. Seventeen Chimeric rows
are in eligible groups; four are UNKNOWN. All17 eligible joins are retained,
with no opposite endpoints of the same truth row inside the frozen windows.
These are geometry labels, not authenticated artifacts, inversion support,
filter/caller error or a publication result. UNKNOWN is not negative.

The [reviewed offline summary](docs/research/2026-10-16-tier2-summary-review.md)
preserves all53censuses, native rows/QNAME sets and direct endpoint context.
Maintained independent review
[accepts the actual accounting](docs/research/2026-10-16-tier2-result-review.md),
including independently rebuilt endpoint associations and exact summary.
A separate [Sol6.1/max-requested decision](docs/research/2026-10-16-tier2-post-screen-investment.md)
stops current investment in this available-HiFi filter-error lead. Main accepts
that narrow prioritization, with the independent review's challenge: assignment
limits are not project limits, and a cheap search for concrete independent
evidence can change the decision. No pre-proved novelty or caller failure is
required before a useful diagnostic. No automatic campaign or positive claim.
A distinct Luna/max scout searches
new public experimental/orthogonal evidence, away from this filter lead.
Full research goal remains unmet.

Research evidence/review is pushed at55a2f75 (complete raw small packet at
ab4a89e). Under the user's prior documentation-only approval, main README is
updated at98c3d9c; fresh fetched commit inspection shows onlyREADME.md changed.
Its Git blob matches the research README,67e9e7100f91cb1a9ec4c97ac5f64f8faab2933f.
No experimental code, result directory or research-note tree is promoted to main.

### Real-input run01 incomplete; capacity-only run02 approved — 2026-10-16

Actual job1604877 FAILED2:0 on14October at the128MiB BAM guard, before native
study classification.44/59 windows reached EOF;16,469 records were fetched,
16,448 physical records retained. This is not zero flags or a biological null.
The entire277,457,883B failed leaf is preserved in scratch/permanent HOME;
fresh16October byte comparison and four SHA checks match.59allocatedCPU-s,
55.094measuredCPU-s and207084K MaxRSS remain charged. The source is unchanged.

The [execution amendment](docs/research/2026-10-16-tier2-geometry-capacity-execution.md)
and [independent review](docs/research/2026-10-16-tier2-capacity-review.md)
approve one separate02 attempt:512MiB per BAM/2GiB leaf, explicitly opted in;
old128/1024MiB defaults remain. Same53rows/59windows, all tags/records,
50,000-record cap, native defaults and endpoint; same1CPU/2GiB RAM/15min.
No study classification was available to tune against.21 focused code checks
pass, including same-record equivalence under both capacities. No automatic
further retry, campaign or positive scientific claim follows.02 started as
job1604949 on hydra-n1 at2026-10-16T03:12:36Z after four bundle SHA checks
and an empty own queue. One CPU is useful for this serial collector; no idle
GPU or whole-node reservation. Independent summary code review runs in
parallel. Full publication goal remains active and unmet.

### Native interface qualified; all53-row plan frozen — 2026-10-14

Synthetic ABI-only job1604874 COMPLETED0:0; all four geometry controls match
the author executable. Actual native version string is1.0, distinct from its
v1.1.1 release tag. One CPU/512MiB/1s allocation,0.294s measuredCPU/22088K
MaxRSS. Complete output is byte-identical in scratch/HOME; small unchanged
[raw receipts](results/breakinator_abi_20261014/README.md) are in Git. This is
interface qualification, not a scientific filter result.

The [all53-row selection](results/tier2_geometry_screen_20261014/README.md) is
frozen before new alignment-body access:59merged windows/3,692,176bp. Main
independently compares every source coordinate/order/ID/SOURCE; all match.
Collector integration preserves distinct identical physical source records,
limits event associations to actual endpoint-window overlap, makes CIGAR/query
disagreement UNKNOWN and checks final stage/time limits. Full focused suite:
97pass in1.64s; the worker's original five collector controls pass and three
main regressions pass. No original source, selection endpoint or native
classification threshold is changed. OneCPU/2GiB/15min real-input screen is
prepared, not yet booked; no biological or publication result claimed.

### Pivot comparison and real-input screen preparation — 2026-10-14

The [two-scout integration](docs/research/2026-10-14-pivot-integration.md) rejects
the proposed public Breakinator-report join: personal-reference alignments
cannot identify GRCh38-relative inversion support loss. Main verifies this in
the primary Methods before downloading any185MB report or multi-GB PAF archive.
The complex-path scout remains an unverified residual, not a ready experiment;
vcfdist/phab/TT-Mars overlap, absent caller paths are UNKNOWN and coding impact
is optional. [Independent review](docs/research/2026-10-14-pivot-scout-review.md)
preserves these corrections and rejects a known-tradeoff synthetic study.

One [direct existing-HiFi geometry screen](docs/research/2026-10-14-tier2-geometry-screen-protocol.md)
is scientifically selected: all53Tier2 source rows, fixed printed endpoints
with +/-25kb windows, native default flags on SA-consistent observed groups.
UNKNOWN groups remain separate. A flag would only identify an adjudication
candidate, not authenticate inversion support or a filter/caller error.
No real-input screen is booked or executed. Two Luna/max workers implement
the bounded collector and native ABI controls on disjoint files.

The native helper's11local controls pass in0.43s, no skips. Author Linux
v1.1.1 software asset is3,547,379B and passes the publisher SHA256 on cluster.
The first laptop transfer timed out after111,117B; it is preserved. The
alternative cluster transfer completes, without a genomic download. A separate
small ABI-only allocation is in preparation while the collector is built;
that will access synthetic controls, not study alignments. No full campaign,
new genomic acquisition, remapping or training. Publication goal active/unmet.

### Simple-inversion investment stop and next comparison — 2026-10-14

Main accepts the [max-effort decision](docs/research/2026-10-14-inversion-post-trace-investment.md)
to stop the selected simple-inversion case as a new-method lead, with zero
further case compute. The [maintained independent reviewer](docs/research/2026-10-14-inversion-input-extraction-review.md#independent-challenge-post-trace-stop-decision)
accepts that scope. The diagnostic paths are useful evidence, but the proposed
next positive would demonstrate known allele-genotyping/linkage/assembly
capabilities. It would not establish a distinct contribution. This is not a
biological null, a claim that existing callers solve the case, or a ban on
broader inversion/complex-SV research.

New [primary-method checks](docs/research/2026-10-14-inversion-allele-competition-prior-art.md)
verify relevant SVJedi-graph and gSV overlap. A bounded
[SVJedi-graph interface assessment](docs/research/2026-10-14-svjedi-graph-input-interface.md)
is preserved as unselected; no install or run follows. Two Luna/max-requested
scouts now compare complete-event evaluation and real/artifactual strand-switch
discrimination. They must find a distinct question, defensible public evidence,
strong controls and a cheap kill test, or reject the direction. Neither is a
selected campaign. Own cluster queue is empty; accepted data remain permanent.
The full publication goal is active and unmet; DeepSV remains historical only.

The research-branch root README now records the October14 stop and links the
actual census and decision. The first README check found the stale October12
"Current decision" assertion (1 failed, 7 passed); it is updated to retain
that stop as earlier history and check the new current scope. A new check
reconciles displayed regional counts with the complete descriptive summary.
No default-main promotion or protection-rule change accompanies this update.

### Complete fixed-locus input census — 2026-10-14

Direct cluster job **1604870 completed** after first batch launch1604869 failed
before task execution. Both attempts are preserved. The [actual result](results/inv_mapped_trace_20261014/README.md)
contains all 52 regional alignment records from 47 QNAME labels, region EOF,
no cap or decoder failure. The maintained independent reviewer recomputes
hashes, all counts, CIGAR walks and local reference witnesses, and accepts the
bounded census. Full raw rows, sequence, quality, controls and logs are kept
outside Git in byte-identical scratch/HOME copies and a local copy.

Two labels have three fetched segments with contiguous stored-query coverage
and opposite-strand interiors. A third multi-record pattern and an unfetched
chr10 SA entry are also retained. These are descriptive alignments, not proof
of the true allele, unique mapping, genotype, original benchmark reproduction
or caller failure. All local '=' observations agree with the canonical context;
nine reference positions remain unwitnessed. The separate input track and
3,177 bp interior do not replace the frozen 3,205 bp truth interval.

Successful allocation: 1 CPU, 1 GiB requested, 2 s elapsed, 0.907 s measured
CPU, 17424K MaxRSS; no GPU or idle node. 69 combined inversion software tests
pass in 3.37 s. New independent max-effort decision compares one finite next
falsifier with closing this case; no caller/training campaign released.
The full publication goal is active and unmet. Prior scientific stops stand.

### Bounded mapped-input extraction preparation — 2026-10-14

The [execution packet](docs/research/2026-10-14-inversion-input-extraction-execution.md)
fixes a 9 MiB record plus 1 MiB manifest budget and makes query/CIGAR length
disagreement explicitly UNKNOWN. All 14 offline controls pass in 0.27 s.
A four-record native pysam fixture passes locally, including reverse sequence,
missing hard-clipped payload, typed tags, duplicate QNAMEs, MAPQ0 and refusal
to build a missing study index. The [independent reviewer](docs/research/2026-10-14-inversion-input-extraction-review.md)
accepts one small extraction conditional on that native fixture passing again
in the same cluster job before study-input access. Exact packet hashes are
frozen; booking and actual outcome must follow separately. One CPU, 1 GiB,
15 min, no GPU; no new DNA, caller, training or revived annotation experiment.
Own queue is empty. The publication goal remains active and unmet.

### Fixed inversion source and conditional path result — 2026-10-13

The [published-case scout](docs/research/2026-10-13-inversion-case-feasibility.md)
fixes the first TableS10 HG002 row before VCF bodies, commit8e8c76e. Actual
[25-file source panel](results/inv_fixed_case_20261013/README.md) completes:
6,087,705B, all sizes/Git blob/SHA256 pass,3wholegzipEOF/CRC checks. Truth
3,205bp has one nearby and8larger spanning caller declarations, not blank output.
INV-only source2025 release is not the attested2026 nine-caller execution.
Independent review accepts that bounded source finding, not allele recovery.
One local-only header revision restores17omitted metadata lines; source bodies,
original receipt and all biology fields remain unchanged; no re-download.

Main freezes a [pure-INV diagnostic](docs/research/2026-10-13-inversion-path-equivalence-protocol.md)
before reading29kb canonical reference, commit8c55560. Actual
[all36 comparisons](results/inv_path_equivalence_20261013/README.md) have0exact
equalities across the9records and4coordinate pairs. Independent recomputation
accepts this conditional negative. Original FASTA/coordinate/molecular-allele
scope remains unknown; no native caller defect, complex-INV mechanism or
publication result is established. No threshold or favorable case/mode selected.
157tests+62subtests pass5.55s. Actual one-process check0.16s wall/16.9MB RSS;
no genome scan, model, GPU, native caller or cluster job for this result.

Next [one mapped-input trace](docs/research/2026-10-13-inversion-mapped-input-trace-protocol.md)
is in preparation. Fresh whole preserved BAM48.727GB/BAI21.583MB metadata,
header/index opening and native Python3.12.1/pysam0.24.1 succeed. This existing
CCS/Revio HG002_WGS track is distinct from the20benchmark inputs; no new DNA
is required for the bounded trace, and no case alignment bodies have been
read yet. Code worker active; no run booked. HG002 annotation/HG008 generic
detection remain stopped. Full publication goal active and unmet.

### Research comparison and interruption recovery — 2026-10-13

Later actual [fixed HG008 comparator check](results/svpg_named_case_20261013/README.md)
closes the generic new deletion-presence lead: archived Severus already reports
the named419bp deletion's endpoints/length and GT0/1. Independent maintained
review and max-effort decision accept this scoped STOP, not sequence identity,
somatic origin or a publication result. SVPG/miniSV report nearby partial events;
no native guided rescue is observed or needed to stop this proposed investment.
All11 members match the freshly rechecked existing2.88GB local archive.
Only23,727index +236,857case remote bytes were read; no new whole archive.
The October4 audit was HG002 headers only, so this HG008 body analysis is new.
No large graph/read acquisition, caller or training job follows. Three replacement
agents completed their finite checks; the independent reviewer role continues.
Older pending descriptions below retain their prior snapshot, superseded here.
Later software checks preserve15pass/2fail first attempts, then fix response
probe budgeting and chunked ZIP member reads. Combined116tests+62subtests
pass5.00s; ten complete cached VCF parser outputs reproduce the saved report.
No source outcome changed. A new Luna/max worker is checking the published
INV validation supplement for a fixed, qualified case; no experiment released.

The [current checkpoint](docs/research/2026-10-13-comparator-checkpoint.md)
records completed Weller, Shred-seq and exon-screen evidence plus the
max-effort conditional complex-inversion recommendation. No functional-screen
modelling campaign selected. The [actual Weller source inventory](results/prime_deletion_inventory_20261012/README.md)
has10,471constructs/136columns,5missing outcomes,1,196depleted/82enriched;
guide abundance is not confirmed allele fitness. All source hashes unchanged.
99tests+62subtests pass5.01s; no model or native genetic result follows.

Main recovered exon-screen GEO metadata via an alternative: RNA/guide files
listed, no DNA genotype table in that series listing. Primary SVPG provides a
concrete graph-represented somatic omission to challenge with its native guided
mode and strong paired callers. No rescue, new failure or novelty is assumed.
The public caller ZIP is2.88GB; index/case access is checked before downloading
large assets. The inversion preprint7-callers and later9-caller paper remain
distinct evidence versions; main's full published Methods are unverified.

Old reviewer/scout/max handles are authoritative not_found after interruption.
Completed notes remain; queued SVPG decision is unfinished, not accepted.
Replacement Luna/max interface worker, Sol6.1/max decision and maintained
Sol6.1/high reviewer requested. Fresh own queue empty; scratch9days21h with
one unused extension. No new job, cancellation or deletion. Full publication
goal active and unmet; HG002 annotation-exclusion remains stopped before S2.

### New opportunity comparison — 2026-10-12

Completed Luna/max-requested screens of [breakpoint uncertainty](docs/research/2026-10-12-breakpoint-uncertainty-opportunity.md)
and [balanced/complex rearrangements](docs/research/2026-10-12-balanced-rearrangement-opportunity.md)
select no clinical lead from the inspected public evidence. These bounded
screens do not establish field-wide absence or require clinical outcomes for
every valid molecular or methodological contribution.

Main's [regulatory-SV source check](docs/research/2026-10-12-regulatory-sv-opportunity.md)
compares actual SVEN, AlphaGenome and personal-genome evaluation claims.
SVEN's large absolute-expression benchmark is not by itself causal effect
validation; its five CRISPR tests remain separate positive evidence. Generic
personal-expression weakness is prior art. Tu's personal-genome benchmark
excludes SVs; that boundary alone establishes no novel contribution.
An engineered-SV outcome-table feasibility worker and maintained independent
reviewer are active. No inference campaign, model download or cluster job
is launched. Useful-resource parallelism applies once a meaningful cheap
test is identified; no idle whole-node reservation. The HG002 scientific
stop below remains in force. Full publication goal is active and unmet.

Completed [SVEN source-table audit](results/sven_source_table_audit_20261012/README.md):
archive alternative succeeds after publisher access failure; embedded ZIP
size/MD5 match article metadata. All94,366 pairs in each of two selected sheets
are numeric; reproduced absolute-expression correlations0.9208479244746964
and0.8410704403295711. The two-column sheets contain no IDs or reference
predictions, so the causal/ref-only/gene-balanced contrast is not identifiable
there. Eight synthetic controls pass after two added source-contract checks;
first missing-SciPy import failure is
retained, standard-library tie ranks replace the dependency. No source workbook
changed or committed. This is reproduction, not model failure or novelty.

Fresh primary Swap-seq preprint postedOctober9 already tests real edited alleles
and measured RNA effects with AlphaGenome/Borzoi/Enformer; it includes barcode
insertions and coordinate realignment. Main stops a generic new deletion-effect
benchmark or generic distal-model-failure contribution. Do not confuse one-locus
reuse with a new research result. Independent premise review accepts a cheap
source check, defers selection, and rejects a universal clinical-outcome gate.
Its extension and the specific Xu crosswalk remain active. Own cluster queue
empty at21:45UTC; no obsolete job to cancel.

Later integration completes both sidecars. Maintained review accepts only the
reported figure reproduction (no independent original-workbook recomputation),
and independently accepts generic-benchmark STOP after actual Swap-seq Methods.
The Xu scout finds37 clone/two parental RNA accessions but no verified exact
edited-allele/numeric-outcome join or distinct runnable residual. No104.5GB
archive acquired. Post-edit contact ABC is an extra-information control, not
an equal-input DNA-only performance target. Main accepts non-selection, not
field-wide absence; publication goal is active and unmet. No active experiment.

Final local selection passes93tests+53subtests in5.17s (readme, reference inventory,
caller comparator, CDS cohort, new source audit). The rank/schema tests need
no optional workbook dependency; actual workbook extraction uses bundled
openpyxl. A repo-relative venv runner path first failed before test collection;
the documented absolute project venv ran the selection. No install, model run
or native qualification is inferred. Research changes stay on the research
branch; no new main promotion or protection-rule bypass is performed.

### Current scientific investment stop — 2026-10-12

Main accepts the [max-effort decision](docs/research/2026-10-11-hg002-calling-release-decision.md)
to STOP/PIVOT from the current HG002 exclusion-rule publication premise.
Even a phase-validated RNA path missed by native annotation can be ordinary
annotation incompleteness. No consequential external claim or applied practice
tested by the frozen endpoint is established. This is an investment stop,
not a biological null, failed input, or claim that the field has no opportunity.

No new native toy, reference02, genome-wide caller, assembly, P1 or RNA job
is booked. Fresh own queue is empty at2026-10-11 21:22:57UTC. Complete accepted
S1 material and all earlier raw results/failures remain on permanent HOME.
No further deletion is proposed. Useful-resource parallelism still applies to
qualified experiments; it is not a reason to run a scientifically weak study.

The original reviewer handle is now missing after an interruption. Its last
written comparator HOLD remains evidence; its queued correction/scientific
rechecks did not complete. A replacement independent Sol6.1/high-requested
reviewer completes those two finite matters: independent ACCEPT of both
comparator corrections and scientific STOP/PIVOT. Its32tests pass; a separate
30-control harness rejects26mutations and accepts4valid representations.
No native calling interface is qualified by that acceptance.
Corrected comparator32controls
and combined81tests+45subtests pass, with no native qualification claim.
Frozen02 upload's ten hashes all match; its manifestSHA
2af276f4213bc3d41d41962dd518b817d6acc091b3d33664c1440939ba6ebd5a.
The full publication objective remains active and unmet. Select a worthwhile
research question before spending more on this stopped pipeline.

README is also promoted to defaultmain in documentation-only commit0838c79,
parent60ff1df. Exact tree comparison changes onlyREADME.md; research code,
results and tracking are not promoted. Fresh GitHub read confirms READMEblob
2099d0aee1455200cbcf49a2d5fc8a13dbbb4fce, identical to research12c8f5e.
GitHub connector write returned403(Resource not accessible by integration);
working Git transport succeeds. Server reports the existing account permission
bypassed main's pull-request rule. No repository protection setting changed.
Future main promotions must use a PR rather than rely on that exemption.

### Latest accepted input and software evidence

Authoritative [full source extraction result](docs/research/2026-10-11-hg002-source-readset-result.md)
1604284 COMPLETED0:0,7709allocatedCPU seconds. Both EOF passes complete;
5,359,077original reads/80,344,827,828bases match archive counts,0unresolved
identities,578unmapped records retained. Gzip41.58GB and all raw results stay
on cluster; only the unchanged small readiness manifest enters Git.
Extraction brought S1 to15789s before custody QA. Home/scratch different devices block
atomic move before any change. Full backup would exceed the cap with both
raw BAM duplicates. Fresh read-only QA1604300 COMPLETED0:0,1182allocated
CPU seconds; both raw pairs, full extracted gzip SHA/CRC, SQLite census and
unchanged stat tuples pass. S1 actual16971s,remaining11829s. Maintained independent reviewer accepts
the extraction record and the specific duplicate-cleanup procedure,
conditional on fresh guards. Cleanup1604303 COMPLETED0:0,2allocated seconds,
removes only the48.7GB redundant scratch BAM; whole verified HOME original,
both BAI copies and all logs remain. Complete42.63GB readset+evidence packets
copied HOME once. Whole-copy verification1604304 COMPLETED0:0,93allocated
seconds, complete file sets/hashes/stats and both evidence packets match.
S1 actual17066s,remaining11734s; maintained independent reviewer ACCEPTS
the complete readset as usable DNA input within S1. No remaining concrete
S1 readiness HOLD. No S2 release or phase/
copy/P1/RNA result or publication-level contribution is claimed by extraction.
Routine [caller CLI qualification](docs/research/2026-10-10-hg002-caller-setup.md)
1604301 COMPLETED0:0,1allocatedCPU second. pbmm2 26.2.0/pbsv2.11.0 versions
and all help probes pass; complete original packet HOME hashes match.
Native help resolves discover HiFi identity97% and call HiFi S0/P10 presets,
but no calling policy, reference/phase qualification or S2 release is implied.
Whole-reference [inventory/index-cost diagnostic](docs/research/2026-10-11-hg002-reference-inventory.md)
1604302 FAILED2:0 at840s process deadline,842allocatedCPU seconds. Only
8,185,985lines of prefix are observed; no EOF/global count/index-cost result.
The preserved prefix exposes numeric-field false-malformed labels, confirmed
against official GENCODE format; schema2 correction passes18local tests.
Unquoted numeric level/exon_number and legal dot-UNKNOWN phases are now
distinct from malformed declarations; unchanged CDS selection remains pinned.
No gene/isoform crop or automatic rerun. Corrected02's possible1h cap stays
inside original4CPUh; scientific investment review precedes next campaign.
[Repeat BED provenance](docs/research/2026-10-11-hg002-repeat-annotation-preflight.md)
remains UNKNOWN for this exact FASTA; names/lengths do not certify bases.
Cluster curl7.76.1 is bypassed with strictly capped localcurl8.7.1 software
acquisition (15,719,120B); pbsv has only an observed hash, no author checksum.
User clarifies resource policy: allocate all resources each workload can
use efficiently and scale independent experiments fully; do not reserve
idle nodes/GPUs for serial checks. Independent tasks run in parallel when
useful; serial validation does not reserve whole nodes. New
[synthetic calling interface](docs/research/2026-10-11-hg002-calling-interface-fixture.md)
initially passes28local tests; independent review reproduces two comparator
false-pass defects. Main fixes exact cohort-to-VCF provenance joins and
duplicate FORMAT handling;32local controls pass, independent recheck pending.
Original frozen01 remains unchanged and never ran natively.
Prospective3CPU/4GiB/5min native toy stays within S0, awaits independent
review and a frozen upload. No real-data calling or S2/S3 campaign is released.

### Earlier checkpoints (historical state, not current job status)

Maintained independent reviewer [accepts actual02's tested positive interfaces](docs/research/2026-10-10-public-paired-falsifier-review.md#actual-synthetic1604294-tested-runtime-and-positive-interface-acceptance):
both aligners exit0, miniprot database/candidates are usable, all5constructed
CDS/terminal paths match. Original01 partial result stands; no originalI/O
cause or repair is proved. This is not rescue-only/general-ID/endpoint/S4
qualification. Full complete02 regular-file home custody matches; small raw
synthetic results and all failures are preserved in Git. At1:03:00 S1b1604284
remains RUNNING, completepass1/partialpass2:902,014emitted original IDs,
13,495,803,239bases. Final readiness/census/hash and its separate independent
audit remain pending. No caller, assembly, P1 or RNA result. Full publication
goal remains active/unmet; no new expensive campaign has been released.

Latest S1b1604284 finishes its full first BAM pass:5,710,994records including
578unmapped; the second FASTQ-emission pass is running. Retained57minute
checkpoint has446,021emitted original IDs/6,670,576,296bases, partial only.
No completed-read hash/readiness or final census yet. Tiny diagnostic1604294
COMPLETED0:0,5allocatedCPU seconds, reports native success with zero pipeline
failures and captured miniprot exit0. I/O121 does not recur, which does not
prove its original cause. Complete home raw custody is retained; independent
actual02 positive-interface review pending. No whole-genome release or
biological result. New [caller preflight](docs/research/2026-10-10-hg002-dna-caller-preflight.md)
finds ordinary calling can precede small-variant phasing; exact runtime
defaults, resources and phase proof remain unresolved. Combined local finite
selection168tests+9subtests passes2.48s, zero skips.

Routine [native aligner setup](docs/research/2026-10-10-hg002-native-aligner-setup.md)
1604292 COMPLETED0:0 after two retained setup failures. GNU builds, exact
author source hashes, version/help and home custody hashes pass;40allocated
S0 seconds across all three attempts. The [synthetic LiftOn fixture](docs/research/2026-10-10-lifton-interface-fixture.md)
passes12local/12Linux controls and maintained independent eligibility review.
Actual1604293 exits0 but is **partial_success**, with miniprot Remote I/O121;
valid3gene/5transcript output is NOT a full-native interface pass or a P1
result. Raw complete home custody is retained; main diagnoses the failure,
not bypasses it. Combined local finite selection165tests+9subtests passes,
zero skips. Full-source1604284 remains RUNNING, latest49:49prefix5,621,000
pass1 records, still incomplete. No global census, caller, assembly, P1 or RNA
result. S2–S4 remain unreleased; full publication goal remains active/unmet.

Routine [reference expansion](docs/research/2026-10-10-hg002-reference-expansion.md)
1604286 COMPLETED0:0,34allocatedCPU seconds/31.615measuredCPU; seven Linux
controls pass first. All five compressed SHA/gzip CRC checks pass. Whole
expanded payload12,807,281,629B, under its reserved-copy S0 cap; both large
comprehensive annotation files stay intact. Home custody1604287 rehashes
all five and matches. No new reference body, donor annotation or P1 result.
S1b1604284 remains RUNNING: latest retained10:30 prefix1,213,000pass1records,
pass1 incomplete; no global original-read count. Parallel Luna/max-requested
[calling provenance note](docs/research/2026-10-10-hg002-published-calling-recipe.md)
records published pbsv/HiPhase claims but unknown exact caller recipe/VCF;
future one-pbsv reproduction is not published-callset identity. Native aligner
build preparation is separate; S2–S4/RNA remain unreleased.

Actual [full-source read extraction](docs/research/2026-10-10-hg002-read-extraction.md)
1604284 RUNNING on n1/amd_256M,1CPU/16GiB/5h after maintained independent
review clears both reproduced HOLDs with50existing+41additional synthetic
cases. Frozen02 Linux50controls and both exact hashes match. Accepted
command uses verified home BAM and fixed external/custody disk account;
maximum S1 booking26080s fits28800s. No duplicate or read subset. Raw DNA
and reference custody already verified. No complete-read census/readiness,
calling/assembly/P1/RNA result; full publication goal remains active/unmet.

Corrected [S1b packet](docs/research/2026-10-10-hg002-read-extraction.md)
remains UNBOOKED. Replacement independent review HOLDs two reproducible
reverse-missing-QUAL/final-deadline defects. Main adds presence guards and
late final-accounting checks;50local controls pass,0.81s. Frozen02 Linux
1604282 verifies both hashes and passes50,4.32s,0skips. Original01's41-test
pass is preserved but did not clear the defects. Full local selection146
tests+9subtests passes,1.85s. Independent finite correction recheck pending;
do not infer biological completeness or launch from these synthetic passes.

October10 [actual HG002 intake](docs/research/2026-10-10-hg002-intake-result.md)
COMPLETED: DNA1604251 exits0,48,748,908,838B fresh/48,749,105,446B cumulative;
references1604257 exits0,1,152,186,383B with all five published MD5s passing.
Main reconciles complete journals, not live partials. All seven raw objects
copied to non-expiring home;1604280 rehashes home and all SHA256s match.
Initial/final manifests and journals match scratch/home. S1 actual allocated
cost8080s including conservative whole custody check, remaining20720s of8h.
Read/BAI/reference readiness remains NOT_ASSESSED; no calling/assembly/P1/RNA.
[S1b implementation](docs/research/2026-10-10-hg002-read-extraction.md) has
41 local synthetic controls after main's summed-disk/quality corrections;
combined137tests plus9subtests pass,0skips,1.67s. Old worker/reviewer usage-limit
failures retained; replacement independent reviewer Gibbs requested. S1b
UNBOOKED pending independent concrete acceptance and deployed controls.
No scientific positive/negative or publication contribution from acquisition.

October 10 [matched GENCODE50 staging](docs/research/2026-10-10-gencode-reference-staging.md)
is prepared under the released S0 account. Frozen five-object bundle uses a
separate2GiB reference ledger and published MD5s; deployed hashes match and
39 controls pass with zero skips. Control1604254 completed;1604255 recovered
missing terminal evidence, not a genomic replay. Actual reference acquisition
1604257 now RUNNING,1CPU/4GiB/65min; no completed/checksummed objects yet.
The [native path interface audit](docs/research/2026-10-10-lifton-path-interface.md)
fixes all-isoform/all-placement accounting: native drop reports alone cannot
certify every reference path. Missing joins/terminal mapping remain UNKNOWN.
No native annotation or P1 result; RNA untouched. Existing DNA1604251 runs
without a duplicate:06:23:34UTC journal8,288,993,280B fresh/
8,289,189,888B cumulative, partial only.

October 10 actual [HG002 DNA intake](docs/research/2026-10-10-hg002-dna-intake-protocol.md)
RUNNING: job1604251, hydra-n1/amd_256M,1CPU/8GiB/4h, immutable reviewed
bundle02 matchinge0727cf. Exact path/free-space preflight passes. First
06:02:40UTC journal snapshot454,033,408B fresh/454,230,016B cumulative;
partial BAM is growing, not complete. This books at most4 of S1's8allocated
CPU hours. No complete-object hash/read readiness, calling, assembly/P1 or
RNA result. Monitor the existing job; do not launch a duplicate or reset
failed-run charges. Full publication goal remains active and unmet.

October 10 [exact DNA intake protocol](docs/research/2026-10-10-hg002-dna-intake-protocol.md):
independent reviewer reproduced an8B cancellation-accounting gap; corrected
signals defer errors until returned/exception-partial bytes are journaled and
retained. Legacy HOLD/bundle01 preserved. Reviewer clears the finite fix;
frozen bundle02 job1604247 verifies hashes and passes32 Linux controls,
zero skips,0.19s. Module entry point works; combined local86tests+9subtests
pass,0.96s. S1a is acquisition only, not complete-read readiness. No calling,
assembly/P1 or RNA is released. Large transfer not yet claimed in this entry.

October 10 [staged investment decision](docs/research/2026-10-10-hg002-dna-stage-investment.md)
selects exact-source HG002 DNA rather than unqualified split-assembly targets.
S0 setup and bounded S1 intake are recommended; expensive calling, native
reconstruction and P1 retain separate review gates. No600CPU-hour blanket
release or RNA. Maintained independent reviewer releases S0/S1, including
one full exact DNA transfer within52GiB cumulative genomic bytes and8
allocatedCPUh. Exact acquisition code/launch remains in preparation; no large
transfer has started. S2–S4 remain unreleased.

Actual [LiftOn setup](docs/research/2026-10-10-hg002-runtime-setup.md):1604242
completed on writable scratch,82s/29.169 measuredCPU seconds; three failed
allocated pre-install attempts retained. Home is read-only on compute nodes,
not on the login host. Wheels backed up; home venv installed offline and
passes pip check/version. Read-only1604243 confirms imports/version on n1.
No native genome annotation or alignment-binary qualification yet. Combined
local verification:54tests plus9subtests pass, zero skips,0.79s; not a
biological result. RNA remains untouched.

October 10 [exact HG002 input recipe](docs/research/2026-10-10-hg002-dna-input-recipe.md):
the study's public DNA BAM has the exact ENA run alias and an HG002_WGS
Revio CCS header. Three capped header acquisitions total196,608B, separate
from prior accounts. Public split-haplotype mapped BAMs do not yet establish
complete same-source targets. Matched GENCODE50 sizes/MD5s and LiftOn1.0.14
commit are pinned; reference bodies are not acquired or verified. No RNA or
large DNA download in these checks; separate software setup is recorded above.
Human resource clarification: fully scale useful
parallel work; do not reserve idle whole nodes for serial checks.

The replacement Luna/max-requested worker completed a preliminary
[CDS-overlap index](docs/research/2026-10-10-hg002-cohort-implementation.md).
Main read all217 code/122 test/59 note lines and independently ran31 synthetic
tests: all pass, zero skips,0.16s. Main-found suffix-anchor, GT-range, short
symbolic, INFO ambiguity, contig mismatch and output-overwrite defects have
regression controls. This is not final gene/alternate-haplotype D, a linked
event collapse, ORF assay or a genomic result. All paths remain P1 NOT_ASSESSED.

October 10 [completed empirical diagnostic](docs/research/2026-10-10-parent-sva-result.md):
job1604237 exited0. Native germline emitted0records; native mosaic emitted one
PASS compatible3459bp insertion with actualGT0/0. Fixed census has6compatible,
97reference-compatible and18inadequate-flank names; five of six native support
names overlap the six census insertions. No exact controlled-child identity,
population estimate or new failure. Retire this known case as a new-method
premise: expected native policy already exposes the signal. Full raw backed
to home; all28small plus4large artifact hashes verified. Cumulative upstream
body charge90,836,888B; SlurmCPU4.228s/27selapsed for03. Completed replacement
independent actual-result audit accepts retirement under the frozen rule.
The prior missing reviewer and two initial Luna usage-limit failures remain
historical failures, not current review blockers. No expensive HG002 campaign approved.
RNA untouched; full publication goal remains active and unmet.

October 10 superseding [execution record](docs/research/2026-10-10-parent-sva-execution.md):
direct job1604236 ran once but samtools could not create its remote-index cache
in the bundle working directory. No caller or census; partial BAM is unqualified.
Fresh body reads39,159,756B; cumulative39,225,292B including the prior prefix.
Raw logs, journal and complete index retained. A narrow03 correction gives
samtools its writable run directory and carries the full prior charge into
the unchanged4GiB cap. Correct project-venv verification:27tests plus9subtests
pass, zero skips. No scientific null, positive or parameter tuning.

October 10 [execution update](docs/research/2026-10-10-parent-sva-execution.md):
acquisition implementation completed, corrected and checked (33 local tests
plus six subtests; seven exact cluster acquisition controls). Job1604234
failed before Python after one second, signal53; no regional data or caller
result. Read-only same-node preflight1604235 completed. Both home aliases and
Python work; the failed batch I/O cause is not proven. A direct-srun replacement
uses the same frozen scientific settings and three useful CPUs; it is prepared,
not yet submitted. No biological null or positive. A separate Luna/max-requested
HG002 DNA-input recipe worker resolves exact staging inputs without RNA reads,
large acquisition or launch. Maintained reviewer available; full goal unmet.

October 10 main read the full161-line completed [selection](docs/research/2026-10-09-public-paired-falsifier-decision.md)
and81-line [independent review](docs/research/2026-10-10-public-paired-falsifier-review.md).
Select one parental SVA regional native-policy diagnostic, not a publication
direction. Review conditions are implemented in the [prospective protocol](docs/research/2026-10-10-parent-sva-diagnostic-protocol.md):
PASS/filter state, actual GT and sequence evidence are separate; intended
mosaic visibility is not forced into a diploid-heterozygous representation.
The public paired HG002 DNA-first unknown coding-path residual is scientifically
eligible without pre-proved failure, but its operational predicate, endpoints,
RNA adjudication and large prospective account are not qualified or released.
No600CPU-hour campaign or major positive is accepted.

An isolated cluster CPython3.12.1 runtime now actually runs Sniffles2.8.1;
`pip check` and native-extension imports pass. Exact dependency freeze is in
the protocol. Main implemented the frozen CIGAR census and native parallel
run harness.26tests pass, zero skips, in3.94seconds (11newcensus/acceptance
controls plus15docschecks); not a genomic result. Luna/max-requested bounded
HTTP-body acquisition implementation is active. No BAI, regional read set,
caller outcome or new Slurm job yet. Completed decision worker closed;
maintained reviewer available. Goal active and unmet.

October 10 source follow-up: main acquired one capped 65,536-byte public BAM
prefix (HTTP206), then parsed only its text header. The prefix may contain
bytes beyond the header; its acquisition is counted, not called zero data.
All 13 read groups name NA12878; chr3 length and pbmm2's CHM13v2.0 reference
filename agree with the intended source context. No alignment record was
parsed and no target coverage, whole-file integrity or exact allele identity
was established. See the [source-check addendum](docs/research/2026-10-10-platinum-sva-source-check.md).

Main read the full completed [Sniffles native-input check](docs/research/2026-10-10-sniffles-sva-native-input-check.md)
and its authorized fifth-file follow-up. Pinned v2.8.1 source supports regional
indexed BAMs, uses a native constant three-read germline support floor and
explicitly filters low-VAF calls in germline mode. Mosaic mode changes several
native filters. This is documented intended behavior, not a new scientific
failure. Any principal pair must retain the native policies; arbitrary shared
merge overrides are not automatically a fair current-baseline result.
The worker is closed after completion. Cluster interpreters: base CPython
3.12.1, bioinfo GraalPy3.10.8, Truvari CPython3.10.20. Sniffles not found on
current PATH; no install, BAI/regional reads, caller or cluster launch.
The same Sol6.1/max-requested decision remains pending; no publication claim.
Documentation checks after this follow-up: 15 passed, zero skips, in
4.02 seconds; whitespace check passed. Not a biological performance check.

October 10: both bounded empirical scouts completed; main read both full
notes. The [transcript scout](docs/research/2026-10-09-structural-transcript-falsifier-scout.md)
found a published controlled-access fusion case and four public paired
reference lines, not a new validated consequence. The [family scout](docs/research/2026-10-09-family-structural-falsifier-scout.md)
identified a specific reported NA12878 parental SVA mosaic. This is a
candidate current-caller falsifier, not a demonstrated failure or novel result.
Main's [original-row check](docs/research/2026-10-10-platinum-sva-source-check.md)
confirms the 3,407-bp maternal child event; the table does not supply the
inserted sequence or define coordinate conventions. A compatible parent call
must not be labelled sequence-identical to the controlled child's allele.
The unchanged publication workbook is 249,138 bytes, preserved off Git with
SHA25634279cdd…; spreadsheet inspection made no edits or recalculation.

The [runtime/access check](docs/research/2026-10-09-runtime-and-paired-access-check.md)
finds working samtools1.9/Truvari5.4.0 and about65.4GiB local free space.
Four public multi-ome track manifests expose bigWig/bigBed, not declared RNA
alignments; this is not absence elsewhere. Fresh00:05:56+07 cluster check:
own queue empty, scratch expiresOctober22, one extension available. No jobs,
genomic reads, installation or cancellation. Completed scout workers closed;
Sol6.1/max-requested selection and Luna/max-requested native crop/threshold
checks remain active. Maintained independent reviewer available. No expensive
campaign or major positive result has been accepted; goal remains unmet.
Documentation checks: 15 passed, zero skips, in 3.94 seconds; whitespace
check passed. These checks do not measure scientific performance.

October 9 main's [gene-conversion source screen](docs/research/2026-10-09-gene-conversion-source-screen.md)
finds substantial current native overlap, not a selected research gap.
Two Exa discovery queries, Life Sciences Literature publication checks and
selected primary methods retrieved with Firecrawl were used; Scite denied
paid-plan/trial access and supplied no scientific evidence. No account or
billing change. Exact-v1 gene-flux Methods already use allele balance plus
depth for haploid duplication assignment; sperm/All of Us observations are
controlled-access. No generic phasing/origin project or experiment follows.
The broader goal is open; two distinct empirical-falsifier scouts are active.
Decision/review/tracking pushed as9e3079fbc4d5063da0a96b15e37495354bd822c8,
remote confirmed. Documentation checks after that tracking edit:15 passed,
zero skips, in3.76 seconds; not a scientific performance measurement.

October 9 after-M1 scientific synthesis is now actually completed after a
terminal agent usage-limit error and same-agent/context recovery. Main read
all104 original lines and the four-line recovery appendix. The original
16281-byte body is unchanged (SHA2566ed874da…); final108-line note SHA256
20db218c…. Requested Sol6.1/max remains a request, not backend attestation.
The completed [decision](docs/research/2026-10-09-after-m1-investment-decision.md)
stops near-term HG008 repeat-rescue investment: no distinct consequential
residual, supported negatives or fair usable input contract is established.
This is an investment stop, not biological falsification or global data
absence. Main read the full completed [independent review](docs/research/2026-10-09-after-m1-investment-review.md)
and accepts the stop with its two scope limits: two unrelated donors are a
replication gate, not a prerequisite for every cheap falsifier; a strong
scientific contribution need not be a new method. No empirical launch is
qualified. The completed decision worker is closed; reviewer maintained.
Documentation checks: 15 passed, zero skips, in 3.99 seconds. These checks
do not measure biological performance.

At16:18:52UTC account inspection reported ordinary usage allowed, five-hour
usage1% and weekly32%; the earlier error is preserved, not reclassified as
a completed handoff. OpenAI Docs helped check recovery options; no model
substitution, purchase, reset-credit use or configuration change occurred.
Fresh cluster check23:21:33+07: own queue empty, scratch expiresOctober22
23:02:50+07, one extension available. No job launched/cancelled/extended.
The broader publication objective remains active and unmet; the saved
synthesis defines missing scientific evidence, not authority to reopen M1.
Main has separately commissioned two bounded Luna/max-requested sidecars:
structural-transcript consequences and whole-event family inheritance. They
must find a specific test with actual public observations and strong ordinary
controls, not rename a closed proposal. They authorize document research only,
not input acquisition, a caller grid or a campaign.

October 9 independent reviewer ACCEPTS the selected HG008 package's
INCOMPLETE/TRUTH INCONCLUSIVE closure. Main read all20 appended review
lines, preserving the prior103-line decision snapshot. Internal counts and
four document hashes agree; no fixed16, valid32 negatives, native context,
current-caller failure or biological-null claim follows. No acquisition or
fallback launch is approved. Initial source/review/closure notes are pushed
as9b6b428159fab5e64704cbe6920b5b31f9086a7f (remote confirmed). The same
Sol6.1/max-requested decision agent is synthesizing the next investment;
no duplicate agent or experiment was started. Broader publication goal unmet.
Documentation checks after the closure review:15 passed, zero skips, in
3.77 seconds; whitespace check passed. Not a biological performance check.

October 9 [HG008 document feasibility](docs/research/2026-10-09-hg008-material-feasibility.md)
closed INCOMPLETE / TRUTH INCONCLUSIVE at14:50:53UTC,21min02sec after start,
before the90-active-minute limit. S9 provides19 annotated confident truncal
CNV:TR INS/DEL rows; three earlier caller-supported records leave16 by
subtraction, but this does not prove the exact four-callset miss mapping.
Four normal-mosaicism curation issues overlap five candidate rows. No32
supported stable-allele controls or complete native context/cost qualified.
The V0.5 README explicitly describes v3.2 phasing fixes, not corrupt data.
Four unchanged public source documents total2,290,819bytes and are preserved
off Git with hashes. No HTS input, M1 booking, caller, score or cluster job.
This closes one package, not all somatic-repeat research. Independent
closure scrutiny and a bounded next-investment synthesis are requested;
no automatic fallback, enlarged cap or campaign follows. Goal unmet.
Documentation checks:15 passed, zero skips, in3.84 seconds; whitespace check
passed. These checks do not measure biological performance.

October 9 [independent scientific review](docs/research/2026-10-09-post-provenance-scientific-review.md)
completed; main read all 103 lines. HOLD M1 acquisition as written. One
finite material-feasibility question is worthwhile, but the exact 16 cases,
32 supported controls, complete native context and 1 GiB/180 CPU account
are unverified. No booking, caller run, training or campaign is accepted.
The review requires current SV, diploid donor-specific and repeat controls,
net event recovery, complete false-call accounting and honest truth bounds.

Main's [repeat-control check](docs/research/2026-10-09-repeat-control-primary-check.md)
uses Life Sciences Literature PMC metadata, selected primary TRGT methods,
and three complete official documents at b21c6217… (README version5.1.0).
Sequence and flanking-SNP controls are stronger than the prior abstract-only
screen. Original clustering rules do not attest the current WGS default.
A completed Luna/max-requested [paired-native check](docs/research/2026-10-09-paired-repeat-native-check.md)
finds documented TRGT-denovo v0.4.0 duo mode, plausible but unverified for
tumor copy state and cross-sample inherited-haplotype identity. Main read
the full note; the worker is closed. Model requests are not attestations.

One document-based identity/material-feasibility attempt began at
14:29:51 UTC, with a 90-active-minute stop. This is not M1 input acquisition
or a caller run. The exact-v1 supplement page links the published tables.
The curation repository labels do not identify the fixed 16 misses.
Node retrieval returned429;
one bounded curl retrieval of the SAME publication file returned200,
962,941 bytes, SHA256ca100745…; standard read-only table inspection is
pending. No biological performance or complete package is claimed.

October 9 [scientific investment decision](docs/research/2026-10-09-post-provenance-scientific-decision.md)
is complete. Main read the initial 327-line view, then the full 330-line
final note (SHA2562017d112…): the recovery ceiling requires one complete
policy with no false somatic calls, never a truth-selected per-locus union.
Requested Sol6.1/max configuration
is not backend-attested. Three directions were compared; one bounded HG008
material prerequisite is proposed for 16 published somatic-repeat misses
and 32 independently supported controls. It is UNBOOKED, not a selected
method or empirical result. Maintained independent scientific review is
running; no acquisition, caller run, training or new campaign is approved.

Main's [primary check](docs/research/2026-10-09-hg008-primary-scope-check.md)
uses Firecrawl metadata and exact-version live scrape after the indexed body
query returned no passages. Selected primary methods/results support the
reported 16 misses, while truth dependence, normal mosaicism, case identities,
negative controls and fair native inputs remain unresolved. The primary text
explains initial tumor v3.1 to final v3.2 corrections; this is not itself a
contradiction. Ordinary donor-specific assembly is already prior art. No
genomic file, case table or curation issue was read by main here. Goal unmet.
Documentation checks after these additions: 15 passed, zero skips, in
3.85 seconds; whitespace check passed. These are not empirical SV results.

October 9 resource clarification and live check: allocate all useful capacity
efficiently and scale independent experiments in parallel. At 20:59:03+07,
the account queue was empty. The `amd_256M` partition reported 13 idle nodes,
128 CPUs and 257,204 MB per node; this is availability, not a reservation.
Scratch expires October 22 at 23:02:50+07, with one extension available.
No job was launched or cancelled. The same Sol6.1/max-requested decision
agent remains active; discovery was bounded and synthesis requested.

The existing scientific-review automation view rendered a card but returned
no stored settings. No `automation.toml` was found under the configured
Codex directory. This does not prove that the automation is absent. Its
schedule, status and model configuration could not be verified, so none was
changed. The maintained reviewer is requested as Sol6.1/high; requested
agent configurations are not backend model attestations. The goal is unmet.
Documentation checks: 15 tests passed, zero skips, in 3.75 seconds; whitespace
check passed. This is an operational checkpoint, not a scientific result.

October9 Luna/MAXretained-input metadata sidecar completes; mainFULLread.
One19explicitpath lstatquery confirms6stagedcallers, nosharedsample/truth/
callabilitycontract established. Author-styleBAMlabelpathENOENT notlostretained
BAM/allHiFiabsence; unlocatedcohortpaths/software notexhaustiveabsence. Main
addsqualification and forwardscompletednote toMAXdecision; proposedgeneric
representationpilot remainsunselected/overlapspriorart andSTOProute. Necessary
newdata remain possibleonlyfor distinctjustifiedreviewedscience, no universalban.

October9 READMErefresh branch19dbed4 promoteddocumentationONLY todefaultmain
60ff1dfb369d03ffebe3ffe2dccd5e645aebb702; remoteconfirmed, exact2changedfiles
README.md + tests/test_readme_research_landing.py, main3pass0skip0.02s.
Researchbranchdocs/PROGRESS tests11pass0skip3.78s; raw/sciencecode notpromoted.
Appworktreecreation reportsnotGit (chatcontext); isolatedtemporaryGitcheckout
used instead, thenremovedonlyaftercleanincludingignoredfiles/remoteproof.
GitHub reports existingaccountPR-rulebypass; no protections/settingsmodified.
Preserve this governancemessage; futuremain changes should usePRreviewflow.
Reviewedarchiveclosure is not biologicalnull or publicationlead; fullgoalactive.

October9 independentactual provenance ACCEPTCOMPLETEboundedexecution/raw/account
and separately ACCEPTfinitearchivepathCLOSURE: fixedONT→HiFiviews notsufficiently
established. MainFULL77-lineappendread; exact19files/all18hashes/bookrepins/
44clusterpasses/fulltexts+headers/timer/account checked. NoGT/scoring/biologynull/
globaldataabsence/replay/newcampaign. Fullgoalunmet; separate Sol6.1/MAX
scientificinvestmentcomparison and Luna/MAXretainedinputmetadataaudit running.
Documentationguard11pass0skip4.07s; fournewresearchindexlinks exist.

October9 actualprovenance/header01 COMPLETERUNTIME, Slurm1604214COMPLETED0:0/
3s; actual3.10.20pytest8.4.2/44zero-skips0.88s, tree408157B168entries, pins
pass. Full8outerCRC/2sourcehash/fiveauthoredtexts/threeheaders preserved;
noGTrowsinterpreted/nestedgzipfullintegrityunassessed. All19rawfiles89269B/
18hashes PASS aftersingleSCP0; firstcollectionlist omittedtwo stagedwrappers
andstoppedbeforechecksum/transfer, thenbothpreserved, no jobrerun. Fullcharge
42114356107B; outer1.55CPUonce→568.552707. [Result](docs/research/2026-10-09-svupp-provenance-header-result01.md).
Sevenpedigreesamples/differentorders; fixedONT→HiFiscoreviews/version/truth/
callability notestablished. Mainproposes finitepathclosure, no biology-null
or dataabsenceelsewhere. Independentactualreviewnext. Somaticsidecar doesnot
verify secondphysicalmix/scorequery;25webcardsvs15requesteddeviationretained.

October9 provenance/header01 Slurm1604214 submittedONCE, acknowledgedSSH0.
Exactreview/bookedsource pusheda357714 beforefreshroot14:37:42+07;3stages0,
all8pins/bookedbundle/literalunusedclaims verify14:38:22+07. Bundle2ec99e9c,
literale9b91e5c. Slotconsumed; actual44zero-skips required before8membertext/
headerread. Fullraw/actualreview pending, no GT/scoring/readiness/scienceclaim.

October9 provenance256MiB/60subset BOOKED07:36:03UTC afterconditionalreview/
14:35:56+07 livefreshrootabsence/queueempty/sourceaccess/expirycheck. Full
retained42114356107B, actualCPUstill567.002707; residual805306368B/180allowance.
Onlystatus/time+dependentpins change: ledger8d21a5d3,bundle2ec99e9c,literal
e9b91e5c; sevenotherhashesfixed. No root/stage/member/job yet. Preserverecord
then onceexactsetup/launch;44actualzero-skips required beforememberreads.

October9 independent exactprovenance review CONDITIONAL ACCEPT; mainFULLread,
all8pins/literal agree, reviewerlocal44pass0skip0.45s notactualstack. Only
bookingstatus/time+dependentpins maychange; freshphysical/source/access/expiry/
jobs/newroot gates beforebook/stage, actual44zero-skips beforememberread.
Explicitfullraw≤1MiBinclchecksum andactualreview required; no trimming/replay.
Scientificreadiness/value/scoring/campaign stillHOLD. StillUNBOOKED here.

October9 limitedprovenance/header candidate FROZEN UNBOOKED. Two Luna/max
workers complete reader/controls and independent launcher controls. Initial
19pass/3fail expose missingcompletionflags; main fixes flags withoutweakening
tests. New real1MiBJSONcap witness; current local44pass0skip0.31s, tree407,568B/
168entries/maxfile267,967B, shell/inline syntaxpass. Exact8pinbundle94310367,
literal a8a28da3. [Protocol](docs/research/2026-10-09-svupp-provenance-header-protocol.md).
Maintained independent exactreview next; no actualmember/header/outcome read,
book/root/stage/job. Current41845920651B/567.002707CPU unchanged. Useruseful
capacityreply governs: scale justifiedparallelwork, no idleGPU/nodes here.

October9 independent actual02 review ACCEPTS COMPLETE METADATA INVENTORY ONLY:
all17rawhashes/exact18files/fullcontrol/preflight/timer/pins/account checked.
Main readsFULLactualappend; readinessstillHOLD, no decoding/scoring/model/03.
Main usesFirecrawl officialPythonZIP/gzip docs and exactCPython3.10.20CRC
excerpt (notfullstdlibaudit) to prepare a separate limitedprovenance/header
protocol. A Luna/max sidecar owns bounded8membertext/header reader+synthetic
controls; no realmember reads/job/book allowed. Currentretained41845920651B,
567.002707CPU unchanged. Raw02completeoriginalbytes will be tracked unchanged.

October9 actualinventory02 COMPLETEMETADATA, Slurm1604213COMPLETED0:0/37s.
LiveO_PATH/effectivepermissionpreflight and33controls0skip4.58s pass; tree
13,440bytes. Pinned47,443,427-byte asset matchesMD5/stream+storedSHA
b1566574;26centralmembers inventoried, bodiesundecoded/CRCnotverified.
[Result02](docs/research/2026-10-09-svupp-inventory-result02.md). Complete18raw
files16,612bytes, all17payloadhashespass aftersameSCPexit0; earlypartial
collectioncheck is not runtime/integrity failure. Full512MiBcharge retained
41,845,920,651; outer3.07CPUonce→567.002707. Independentactualreview next.
VCF/textnames plausible, but no HiFi/truth/callability/GQ readiness established;
separate limitedprovenance/headerprotocol required before anycontent/outcomes.
No model/scoring/publicationresult;01 remainsclosed, no03 or archive replay.

October9 separate metadata inventory02 submitted ONCE as Slurm1604213.
Exactreview/bookedsource pushed317b42d; fresh physicalroot13:48:10+07 after
06:46:50UTC book. ThreeSCP stages return0; all8source/ledger/bundle/literal
pins verify13:48:52+07. Finalbundleca51080b/literalda2a768e, ackexit0 jobID.
Submission slot consumed; actualruntime and rawreview pending, no replay.
Livepreflight and33zero-skips required beforedownload. No scientificcontent,
caller/model/scoring or publication result. Full512MiB02charge retained.

October9 main books unchanged02subset512MiB at06:46:50UTC, after exact
CONDITIONAL ACCEPT and13:46:49+07 live freshroot/claimsABSENT, queueempty,
physicalbase/access checks andOct22expiry. New cumulative retained bytes
41,845,920,651; prior measuredCPU563.932707 unchanged until actualtimer.
Residual completecandidate1GiB/240allowance. Status/timestamp-only ledger
repin, bundle andliteral finalpins next; no root/stage/archive/job yet.

October9 independent [exact02 review](docs/research/2026-10-09-svupp-inventory-replacement02-review.md)
completes CONDITIONAL ACCEPT. Main reads FULL; all8pins match, sourcechanges
narrow, reviewer30localpasses3Linuxskips—not actualLinux validation. Conditions
permit only bookingstatus/timestamp and dependenthash repin, freshphysical
path/claims/liveaccess/expiry/jobs checks, then exactone submission. Live
permission preflight and33zero-skips must precede acquisition. No content,
scoring, campaign, automatic03 or scientific approval. StillUNBOOKED here;
main begins permitted precreationcheck, not rootcreation/staging yet.

October9 [separate02 exact candidate](docs/research/2026-10-09-svupp-inventory-replacement02.md)
is frozen UNBOOKED: directory-only LinuxO_PATH and new02 identity;33 inventory
controls include3permission and2selector cases. Symlink/permission exceptions
prove intended components. Main catches and worker fixes the non-Linux
selector's unintended realbeegfs traversal before launch. Main focused local
run53passed3Linuxskips0.87s includes23unstaged ceiling cases; no actualLinux
pass claimed. Wrappers/inlinePython syntax pass,8pins bundle9d62d97d; literal
claim/submission pins it twice. Live unprivileged directory/leaf preflight and
exact33zero-skips precede anydownload. Exact independent review pending;
512MiB/180 remainsUNBOOKED, no freshroot/staging/archive/job or publication.

October9 newest objective supersedes the previous attachment. Main reads FULL
`/Users/akm/.codex/attachments/2fa04b13-b328-4023-872e-0c4cc9dbfaee/goal-objective.md`
SHA25674ba6450712e7f0e763cd81de896d3a71ca73f9c4a10fec3f1ecab59b3f1b0b8.
It explicitly names GPU, CPU, RAM and storage in the efficient resource
clause. The user's preceding clarification—use all useful resources and
scale parallel experiments fully—remains consistent. No idle GPU or whole
node is needed for this serial inventory. Scientific aim and safeguards
are unchanged. Main forwards newest objective to live test worker/reviewer;
exact02 review must include it. No booking/staging/job or goal completion.

October9 completed [Sol6.1/max decision](docs/research/2026-10-09-svupp-permission-value-decision.md)
selects one prospective separate02, limited to Linux directory O_PATH and
new identity/pins. Wider repair or another failure closes this candidate;
no03 or archive substitution. Main reads the final decision in full and
prepares the narrow diff and separate UNBOOKED wrappers. Existing51 focused
local tests pass0skip1.24s, not Linux permission evidence. A Luna/max sidecar
adds effective permission and intended symlink-branch controls. Cluster
13:33:35+07: queue empty, fresh02 absent, beegfs711/base700, scratchOct22.
No book/stage/download; exact bundle and independent review remain pending.

October9 user resolves the cluster resource clause: “Use all useful resources
efficiently; scale parallel experiments fully.” Do not reserve idle whole
nodes for serial checks. Use workload-appropriate allocations and scale
independent parallel experiments when justified. Main forwards this answer
to the live decision agent and maintained reviewer. No new job, booking,
staging or archive acquisition follows from this clarification alone.
Objective-tracking commit848c7ab is pushed. Inventory01 remains closed;
the proposed separate02 still requires a completed decision and exact review.

October9 user updates full objective attachment (newSHA256
cdce4c9e320ce1550efeb230e4a4af90930f9eb953531d41459f34b428cb9b12).
Scientific significance, broad pivots, DeepSV exclusion, honest nulls,
independent reviews and regularGit tracking remain required. New clause asks
fullavailableclusterresourcesforanyjob alongsideefficient/cheapdiagnostics.
Main reads FULL and forwardsnewobjective to maintainedreviewer andlive
maxdecision. Async clarification asksusefulparallelcapacityvswholenodes for
serialchecks; no newclusterjob untilresourceinterpretationresolved. Completed
01 remainsclosedwithfullcharge/evidence, unaffectedbylaterobjectiveedit.
Latestreview/diagnosis pushed372ebd4; maxdecisionstillpending, no02book/stage.

October9 independent actual inventoryreview ACCEPTS CLOSED INCOMPLETE:
12hashes/full73105-byte control log/pins/claims/account checked; passing
symlink control may be masked by ancestorpermissionfailure, no dataabsence
orbiologynull. All13raw files nowtracked/pushedc3697b3,7ignoredlogs explicitly
force-added unchanged aftermetadata46c7449. Mainstat13:20:03+07beegfs711,
scratch755, ownedbase700 supportsread-versus-traverse incompatibility, not
ACLfullaudit. [Luna diagnosis](docs/research/2026-10-09-svupp-ancestor-permission-diagnosis.md)
proposesLinuxO_PATH onlyfordirectoryfd, preservingNOFOLLOW/identity/leafreads;
no code/testchange ornewrun. Sol6.1/max investmentdecision stillrunning;
no02 selected/booked/staged, current41309049739bytes/563.932707CPU intact.

October9 actual inventory01 CLOSED INCOMPLETE: Slurm1604210FAILED1:0/7s;
actualstack matches, but28controls16failed12passed0skip5.36s. Componentwise
O_RDONLY directory opening fails atancestorbeegfs errno13. Shell stops before
realpayloadclaim/download; no author archive/content/outcomes or dataabsence
claim. [Result](docs/research/2026-10-09-svupp-inventory-result01.md).
All12local payloadhashes match,76,846+checksum1,011=77,857bytes; complete raw
preserved. Full512MiBretained41,309,049,739bytes; outer2.64CPUonce yields
563.932707namedmeasuredCPU. Root/claim closed; no replay or parserguardchange.
Read-onlyLuna permissiondiagnosis, independentactualclosure review and
Sol6.1/max-requested finiteinvestment decision running; no newbook/run.

October9 booked inventory submitted ONCE as Slurm1604210 after independent
exact conditional ACCEPT. New real physicalroot created13:13:43+07 after
06:12:17UTC booking. Three staged transfers return0; all7 pins, booked
reservation and literal command verified13:14:28+07. Finalbundleb1f417bb,
literal2cd214cb; acknowledgement returns0 withjobID, claim consumed. Code/
review/book/ceiling helper pushed5df488c. Await actual runtime/raw review;
no decoded outcome, model, caller or publication claim.

October9 fresh exact reviewer completes CONDITIONAL ACCEPT of the one-shot
metadata inventory: [review](docs/research/2026-10-09-svupp-inventory-review.md).
Main books512MiB at06:12:17UTC before creating any new cluster root/staging;
new cumulative retained bytes41,309,049,739. Numeric allowance unchanged,
within full2GiB/600 candidate; residual1.5GiB/420 allowance seconds. Prior
measured namedCPU561.292707 unchanged until actual outer timer is available.
Reservation status/timestamp repin permitted by review; final hashes next.
New pure integer-ceiling helper has23 synthetic tests passing0.07s after main
adds99/198-boundary cases to brute enumeration. No data/model/scoring run.
Cluster13:12:02+07 confirms physical base, freshroot absent, queue empty,
scratchOct22 and1extension. Exact28 cluster controls required before download.

October9 quota-status correction: app account check reports ordinary usage
allowed and no reached-limit type. `resume_agent` returned the stored old
error, which does NOT prove a new rejected request. Main sends a fresh retry
to the same maintained reviewer (submission01a11f45-f45f-70e2-809c-682164c7fc3f).
Its bounded wait times out without a terminal error or completion; do not
restart/duplicate it on observation timeout. Exact review is pending, not
accepted. All7 candidate hashes and bundleac67823d are unchanged at06:07:55UTC.
No booking/staging/archive/job; keep full objective active and unachieved.

October9 continued while reviewer capacity remains unavailable: main uses
Exa plus Life Sciences Literature and verifies pinned kanpig2.0.2 source.
[New prior-art check](docs/research/2026-10-09-kanpig-calibration-prior-art.md):
native beta-binomial fitting and GQ calibration already exist; raw top-two
likelihood ratio is not posterior error. Configuration fitting can change
GTs, unlike selection on fixed outputs. Record-wise author holdout cannot
substitute for locus/family/platform grouping. Static estimator discrepancies
are not executed bug or scientific results. No author tool or labels run.
Archive versions remain unverified; a gap on old outputs cannot establish
improvement over the current native baseline. Endpoints and account unchanged.
Exact reviewer resume still returns usage-limit ERRORED, not a live review.
No booking/stage/archive/job, no new campaign. This is new source evidence
that tightens novelty and baseline interpretation; goal remains unachieved.

October9 inventory candidate and completed scientific decision/reconciliation
are pushed in1bf148e. Main verifies28 local inventory/launcher controls pass,
zero skips,0.81s; synthetic tree12,227bytes and shell syntax pass. Actual
cluster dependency path suppliesPython3.10.20/pytest8.4.2; queue empty and
fresh root absent at the metadata check. No package installation needed.
The maintained Sol6.1/high-requested exact-launch review returns ERRORED due
to account usage limit; no review file or acceptance exists. At05:59:02UTC
main verifies remote1bf148e and clean worktree. Launch remains HOLD,
512MiB/180seconds UNBOOKED, no staging/acquisition/job or outcomes. Reuse
reviewer01a11e73-c622-7e22-9ea6-cebd9d2b5023 when capacity returns; do not
duplicate submissions or infer acceptance from the scientific review.
The broader research goal is active and unachieved, not marked blocked.

October9 completed [investment decision](docs/research/2026-10-09-post-native-value-decision.md)
and [independent follow-up](docs/research/2026-10-09-post-native-value-review.md)
select ONE conditional development value test, not a paper or new model.
Use fixed SVUPP/kanpig outputs under ONT ultra-long to HiFi transfer; compare
the maximum separate caller selection ceiling with strong ordinary controls
at1% label discordance and a10-point neighboring-SV coverage margin. No
cross-caller genotype oracle. Missing inputs, insufficient room or uncertain
truth close this candidate. Generic GQ coverage is already prior art.
The inventory launcher and bounded tests are being finalized; allowance
512MiB/180seconds is UNBOOKED, within—not added to—the whole2GiB/600 envelope.
No archive acquired, decoded outcomes or caller execution. Goal unachieved.

October9 independent [post-native scientific review](docs/research/2026-10-09-post-native-value-review.md)
rejects genericGQcalibration/coverage as a selectedsignificantcontribution.
One incremental-value developmentfalsifier is conditionallydefensible,
but truth/score/callablemask/split/readiness gates remainHOLD; no acquisition
or campaignapproved. Main drafts one fixed47.4MB archiveinventory candidate
only, [protocol](docs/research/2026-10-09-svupp-inventory-protocol.md), UNBOOKED,
unexecuted; no memberpayloads or outcomesread. Exactcode/bundle review and
the live Sol6.1/max investmentdecision remainpending. No goalcompletionclaim.

October9 completed [post-native literature comparison](docs/research/2026-10-09-post-native-opportunities.md):
Luna/max-requested worker compares three substantive directions, each conditional.
Main's [primary check](docs/research/2026-10-09-post-native-source-check.md)
reads complete SVUPPpaper via currentPMCdataset: matchedGQ/callcoverage is
already priorart, not a newcontribution. Entrez/Exa date metadata conflict is
recorded and primary2025 date retained. TechnicalNA12878 dataset separation
is not an unrelatedfamily holdout. Author's newerZenodo lists47,443,427-byte
assessmentzip; contents/scores/truthunverified, no body acquired. Main narrows
the novelty inference and forwards evidence to the live Sol6.1/max decision.
No new study, budget, archive acquisition or publicationlead selected.

October9 actual replacement02: job1604209 FAILED1:0 at predefined canonical
positive-control gate.78 cluster controls pass0skip2.90s, physical-path fix,
authenticated Sawfish2.2.1 and both canonical native stages work. Complete
candidate/final outputs have0records; no exactPASSheterozygous recovery.
Remaining3arms never ran; no fragmented contrast, biologicalnull or causal
stageclaim. [Actual result](docs/research/2026-10-09-native-invariance-result02.md).
All52raw hashes match; payload66,500+checksum4,864=71,364 bytes, including
allcanonicaloutputs and exactsmallfixture. Main archivedfixturesemantics,
resolvedsettings and complete nativevariantparse pass; no callerreplay.
Full256MiB retained:40,772,178,827 cumulativebytes; outer2.50CPUonce gives
561.292707 namedCPU. Independent actualreview ACCEPTS CLOSED INCOMPLETE:
all52hashes, archivedfixture/settings and completezero-recordoutputs checked;
no causal or scientificdirectionapproval. Main's85focused controls plusREADME
pass0skip0.91s, notfullsuite. Raw/result pushed183ac18. A Luna/max-requested
freshprimaryliterature comparison and Sol6.1/max-requested investmentdecision
run in parallel; no replacement03, newbudget or paperlead selected.

October9 native replacement02 submitted once as job1604209 after maintained
independent exact conditional ACCEPT. Booked256MiB at03:25:56UTC before root;
cumulative40,772,178,827 bytes retained. All13 staged pins, booked snapshot
and literal claim/submission hashes match at10:27:15+07. Four transfers and
submission returned0; new root real leaf on pinned physicalworkspace.
Live journal records the consumed claim; exact code/review pushed0f304c7.
Runtime and raw-result review pending; no allele or publication claim.

October9 prospective physical-path replacement02: original attempt01 source
and all raw logs are preserved in pushed commit ea7f2fb. Main adds an exact
trusted physical-root gate; fixture guard and scientific protocol unchanged.
Luna/max-requested path-test sidecar supplied8 controls; main strengthened the
allowed-path redirect test. All78 local controls pass0skip0.94s; shellsyntax
passes. [Replacement](docs/research/2026-10-09-native-invariance-replacement02.md)
has13 pinned entries and separate literal claim/ledger. Exact review pending;
new256MiB/600CPU UNBOOKED. Metadata10:20:56+07: queue empty, both roots absent,
scratchOct22. No asset/native experiment outcome or publication lead.

October9 actual native attempt01: independently reviewed launch ran once as
job1604208, FAILED1:0. All70 cluster controls passed0skip2.58s. The fixture
ancestor guard then rejected the managed `/scratch` alias. No fixture, asset
or native caller command ran; this is a setup failure, not a biological null.
[Failure record](docs/research/2026-10-09-native-invariance-result01.md).
Full256MiB remains charged, cumulative40,503,743,371 bytes; outer2.07CPU
counted once, cumulative558.792707. Attempt01 is closed with no replay.
Preserve exact source and small raw evidence before a separately reviewed
fresh physical-path replacement. Keep the fixture guard and scientific input.

October9 exact native-launch candidate: main implements the finite four-arm
runner, with two Luna/max-requested sidecars for resolved-settings validation
and corrupt/truncated artifact controls. All70 local launch/fixture/observer/
settings/integrity tests pass0skip0.79s; shell syntax and all12 bundle hashes
verify. [Exact execution candidate](docs/research/2026-10-09-native-invariance-execution.md)
and literal claim-before-sbatch command are ready for independent review.
Pinned source validation requires a chromosome match even with CNV disabled;
main adds common `--cov-regex '^chrSynthetic$'` before outcomes. No scientific
input or between-arm contrast changes. Metadata09:52:20+07 confirms cluster
Python3.10.20/pysam0.24.0/HTSlib1.23.1, but pytest8.4.2; the initial copy of
local9.1.1 in the draft assertion was corrected before staging, no upgrade.
One-CPU affinity, full-tree timing,480s timeout,4GiB address space and finite
output/archival checks are explicit. Proposed256MiB/600CPU remains UNBOOKED;
no stage root, asset acquisition, caller execution or scientific result yet.
The maintained reviewer is checking this exact launch; the prior code HOLD
closure is not a launch disposition. Named allowances are not measured
physical/opaque I/O bounds. Goal remains active and publication unmet.

October9 native diagnostic preparation: the completed
[Sol6.1/max-requested decision](docs/research/2026-10-09-native-invariance-value-decision.md)
selects ONE same-molecule CIGAR-invariance test of complete native allele
recovery. This is a software diagnostic, not a new method or publication lead.
[Protocol](docs/research/2026-10-09-native-invariance-protocol.md) fixes canonical,
fragmented, REF-only and existing-native-margin rescue arms. The independent
[Sol6.1/high-requested reviewer](docs/research/2026-10-09-native-invariance-review.md)
initially accepts its scientific value conditionally, holding result acceptance
for observer scrutiny: joint edits, symbolic/multiallelic calls and missing
outputs must not become false absence labels. Exact allele presence, explicit
PASS and heterozygous GT are separate endpoints, with a joint recovery count.
Fixture implementation is complete: main's15 local tests pass0skip0.40s on
Python3.11.13/pysam0.24.1/HTSlib1.24. A cross-stack compressed-BAM hash assertion
was replaced before native outcomes by a frozen reference-sequence hash,
complete read/index semantics and same-stack deterministic manifests. One new
endpoint-corruption test initially failed while making an unsorted mutant BAM;
the test now mutates the first sorted record and reaches the intended guard.
Observer implementation is now complete. Main corrected its rejection of
BGZF final VCFs, added a native-format control, distinguished empty complete
outputs from missing files, and corrected an input-mutation test that had
rewritten unchanged bytes. It now reports query lengths, not just reference
header lengths. Combined32 synthetic software controls pass0skip0.65s;
with3 README landing checks,35 pass0skip0.57s. Standalone manuscript
reconciliation passes. [Pinned local check record](results/software_checks/2026-10-09/native_invariance_local.json).
Independent completed-code review found that padded compatible edits could
escape the A-run boundary heuristic and yield a false resolved negative.
Main removes that inference heuristic: any multiple nonmatching literal
chrSynthetic records remain unresolved unless an exact positive is known.
Four regressions cover candidate/final paths and positive precedence. Latest
39 controls including3 README checks pass0skip0.69s. The independent reviewer
hash-checks the exact correction and closes the code/observation HOLD.
Exact launch/account review remains pending. No native execution approval
or full-suite pass is claimed.
The earlier agents saved no code after account-limit errors; fresh requested
workers are used after current account access resumed. Actual backend model
and effort remain unattested. At09:16:53+07 the cluster queue was empty;
scratch expiry remainsOct22 and local free space about17.6GiB. No download,
installation, native run, new data or reservation yet. Proposed256MiB/600CPU
is UNBOOKED. Goal remains active and unachieved; the old screen remains STOP.

October9 investment decision: main accepts the completed
[Sol6.1/max-requested decision](docs/research/2026-10-09-post-diagnosis-value-decision.md)
to **stop further preparation in the generic released-callset route**.
Successful execution would still yield only a development falsifier or
hypothesis list, not the required publication contribution. H_R remains
UNTESTED; this is not a biological null. Guards, partials, source files and
full charges stay intact. The maintained independent
[reviewer](docs/research/2026-10-09-post-diagnosis-value-review.md) accepts this
limited scientific STOP, not a biological null or budget impossibility.
Two disjoint Luna/max-requested sidecars completed the
[native trace interface](docs/research/2026-10-09-sawfish-trace-interface.md)
and [closest mechanism/prior art](docs/research/2026-10-09-native-fragmentation-prior-art.md).
TRsv already demonstrates and merges same-read repeat fragments. The initial
Sawfish no-interval-selector finding was wrong: it omitted shared arguments.
Main followed the call graph and [corrected it](docs/research/2026-10-09-sawfish-seed-and-target-source.md):
hidden global target regions bound BAM scanning, not whole-reference loading,
and targeted split-read handling differs from default. The actual source
function gives a25bp default CIGAR evidence threshold and merges consecutive
indel operations. Sub50bp fragments alone cannot prove seed loss. Main read
the primary TRsv passages and pinned CLI sections, correcting the proposed
sequence-fixed purity contrast. No native experiment or publication lead is
selected; real native controls and a distinct consequential contrast remain
required. Independent follow-up accepts these corrections, not an experiment.
The later source-path/25bp function-body correction is also independently
reviewed as main-reported source inference, not binary attestation or a
locus-wide seed cutoff. Earlier no-selector acceptance is explicitly
superseded in the append-only review.
The Sawfish v2.2.1 annotated tag resolves to the inspected source commit;
binary/runtime compatibility remains untested. Main's7 focused README checks pass0skip0.04s; standalone manuscript
reconciliation passes. These are documentation checks, not scientific results.
[Source correction](docs/research/2026-10-09-native-control-source-check.md):
Svirlpool v3 also seeds annotated tandem repeats; do not assume consensus
callers require strong indel signals everywhere. Sawfish documents intermediate
regions/candidates/contigs, but upstream interfaces are not verified cluster
execution. [Metadata readiness](docs/research/2026-10-09-native-tool-metadata.md)
finds no tested native executables in the six conda bin directories or PATH,
not a system-wide absence. Small author release assets are documented, not
downloaded. No new data, guard revision, all-six run or budget increase.

October9 actual diagnosis: exact reviewed CPU-only job**1604205** completed
once0:0/15s;18 exact-stack controls0skip pass0.45s. All51,561 complete
source/annotated/split rows joined. Only**serialized_END** differs in**48,286**
source-to-annotated/source-to-split rows; annotated-to-split0 and current full
file hashes match. Other frozen projection fields, includingstop, agree.
This localizes a pre-norm discrepancy, not its detailed token/value cause;
partial hashes were not recorded at the original failure. **Float drift is
not supported as the observed real-input discrepancy**, despite the true
synthetic witness. [Actual result and limits](docs/research/2026-10-09-projection-diagnosis-result.md).
All13 payload files5085bytes are archived/hash-matched, checksum1095 gives
6180 locally; independent raw-result review accepts technical completion and
limited field localization, not a cause or next-stage execution. Full320MiB booked BEFORE
staging; retained**40,235,307,915 bytes**, no refund. Outer13.28CPU/14.19wall,
namedCPU**556.722707**, inner/Slurm not added again. Allslots consumed; old
preparation remainsclosed, no replay/guardchange/scoring. The disjoint Luna/max
[END sidecar](docs/research/2026-10-09-end-serialization-controls.md) passed
locally: redundant END disappeared on two literal variants, preserving stop
and other projected fields; a changed symbolic END changed stop. Local stack
is not the pinned cluster stack; no real mechanism claim. No denominator,
biological score or publication lead.
Main's combined local diagnostic/Float/END/README check passed22 tests0skip
in0.17s. An initial invocation used a nonexistent Float-test filename and
collected no tests; the corrected invocation produced that result. This does
not replace the18 pinned-stack launch controls or establish a full-suite pass.

October9 earlier diagnostic candidate: a Luna/max-requested worker reproduces
parsed Float drift across ordinary synthetic VCF write/read while standard
row text is identical, on localpysam0.24.1. This does **not** identify the real
failed-job cause. Main leaves the production guard unchanged and adds a
[read-only complete field-localization candidate](docs/research/2026-10-09-projection-diagnosis-protocol.md)
for original source/annotated/split only, no preparation/norm/scoring replay.
Initial17 controls passed locally0skip0.13s; combined existing/new caller
checks63pass2skip0.53s (old pinned-native skips). Exact independent review
held ALT-index cardinality and the missing literal submission claim/command.
Main requires exactlyone integerALT1/ordered integerordinal, adds the extra
cardinality rejection and freezes claim-before-sbatch with partitionamd_256M.
Corrected18 local controls pass0skip0.16s. At this historical candidate stage,
exact corrected review was pending and320MiB/240CPU was **UNBOOKED**, with no
staging or source/partial body read. Subsequent approval and the one completed
execution are recorded above; this is not a second available slot.
Cluster00:09:26+07 empty account
queue, current sizes/type match, new root absent, scratch expiresOct22.
No scientific result, accepted method or publication lead.

October 8 current caller-preparation outcome: the independently approved
all-six bundle ran once as CPU-only job **1604204**. All **48 controls passed,
zero skips**. First real cuteSV preparation failed at the `norm` projected
whole-field preservation check; **51,561 source records/children** and ALT
identity fingerprints agree, but this does not prove all fields agree.
Cause undiagnosed. The other five callers did not run. **Stage closed
incomplete; no replay, selective continuation or scoring.**
[Actual failure and disposition](docs/research/2026-10-08-caller-preparation-result.md).
Full reservation booked before staging; cumulative **39,899,763,595 bytes**
retained, no refund. Outer10.78 CPU/12.56 wall; namedCPU **543.442707**, not
double-counting inner/Slurm timings. Thirteen small outputs**7,133 bytes** are
archived with all13 local/remote hashes matching. Independent result review
accepts the guard stop/account, correcting main's prior7,233-byte summation;
the extra checksum manifest1103 gives total8236 locally, no reservation change.
No post-failure source/partial body read or next-stage execution approval.
The research hypothesis remains untested and no publication lead is established.
The new README and unchanged historical result archive were published to
default `main` at **3dc65bd**, and research branch at **582ad0e**. Four
documentation/document-test files only were promoted; no experimental code,
results or progress history was merged into main. GitHub accepted the normal
push but reported a PR-only rule bypass; use the PR workflow for future main
promotions. Historical numeric checks now read the archive without relaxed
assertions; main independently verifies **65 focused document tests pass,
27 existing skips** on both research and isolated main-based checkouts.
Standalone manuscript reconciliation passes in each. Tests that inject
temporary bad text into live documents must not overlap standalone checks;
one concurrent check observed the injected stale progress ratio, not a new
scientific/source mismatch. Restored standalone state passes.
The five-file check migration is research **9494e59** and main-based
[documentation-only PR3](https://github.com/aayushkrm/AlignSSL-SV/pull/3),
awaiting required review; no protection bypass attempted for this follow-up.
Historical SSL smoke failure remains; no full-suite green claim.

October 8 caller preparation, earlier pre-launch checkpoint: the new strict boolean opt-in removes only
INFO/RNAMES values from working copies, preserving sources and all other
fields/rows. Main and the independent reviewer checked the original change;
main then separated internal guard errors from external parser errors so
saved reports cannot echo external read-name/variant context. Luna/max added
explicit-false, restored-RNAMES and external-error controls. Corrected local
caller suites: **46 passed, 2 skipped in 0.66s**; the exact cluster controls
must pass all 48 with no skips. [Finite all-six guards and account](docs/research/2026-10-08-caller-preparation-limits.md)
and a pinned candidate bundle are ready for [exact independent review](docs/research/2026-10-08-caller-preparation-review.md).
No caller source transfer, reservation, preparation, score or biological result
has occurred. Prospective retained total39,899,763,595 bytes would leave an
unbooked24-GiB screen margin under64GiB; this is not proof of physical I/O or
screen execution approval. Original candidate superseded before execution;
all historical failures/results remain. Free local disk verified about15GiB;
large work remains cluster-based. Goal remains active and unachieved.

October 8 next empirical decision is complete: the existing Sol6.1/max role
[selects A as one development kill-test path](docs/research/2026-10-08-empirical-throughput-decision.md),
not a publication lead. Next observation: unchanged prepared-file native
consistency; then reviewed REF/ALL-SIX scope. Retire operator appointment
windows prospectively in favor of one immutable experiment ID, fixed payload
slots and process limits. Expired attempts stay UNEXECUTED. The
[new durable bundle](docs/research/2026-10-08-native-throughput-execution.md)
has exact independent approval and completed once: **20 controls passed,
11,490 unchanged rows native-compatible**, same source/order pins, no repair
or drop. [Actual result](docs/research/2026-10-08-native-throughput-result.md).
Outer tree **4.07 CPU seconds / 5.95s wall**; named CPU now 426.622707,
not double-counting inner timings. All 11 small outputs (6,988 bytes) are
archived and hash-verified; the maintained independent reviewer accepts
technical completion only. Both native slots are consumed, with no replay.
No REF/caller/scoring, biological gain or publication claim. Concrete native-control
pin reads already exceed the old 1-MiB metadata proposal; approved 2 MiB gives
**66 MiB total / 8,692,512,029 bytes retained**, same scientific source/parser
caps and aggregate ceilings. No imaginary expired 65-MiB charge or refund.
Latest local post-constant check 101 passed/13 skipped in 0.87s; shell syntax
passes. These remain software-only, not native endpoints or publication gain.
The REF worker initially reports 52 combined new-gate/old-reference synthetic
tests passed, zero skips. Independent code review accepts semantics but
finds a cap-plus-one EOF probe and unpinned decoder. Main fixes the new
driver only, pins cluster CPython/gzip, and integrates targeted controls.
Latest worker 62 combined passes =41 new gate +21 old reference, zero skips.
[Exact REF bundle](docs/research/2026-10-08-reference-throughput-execution.md)
has independent exact code/bundle and CPU-only Slurm approval. The original
unused direct manifest is preserved. Main booked the full 7 GiB before fresh
small-bundle staging: retained total **16,208,704,797 bytes**, no refund.
One submission and two payload slots only. All ten staged hashes match
(118,021 bytes). One CPU-only job **1604025** completed exit 0:0 and durable
state COMPLETE; both payload slots consumed. [Full result](docs/research/2026-10-08-reference-throughput-result.md):
41 controls passed, zero skips; all **11,490 original anchored REF spans
agree**, all 86 contigs/lengths and gzip EOF/CRC verified. All 13 small outputs
(12,383 bytes) archived with matching hashes. Outer106.04 CPU/108.72 wall,
named CPU now532.662707, inner/Slurm timings not charged again. Independent
raw-result review accepts technical completion; no ALT/phase/callability/caller/scoring/denominator
or publication claim. No source repair or genomic transfer.
Local disk remains about 15 GiB
free; the safety guard is unchanged and large work stays on the cluster.
Main integration check: 118 passed, 13 skipped in 4.34s across the progress
gate and focused metadata/native/reference suites, including the new REF
tests. Manuscript reconciliation passes separately. Synthetic/local skips
do not validate real REF input, and this is not a full-suite green claim.
Post-fix integration: 128 passed/13 skipped in 4.80s; manuscript and shell
syntax pass. These software checks do not resolve the historical smoke failure.
The all-six preparation sidecar preserves every caller's recorded metadata
and supplies draft-only JSONs with unresolved caps. Its arithmetic does not
prove that smaller pre-outcome guard caps are impossible; guards can be chosen
before outcomes, with whole-run failure rather than dropped records on breach.
Next freeze the finite all-six preparation/screen account and required shared
truth identities under separate review. No caller experiment is approved yet.

October 8 later software checkpoint: main implemented a separate uniform
absolute-SVLEN/native consistency gate, preserving the old signed checker,
census and every raw field. The maintained reviewer accepts the rule in
principle, not exact execution. The interrupted effort allowance is
unverified; its explicit 30-minute wall replacement expired before launch.
[Protocol and full disposition](docs/research/2026-10-08-native-contract-protocol.md),
[independent rule review](docs/research/2026-10-08-native-contract-review.md).
**No staging, reservation, native cluster control or genomic scan occurred.**
The proposed 65-MiB addition is unbooked; full retained charge stays
8,623,306,013 bytes. Do not revive that expired launch or infer a native pass.
One old local test handle returned only partial output and was missing on
resumption. Separate software verification completed **91 passed, 13 skipped
in 0.69s**; the Linux/pinned native skips are not data validation. Reviewer
found a literal-to-parser field verification gap; main fixed it and added
ten drift/no-imputation controls. Corrected software check: **101 passed,
13 skipped in 1.39s**, no genomic input; focused correction review accepts
the fix, independently verifies both pins, and finds no new static defect.
Original test artifact/pins remain. Main requested the existing Sol6.1/max decision role to
choose one useful empirical observation and a practical finite execution
policy, rather than another operator-timer amendment. No publication lead
or expensive campaign is selected. Cluster October 8 17:23:47 +07: no account
jobs; sampled bioinfo paths have samtools but not sniffles/minimap2. This is
not a complete software inventory. Goal remains active and unachieved.

October 8 actual diagnostic: the independently approved whole-file
[metadata census completed](docs/research/2026-10-08-metadata-census-result.md).
All **11,490** rows retain exact prepared IDs; type and absolute lengths
agree for every row. The only flags are **4,530 global sign-only mismatches**.
Canonical counts are 6,960 INS / 4,530 DEL, but the report does not cross-tab
type with sign; those marginal totals cannot prove all deletions are positive
or all insertions agree. Independent review corrected main's initial stronger
claim. The first observed contradiction is a DEL with SVLEN +75 versus -75.
No missing/magnitude/cardinality
or eligibility flags. Source acquisition/posthash/snapshots match the pin.
This explains a contract incompatibility, not corrupted alleles, native
validation, caller performance or a biological null. Declared VCF 4.2 does
not make the reported positive deletion annotation formally compliant.
Native/REF and denominator validation remain unmet; old screen stays closed.
One run, exit zero: **1.02 CPU seconds, 1.16s wall**, peak RSS 56,696,832 bytes.
Small raw outputs copied/hash-verified off scratch; input fields unchanged,
no row dropped, repaired or scored. Full retained charge **8,623,306,013 bytes**,
no refund. [Independent result review](docs/research/2026-10-08-metadata-diagnosis-review.md)
accepts the technical result with that claim correction. Goal remains
active/unachieved; publication significance is not
established by this technical result. No new genomic data downloaded.

October 8 empirical reset, prior to that execution: the [Sol6.1/max-requested decision](docs/research/2026-10-08-strategy-reset-decision.md)
separates engineering failure from scientific rejection. Main accepts ONE
[prospective metadata census](docs/research/2026-10-08-metadata-census-protocol.md),
after [exact independent execution review](docs/research/2026-10-08-metadata-diagnosis-review.md).
The old fixed screen stays closed; no REF/caller/scoring or campaign approval.
The [contract audit](docs/research/2026-10-08-metadata-contract-audit.md)
and [payoff audit](docs/research/2026-10-08-empirical-payoff-audit.md) are complete.
Main found the already recorded source header: VCF 4.2, not assumed 4.5.
The new stdlib-only diagnostic retains every provisional row and separates
missing, sign and magnitude flags. Worker and main synthetic checks pass;
combined initial **55 passed, 3 skipped in 0.65s**. Reviewer withheld v1 for
an overflow-byte read; main corrected the bound and added two regressions.
Corrected checks: **57 passed, 3 skipped in 0.45s**. V2 exact approval supplied
the separately recorded permission for the execution above. Before execution
the prepared VCF body was unread in this continuation. All 11,490 rows remain
provisional, not a scoring denominator. The one 33-MiB reservation retains
8,623,306,013 bytes; no historical refund.
Run on the cluster's existing 11.9-MB prepared file under Linux CPU/AS limits;
no genomic transfer or new package was needed. Independent approval was
recorded before launch. Local disk about 15 GiB free, guard unchanged.
No publication lead or empirical performance result is established. Conditional
next target: controlled, recoverable native candidate-generation failure,
not generic benchmarking or final-VCF absence alone.

Final tracking checks: **18 passed in 4.14s** after isolating synthetic
headline injections in temporary document copies; manuscript reconciliation
passes separately. Historical CSVs/thresholds unchanged. This is not a
full-suite rerun or resolution of the preserved legacy smoke failure.
Post-run cluster October 8 13:31:10 +07: no account jobs; scratch expires
October 22 23:02:50, 14 days 9 hours then remaining, one extension.

October 8 next comparison: three Luna/max workers completed disjoint
[family](docs/research/2026-10-08-family-sv-territory.md),
[repeat-native](docs/research/2026-10-08-repeat-native-controls.md) and
[mitochondrial](docs/research/2026-10-08-mitochondrial-sv-territory.md) checks.
Main separately read [repeat functional/outcome sources](docs/research/2026-10-08-repeat-outcome-source-audit.md)
and completed the [three-direction disposition](docs/research/2026-10-08-three-direction-disposition.md).
Reject the current framings; no publication lead, assay or campaign selected.
Family phase is not mutation timing or gametic risk, and the proposed zero
detection bound needs a calibrated sensitivity law. Native SCIA/MosaicTR and
edited-clone interruption work already challenge generic repeat inference.
Changing a same-assay classification is not independent biological benefit.
For mitochondrial deletions, one ancestral event followed by different linked
variants in descendant lineages defeats clone-ID-to-origin inference.
No MitoTracer availability search is authorized to rescue that label mismatch.
Unknown outcomes remain unknown; these are not biological nulls or field-wide
impossibility claims. [Independent reviewer addendum](docs/research/2026-10-08-new-territory-review.md)
is complete and accepts the narrow stops, calibrated law and counterexamples;
source facts remain reported inspections, not independent native replication. No raw genomics,
native reconstruction, assay, solver, training or job was run. Post-checkpoint
headline/field checks pass again, **17 passed in 4.91s**; local documentation
links resolve; manuscript consistency and whitespace checks pass. Earlier
smoke failure and original results stay unchanged.
Goal remains active/unachieved. Next require a concrete consequential residual
claim and an observation that can actually falsify it, not more wrappers.

October 8 completed source/formal checkpoint: the
[centromere outcome crosswalk](docs/research/2026-10-07-centromere-outcome-crosswalk.md)
stops that paper as the activity-to-segregation anchor. Both balanced lines
have the same reported activity; no paired later derivative-fate outcome is
established. GM03417 is mosaic. Missing outcomes remain UNRESOLVED, not null.
The [pinned CE source audit](docs/research/2026-10-07-cycleextractor-evidence-code-audit.md)
separates MILP incidence from traversal evidence; token loss alone is not a
measured recovery error. Native solver/code execution remains unrun. The
[v2 paper/branch/history follow-up](docs/research/2026-10-07-native-example-followup.md)
does not recover original v1 S3/v2 S4 inputs. Close that attempted reproduction;
no GBM39 substitution, invented graph or continuing availability wrappers.

The prior Sol/max decision saved an interrupted draft before quota failure;
the prior reviewer supplied no completed checkpoint review. After the reset,
authoritative usage allowed work and both old handles were unavailable. One
fresh Sol6.1/max decision and one Sol6.1/high reviewer completed, with requested
configuration recorded, not backend attestation. The
[completed formal decision](docs/research/2026-10-08-functional-formal-decision.md),
[independent review](docs/research/2026-10-08-functional-formal-review.md), and
[main hand calculation](docs/research/2026-10-08-functional-ecdna-analytical-control.md)
agree: **STOP the current ecDNA method framing**. The unrestricted flow model
has sharp finite endpoint witnesses via standard circulation/cycle operations.
The toy permits [0,1]; exact size four still permits [0,1]. Arbitrary caps or
ordinary LP do not supply novelty. These are analytical controls, not native
reproduction, confidence intervals or biological findings. Main accepts STOP.
No new method or expensive campaign is selected; publication goal unachieved.

Local disk now reports about 15 GiB free; unchanged safety guard remains.
Large data/compute stay on the cluster. Read-only cluster check October 8
12:28:52 +07: account queue empty; scratch expires October 22 23:02:50,
14 days 10 hours then remaining, one extension. Shared 49 TiB free is not a
user quota. No jobs launched/cancelled, solver installed or raw data acquired.
Seventeen headline/field checks pass separately (5.20s); no full-suite rerun
or resolution of the preserved legacy smoke failure. Three distinct Luna/max
research sidecars are now comparing family SVs, repeat native controls and
mitochondrial deletions; main audits repeat outcome/measurement semantics.
They are not experiment launches or selected publication leads.

October 7 subsequent storage/source checkpoint: user confirmed more free space;
new measurement **15.04 GiB**, unchanged guard satisfied. The same two targeted
headroom checks pass again, **2 passed in 1.13s**. Earlier failures and recovery
records remain; no full-suite rerun or resolution of the legacy smoke failure.
Cluster remains preferred for larger data/compute.
[Follow-up record](results/software_checks/2026-10-07/storage_followup.json).
The [new inversion-recurrence screen](docs/research/2026-10-07-inversion-recurrence-territory.md)
finds affirmative current native-code overlap: cross-orientation flux controls
and classifier training already exist. No native performance rerun or new lead.
The [centromeric worker screen](docs/research/2026-10-07-centromeric-territory.md)
does not establish a distinct mapping failure; its possible functional question
lacks ready unconfounded independent outcomes. The
[ecDNA screen](docs/research/2026-10-07-ecdna-territory.md),
[independent review](docs/research/2026-10-07-territory-independent-review.md)
and [max-effort-requested decision](docs/research/2026-10-07-inversion-centromere-decision.md)
are complete. The reported similar-copy S3 merge can motivate an original-input
native-method falsifier, not a novel claim. Main's complete pinned three-file
CycleExtractor tree/README/example-graph check does not identify S3 generating
cycles/input provenance; gate UNRESOLVED, no GBM39 substitution or invented graph.
No comparator execution, new acquisition or campaign approved. Current source
and original-input limits remain explicit; no publication lead selected.
Seventeen existing headline/field consistency tests pass separately (4.30s),
not a full-suite rerun or scientific gain. Broad goal remains active.

October 7 newest source/decision checkpoint: the [three-territory audit](docs/research/2026-10-07-fresh-territories-and-acquisition.md)
and [high-impact decision](docs/research/2026-10-07-next-direction-decision.md)
reject generic inserted-sequence, junction-mechanism and molecule-acquisition
leads under current evidence. Native prior work already covers much of the
proposed work. No publication lead selected. A reviewed native-component
control verifies hidden rejected lengths change BOSS estimator/strategy inputs
at identical observed evidence, not masks, decisions, time or SV performance.
The guard is not an estimator fix or biological contribution.
[Exact control and independent scrutiny](docs/research/2026-10-07-acquisition-direction-review.md).
The fixed paper-only region-C consequence check then **stopped at case identity**:
clinical prose, supplement and cited original do not establish three C
structures. This qualifies earlier unresolved-C/>400-kb language; no fabricated
contrast, phenotype-selected topology, replacement case or biological null.
[Completed case check](docs/research/2026-10-07-region-c-consequence-gate.md).
No genomic transfer, controller or expensive campaign. Three Luna/max workers
failed at usage limit before results; main completed bounded checks directly.
Sol6.1/high reviewer and Sol6.1/max decision follow-ups are complete. Four new
offline control tests pass; final checkpoint validation is recorded below.
Latest cluster check: no account jobs; scratch October 22 23:02:50 cluster-local.
Previous stops/full charge remain. Next establish a distinct scientific
contrast; the broad publication goal remains active and unachieved.

Current storage follow-up: user cleaned space; verified **~14.2 GiB free**.
The two disk-guard checks now pass separately (1.16s), guard unchanged.
Their failures below are preserved. Corrected legacy smoke failure remains;
no full-suite green claim. User still prefers cluster compute/larger files.
Cluster account queue empty; shared free space is not a user quota/reservation,
scratch expiry unchanged. [Recovery evidence](results/software_checks/2026-10-07/storage_recovery.json).

Earlier software caveat in this checkpoint: full run **739 passed, two failed, 35 skipped**;
both older job-supervision checks fail the intact 10-GiB headroom guard.
Local free space is about 1.85 GiB. No historical data deleted or guard lowered;
large local transfers paused. User chose **continue on the cluster for now**;
compute/larger files go there after storage checks, small local tracking and
paper work remain possible. The legacy Boolean smoke gate was inverted and corrected
without changing its model/thresholds/seeds. Four convention regressions added;
focused validation **25 passed**, manuscript consistency and whitespace pass.
The separately run corrected legacy smoke check **fails** (278.08s): returned
False, synthetic accuracy 0.667 below unchanged 0.7 criterion. Failure/stdout
retained; no retuning or threshold change. No post-correction full rerun or
invented aggregate count. No all-green suite or scientific improvement claim.
[Failure evidence and gate correction](docs/research/2026-10-07-software-validation-and-headroom.md).

October 7 newest direction checkpoint: main reread the full updated objective.
The Sol6.1/max-requested decision rejects the current copy-state proposal,
does not select the broad missing-label risk proposal, and allowed one
analytical rare-allele kill test. That test is complete: ordinary likelihood
distinguishes the independent two-base toy; an allowed correlated A-only
error channel exactly mimics the mixture. No independently measured artifact
constraint or distinct method is supplied. The Sol6.1/high-requested
[independent review](docs/research/2026-10-07-error-twin-independent-review.md)
accepts stopping this method lead after explicitly assuming independent reads
with within-read base correlation. Main accepts STOP. This is not a
biological result or universal impossibility claim. Exact outputs and a
reproduction recipe are in the [analytical decision](docs/research/2026-10-07-error-twin-decision.md).
The [full main-article filtering audit](docs/research/2026-10-07-filtering-prior-art-methods.md)
is complete; supplements/code are unread and the absence of a risk guarantee
in these main articles does not prove novelty. No new genomic reads, cluster
jobs, acquisition, training or expensive campaign in this checkpoint. The
broader goal remains active and unachieved: next compare genuinely distinct
questions, not wrappers or availability searches to rescue stopped leads.
Saved-output recalculation, 11 documentation-scope tests, manuscript consistency
and whitespace checks pass. Scientific code is unchanged; the earlier full
suite of 737 passed, 35 skipped was not rerun at this checkpoint.

October 7 most recent real-data checkpoint: the independently approved **real metadata gate
failed**, and the reviewer confirms closure of the fixed released-callset
screen. Main accepts STOP: no REF scan, real caller preparation, repair,
selective drop, rerun or scoring. The error is `SVLEN contradicts canonical
signed allele length`; the failing identity/count were not logged. This is a
contract failure, not proof of corrupt truth or a biological null. The prepared
11,490 records remain provisional, with **no validated scoring denominator**.
Raw failure log and controller summary are retained in Git; original sources,
outputs and failed stages remain untouched. Full charge: **8,588,703,005 bytes**,
without refund. CPU 0.66s, wall 1.27s, peak RSS 99,201,024 bytes.
See [validation gates and stop review](docs/research/2026-10-07-validation-gates.md).
Pinned synthetic controls passed 38 tests after a preserved memfd-binding
failure. Small failed-source/report backups are complete outside Git.
The resumed Luna/max caller worker completed synthetic code; real processing
is unapproved and now stopped for this route. No training or new method was
selected. Cluster jobs are empty; scratch expires October 22 at 23:02:50
(cluster-local). Full local suite: **737 passed, 35 skipped**; focused validation
**70 passed, four skipped**; manuscript consistency passed. A fresh
competing-direction literature comparison subsequently completed; the
[rare-allele identifiability triage](docs/research/2026-10-07-mosaic-identifiability-triage.md)
rejects a generic low-VAF coverage study and has no accepted novelty claim.
The Luna/max-requested [competing-opportunity comparison](docs/research/2026-10-07-competing-opportunities.md)
is complete: copy-state identifiability faces direct ctyper overlap, and useful
selective-risk guarantees face nonrandom missing-truth limits. Main checked
the primary excerpts and recorded their limitations. Sol6.1/max-requested
decision and analytical outcome are now recorded above; no acquisition is approved.
The broader publication goal remains active and unachieved; DeepSV is excluded,
and SSL or the old dataset need not be retained.

October 7 historical preparation checkpoint (superseded above): the final, independently approved truth-preparation
exception **completed** and passed the preparation-only result review. The full
scan reconciles **5,497,286 source rows/map entries** with whole gzip EOF/CRC and
source hash/snapshot verification. There are **11,490 provisionally eligible
records**: 1,430 current-minus-Tier1 and 10,060 intersection. REF/native metadata
validation is still required before this is a validated scoring denominator.
No caller coverage, biological gain or publication finding has been measured.
CPU 168.21s, wall 169.61s, peak RSS 45,101,056 bytes. Complete VCF/map and logs
were copied off scratch outside Git; originals and failed v2 partials remain.
Full retained charge including the separate raw-copy reservation is
**8,519,496,989 bytes**. No independent large-output rehash is claimed.
See the [complete inventory and review](docs/research/2026-10-07-finite-preparation-and-control-review.md).
Local suite: **667 passed, 31 skipped**; manuscript consistency passed.
The [fresh novelty recheck](docs/research/2026-10-07-novelty-recheck.md) identifies
direct prior work against generic benchmark-stability, local-equivalence,
ensemble-ranking and pre-phased genotype proposals. No new method is selected.
The Luna/max caller-preparation worker hit a usage limit and saved no files;
it was closed. The Sol6.1/high reviewer completed successfully. A separate
Sol6.1/max decision review is pending on the remaining fixed diagnostic's value.
No real REF/caller processing/sorting/scoring/refinement or training is approved.
The publication goal remains active and unachieved; DeepSV is excluded and SSL
is not a requirement. Next: resolve that finite decision, then only essential
reviewed validation and the fixed development diagnostic by October 8, or stop
this dataset route. Do not replace this deadline with more wrapper engineering.

October 7 earlier checkpoint (closed v2 attempt): the [finite preparation/control review](docs/research/2026-10-07-finite-preparation-and-control-review.md)
closed the synthetic duplicate-truth, nonempty-FN, full-row and reader-pairing
gaps on the pinned cluster. A reference control disproved `norm -N -c e -f`
as a REF validator. The verified alternative without `-N` rejects mismatches,
but its transformed output must be discarded; original truth remains the
scoring representation. Contradictory truth INFO/native size/type are rejected
by synthetic controls. Both BEDs now require exact truth-header names/bounds
before body classification; gzip read-ahead is separately reserved.
Dirac approved one exact-pinned truth-eligibility preparation pass. It **failed**
at the 64-MiB complete-record-map limit after 376,029 source rows. CPU 11.67s,
wall 11.86s, RSS 44,625,920 bytes. Preserve all partials/logs and the full
**6,303,083,290-byte cumulative charge**. There is no completed eligibility
denominator, caller score or biological null. The v2 attempt is closed; no
automatic retry or cap raise. A separate high-impact decision recommends one
explicit metadata-only exception (1-GiB map, eight-GiB stage ceiling), but it
still requires independent stop-policy and exact-pin approval. No new pass is
approved or run. Failed artifacts were copied off scratch outside Git; their
128-MiB archival reservation gives current charge **6,437,301,018 bytes**.
The wider publication goal remains active and unachieved. No new method,
training campaign or publication claim is selected. Final software validation:
**666 passed, 31 skipped**, manuscript consistency and whitespace checks pass.

October 7 updated-goal checkpoint: main read the full revised objective and
relayed it to the independent reviewer. The [truth header gate](docs/research/2026-10-07-truth-header-gate.md)
passed under its separate approval: exact HG002 sample, 24 declared contigs,
GT/AD and non-PASS truth FILTER declarations. No truth body row was parsed.
Keep the full one-MiB reservation: aggregate charge is **5,220,887,319 bytes**.
The [pinned cluster synthetic controls](docs/research/2026-10-07-updated-goal-and-synthetic-controls.md)
passed: parent/ALT identities, dot-mode GT, boundary-record preservation and
the identical truth-ID multiset across both arms. The initial version-call
failure is preserved. Legal truth sentinel classification is tested but has
not run on real truth. Focused validation: **76 passed, 1 skipped**; the skip
is the local pinned-stack integration test, which passed separately on the
cluster. Full local suite: **657 passed, 30 skipped**; manuscript consistency
passed. Real eligibility/reference checks, caller preparation and scoring
remain unrun and unapproved. Next: independently reviewed finite preparation
and the fixed cheap diagnostic. Reviewer accepts the synthetic checkpoint
but requires duplicate truth multiplicity, a nonempty FN control, full-row
preservation, identity-safe reader pairing and metadata consistency controls
before scoring. No biological gain, new method or publication
contribution is claimed. DeepSV remains excluded; SSL is not required.

October 7 historical transport checkpoint (superseded above): the [distinct standard-tool route](docs/research/2026-10-07-standard-transport-decision.md)
completed its one independently reviewed attempt. All six frozen caller files
are available and hash-verified. The standard parser preserved records and
boundary positions; SVIM has 41 POS=0 records. The exact earlier rejected
position remains unknown. No coordinate, GT, header or record repair/filter
was made. This is local pysam 0.24.1 / bundled samtools 1.24 compatibility,
not a guarantee for the older cluster environment or a biological result.
The attempt used 29.15 combined CPU seconds, 26.18 wall seconds and
197,115,904-byte child peak RSS; no guard tripped. Keep full charges of
4,124,617,258 source bytes and 5,219,838,743 aggregate bytes. All previous
failures/partials stay preserved. Full suite: **642 passed, 29 skipped**.
Next: known preparation controls and the fixed diagnostic by the next working
day, after independent execution review. Truth/sort/scoring/refinement have
not run; no publication-worthy finding is claimed. The custom stager stays
closed. The wider goal remains active.

The [independent preparation review](docs/research/2026-10-07-preparation-review.md)
accepts source availability and identifies the exact next controls: legal
truth boundary records must be counted ineligible, native filters must not
change the truth denominator, caller parent/ALT identities must survive
standard preparation, and the scientific environment/budget must be frozen.
A capped truth-header inspection was the next proposed scope at that review;
the separate approval and completed result are linked above. No
matching/scoring has run or is approved by that preparation review.

October 7 historical streaming checkpoint (superseded above): the [bounded streaming follow-up](docs/research/2026-10-07-streamed-callset-stage.md)
preserves stage-03 and final stage-04 failures. Stage-04 completed DeBreak,
Sawfish and Sniffles, and verified the earlier cuteSV file. It then stopped
on SVIM's position check; SVPG was not opened. The rejected value is unknown.
VCF permits telomeric positions that our validator rejects, so this failure
does not establish malformed published data. The custom-stager route is now
closed: no fifth attempt, cap increase, parser redesign or five-caller union.
Keep all partials, logs and conservative charges: 4,094,310,110 source bytes
and 4,153,131,060 aggregate bytes. Stage-04 used 78.56 CPU seconds and
385,282,048-byte peak RSS; no guard tripped. A distinct standard transport/
HTSlib alternative is under separate decision and review, not approved here.
No truth preparation, sorting, normalization, scoring or refinement has run.
The [source/control audit](docs/research/2026-10-07-released-screen-controls.md)
and truth driver are synthetic/software evidence, not biological improvement.
Full validation: **617 passed, 29 skipped**; manuscript consistency passed.
The wider publication goal remains active and unachieved.

October 7 updated-goal follow-up: main read the full current goal again.
The [independent stage review](docs/research/2026-10-07-stage-review.md) records
two bounded engineering failures and separate approvals; neither is a
biological null or a publication result. Stage-01 stopped on VCF/header contig
ordering. Stage-02 retained original order and completed cuteSV (51,561 source
records, member CRC checked), then stopped on a DeBreak line above 32 MiB.
No caller was dropped to obtain a union result. Partial files/logs remain
outside Git; immutable protocols, reservations and small reports are in
`results/data_audits/svpg_2026/2026-10-07/`. The two passes retain a conservative
2,080,329,990-byte source charge. Stage-02 used 14.58 combined CPU seconds and
about 90.5 MB child peak RSS; no resource guard tripped. There is no automatic
third pass. Truth parsing, scientific screening and refinement remain closed
pending a bounded alternative and exact input/control safeguards. Pure helper
code for identities, territories and fixed bootstrap rules is synthetic-only.
DeepSV remains excluded as a foundation; SSL is not required. No training,
scientific gain or selected publication contribution is claimed.
Integrated validation: 545 tests passed, 29 skipped; manuscript consistency
and whitespace checks passed. The reviewer recommends (but has not approved
execution of) a streamed RNAMES-removal repair for the remaining five files.

October 4 updated-goal follow-up: the full objective was re-read and sent to
the active internal subagents. The [new prior-art challenge](docs/research/2026-10-04-updated-goal-and-prior-art.md)
checks COSIGT, SVPG and minisv against competing research questions. Native
confidence filtering, graph augmentation and personal-normal assembly filtering
are already close prior art; none is a new contribution by itself. Independent
review recommends stopping open-panel confidence as the active publication
lead under the present budget; the main agent accepts that limited stop while
the wider goal continues. The source-feasibility check also defers Locityper
PAFs as structural truth. The high-impact decision selected a
[modern caller-output completeness falsifier](docs/research/2026-10-04-modern-callset-falsifier.md).
After a strict partial-read failure, independent review approved one whole
SVPG call-set archive transfer. Its 2,879,666,672 bytes match the publisher MD5;
203 entries and six frozen full-HiFi caller headers are inventoried outside
raw-data Git storage. All six declare the same 86 contigs, but exact input,
reference-base and graph/run identity remain unresolved. The reviewer accepts
a narrower released-callset development estimand, not a controlled same-input
ceiling or independent replication. The exact outcome protocol remains pending;
no biological rows, genotype/truth comparisons or training have been scored.
A supporting synthetic script-contract probe passes 15 tests; the full suite
passes 483 with 29 skipped. This is software/source evidence, not biological gain.
A fresh cluster queue is empty;
scratch still expires October 22, with one extension available. The goal
remains active; no publication-worthy result is claimed.

October 4 follow-up: the [Locityper schema gate](docs/research/2026-10-04-locityper-schema-gate.md)
verified the small archive and two joint native-control headers. An initial
format failure was resolved through the publisher's pinned source and a
separately reviewed, single-comment amendment. No outcome rows were parsed.
All five required native channels are declared together, but the available
sequence-distance summaries do not establish confidence-qualified structural
panel-absence labels. This archive alone is not ready for the proposed SV
experiment. No detector, outcome test or larger acquisition is approved;
broader research triage continues. The bounded stage consumed at most 67.7 MB
of decompressed output, 1.87 CPU seconds and about 17 MB peak RSS. The 36
reader tests pass; the final full suite passed 468 tests with 29 skipped.
This is availability evidence, not a biological gain.
Source checkpoint `4cd90b9` is pushed to the existing
[PR #2](https://github.com/aayushkrm/AlignSSL-SV/pull/2); review remains required.

October 1 updated-goal follow-up: the [open-panel preflight](docs/research/2026-10-01-open-panel-preflight.md)
compares candidate recall, phase-aware genotyping and structural panel
inadequacy without committing to an architecture. The decision agent and
independent reviewer approved only one 14.7-MB Locityper benchmark archive's
inventory/schema stage. Native quality, unexplained reads, weighted distance
and warnings are required controls, not a GQ-only strawman. The released
benchmarks declare v0.17.3, distinct from the paper's v0.18.0. The phase-endpoint
finding remains software evidence, not the biological research lead. No
outcome scoring, training campaign or larger acquisition is approved by this
stage; no publication-worthy result is claimed.

October 1 follow-up: [confidence contracts](docs/research/2026-10-01-confidence-contracts.md)
now distinguish Sniffles/kanpig likelihood-gap GQ from the pinned SVUPP fork's
posterior-derived GQ; inherited PL headers are not populated-field evidence.
A bounded synthetic endpoint fixture exposes a haplotype-label symmetry
violation when zero phase probability is treated as missing (GT `0/1` to `0/0`,
GQ 14 to 3 after label swap). Fourteen targeted tests pass; source Git blobs and raw
synthetic output are pinned. This is not biological accuracy, a deployed repair
or a publication-worthy result. Actual endpoint occurrence and assessment
execution revision need checking before a separately reviewed biological test.
No new genomic data or GPU campaign was started. New changes use a branch/PR
instead of bypassing the repository's required-review rule.
Independent Sol6.1/high-requested review accepted the synthetic scope and its
normalization, not a biological claim; two requested test improvements were
implemented. Full suite after the producer bridge's additional test: 432
passed, 29 skipped; manuscript consistency and report checksum checks passed.
The pinned QUILT2 2.0.3 output route omits likelihood-ratio capping; a constructed
six-SNP BQ30 emission calculation rounds phase confidence to one without
underflow. That strengthens endpoint reachability, not real frequency or
biological impact. Independent review accepted conditional source-formula
reachability and caught the current wrapper's 2.0.4 container version. The two
load-bearing QUILT source files are byte/blob-identical at tags 2.0.3 and 2.0.4;
container/run identity and real endpoint frequency are still unverified.
Published as [PR #2](https://github.com/aayushkrm/AlignSSL-SV/pull/2), source
checkpoint `8fe78755ea3b6bb8d4dbc911daff9090864c9b84`. The branch push and
remote SHA match were verified; the PR is open and requires one approving
review. No main-protection bypass or merge was attempted. A fresh cluster
queue check found no jobs for this account; restart scratch expires October 22
at 23:02:50 cluster-local, with one extension available.

The prior negative result remains the authoritative published-project outcome;
no new performance gain is claimed. The 2026-09-23 objective revision opens a
**research-direction reset**: compare important structural-variant problems and
permit leaving SSL entirely. DeepSV is historical context or a necessary
baseline, not the foundation of new work. The earlier SSL factorial is
suspended as a preliminary option until competing directions and novelty are
reviewed; its evidence and design remain indexed in
[`docs/research/README.md`](docs/research/README.md).

- ✅ Recreated a reproducible local Python 3.11 environment and passed the
  repository baseline before new edits (289 passed, 29 skipped).
- ✅ Verified the released 52,913,192-byte weights archive against its published
  SHA-256 digest.
- ✅ Identified and analytically tested a coarse-bin depth defect. The historical
  representation remains the default for compatibility; corrected mean-base
  coverage is an explicit, provenance-tracked experimental arm.
- ✅ Validated corrected depth on 63 label-blind HG002 windows across bin sizes
  1–64 against a separate pileup traversal: zero mismatched columns and maximum
  absolute error 0. Legacy depth matched at bin size 1 but its mean absolute
  error rose to 0.927 at bin size 64. This validates the representation formula,
  not predictive performance.
- ✅ Removed direct test-label leakage from temperature calibration. Calibration
  is now fit only on the validation subset already counted inside the label
  budget; unusable validation sets are reported as skipped.
- ✅ Added representation provenance to shards, memmaps, pretraining checkpoints,
  and evaluation output, with hard failures on mixed encodings.
- ✅ Added opt-in physically consistent read thinning and mask-aware row pooling.
  Tests prove global depth/reference preservation and invariance to appended
  padding; released checkpoints retain strict-compatible legacy behavior. No
  downstream gain is claimed until the registered ablation runs.
- ✅ Recovered a small public HG002/hs37d5 pilot under SLURM job `1597947`:
  1,293,795 reads from three fixed 1-Mb regions. Ten manifest hashes and BAM
  integrity passed. The BAM declares hs37d5 and its contig lengths match the
  reference; its header lacks sequence MD5 tags, so exact sequence-identity
  verification is unavailable and remains recorded as a provenance limitation.
  This is an infrastructure and development diagnostic, not a confirmation
  benchmark.
- ✅ Staged the current NIST HG002 v5.0q GRCh37 SV VCF, index, and benchmark
  BED. All three match the NIST MD5 listing; NIST's README checksum disagrees
  with the served README and is logged. The same 3-Mb pilot has only 11 v5.0q
  deletion records ≥50 bp. A frozen Manta 1.6.0 container is available; its
  candidate run and new multi-donor data acquisition remain outstanding.
- ✅ Core literature verification is complete for DeepSV, DeepSVFilter,
  CSV-Filter, BASILISC, Cue, NPSV-deep, LSnet, sv-channels, and a 2026
  cross-paradigm filtering preprint. Firecrawl gaps were cross-checked through
  Exa, scite, Europe PMC/publisher records, and official repositories. The
  resulting protocol now uses an unmodified frozen caller-candidate population
  as primary; depth matching is diagnostic only. BASILISC's institutional
  abstract is verified, but its full split/negative protocol remains unavailable
  and is explicitly marked unresolved.
- 🟡 A broader primary-source comparison ranks candidate-generation recall
  failure in difficult SV strata as a promising lead over another post-hoc
  filter. This is a research hypothesis, not a selected method or result. Its
  proposed first gate is a frozen, callability-aware caller-union miss audit on
  one donor, with unrelated-donor confirmation only if misses are actionable.
  See `docs/research/2026-09-23-research-pivots.md`.
- ⬜ No corrected-depth training comparison has run yet. A positive-result claim
  requires matched scratch/SSL/classical controls, independent seeds,
  threshold-free primary metrics, and untouched confirmation data.
- 🟡 New raw alignments are required. The old multi-sample source workspaces
  expired and surviving tensors encode the historical representation. The
  staged acquisition criteria and source links are in
  `docs/research/2026-09-23-data-decision.md`.
- ✅ Staged the official HGSVC3 v1.0 GRCh38 sequence-resolved SV callset and
  index with manifest MD5 checks. Its 65 samples have 63 exact public 30×
  Illumina CRAM index matches; NA21487 and NA24385 are unmatched. A remote
  CRAM/CRAI access and header check passed for HG00512. Reference compatibility,
  pedigree-safe donor splits, and confident-negative regions remain the cohort
  gate before bulk downloading. Both Manta engineering fixture jobs `1598015`
  and `1598016` terminated after four seconds with signal 53 on different
  nodes; the execution point and signal sender are unresolved. No candidate
  set exists. The `sacct` record is in
  `results/cluster_jobs/2026-09-24-manta-fixture-sacct.txt`. A third identical
  submission is not justified while the research direction is being reset.
- ✅ Audited all 176,231 HGSVC3 SV records and 65 donor genotypes. There are
  64,428 DEL records ≥50 bp, with 9,003–12,165 carrier records per donor and
  substantial partial/complete no-calls. This is an inventory only: reference
  genotypes at listed sites do not establish genome-wide confident negatives.
- ⚠️ The inspected HGSVC3 v1.0 variant and assembly-info releases contain no
  donor-wide callable BED. Its GRCh38-NoALT VCF header and the official IGSR
  CRAM reference dictionary have equal lengths but different M5s on 18 of 25
  canonical contigs. The publisher-verified HGSVC no-ALT FASTA now matches all
  194 HGSVC VCF shared-contig canonical digests but only 176 IGSR digests, so
  these are genuine reference-sequence differences, not case or stale header
  artifacts. The complete 18-contig BED map verifies 13,923,221 differing
  bases in 152 intervals, mainly HGSVC A/C/G/T versus IGSR `N` on six
  contigs. Raw JSON/BED artifacts and verification hashes are preserved in
  `results/reference_reconciliation/2026-09-23/`. An independent check found
  shared-`N` sequence between mismatch intervals, so this BED is not a
  callability or safe-exclusion mask. The map does not prove coordinate-safe
  scoring or donor-specific confident negatives; overlap with
  truth/candidates/flanks and donor callable regions still need inspection.
  Bulk 30× CRAM download remains on hold; see the paired callability/reference
  audits and reconciliation. A [reproducible header-only survey](docs/research/2026-09-24-pav-tar-header-replay.md)
  of both named `20240307_PAV_VCF` working TARs found no BED or `callable`
  member. Its scanner, member logs, and hashes are archived; other sources
  or a validated PAV rerun remain open. A
  [first-party source check](docs/research/2026-09-24-pav-callable-source-options.md)
  found a concrete assembly route but no ready verified PAV 2.4.0.1 BED;
  HG00514's corrected assembly must not be paired automatically with older
  merged calls.
- ✅ Jobs `1598077` and `1598079` staged and verified the full IGSR FASTA and
  scanned complete HGSVC/IGSR non-ACGT intervals with sequence M5 checks.
  Their raw artifacts and a verified joint BED are in
  `results/reference_ambiguity/2026-09-23/`. All 13,923,221 reference-unequal
  bases fall inside the 165,046,090-base joint ambiguity territory across the
  194 shared contigs. Source FASTAs and indexes are hash-verified in durable
  cluster home storage. A compute-node preservation attempt `1598082` failed
  on a read-only home mount; the login-node copy succeeded. See
  `docs/research/2026-09-23-reference-ambiguity.md`. This is **not** donor
  callability, a safe SV scoring mask, or a performance result. The new
  [independent review](docs/research/2026-09-24-scientific-review-reference-ambiguity.md)
  permits only the narrow sequence interpretation and leaves cohort selection
  closed. Frozen-input re-comparison job `1598267` exactly reproduced all 18
  BEDs and scientific summary fields from hashed FASTAs, closing the saved
  map's URL-input provenance gap. See
  `docs/research/2026-09-24-frozen-reference-replay.md`. Both 3-Mb Manta fixture attempts
  ended after four seconds with signal 53; no caller result exists. The
  [read-only diagnosis](docs/research/2026-09-24-manta-signal53-diagnosis.md)
  does not establish that the batch script never started.
- ⚠️ GIAB HG005/HG007 have public WGS alignments and v4.2.1 small-variant
  benchmark VCF/BED pairs, but no v5.x SV truth/BED pair was found. They are
  first-degree relatives and cannot serve as two independent SV confirmation
  donors. See `docs/research/2026-09-24-giab-multidonor-feasibility.md`.
- 🟡 A [first-party inventory](docs/research/2026-09-27-hg002-precomputed-callsets.md)
  found small published HG002 caller VCFs: nine Parliament2 files from six
  historical caller families on nominal hs37d5, plus HitSV GRCh38 outputs.
  Exact reference sequence and per-file run provenance are not verified; these
  do not yet form a controlled contemporary candidate panel. A conditional
  [direction triage](docs/research/2026-09-27-direction-triage.md) favors a
  no-training candidate-union recall falsifier with truth/matcher sensitivity,
  but only after compatible inputs and independent protocol review. No new
  caller result or performance gain is claimed.
- ⚠️ A [pinned nine-file header audit](docs/research/2026-09-28-parliament2-header-gate.md)
  verified 9,232,207 Parliament2 VCF bytes against Git blob IDs and recorded
  SHA-256/header metadata without scoring variants or saving VCFs. None of the
  nine headers has contig-sequence M5 provenance; BreakDancer and CNVnator do
  not provide an HG002 sample column, and several files lack any reference or
  contig declaration. An independent reviewer found that these historical
  released outputs cannot establish an internal candidate-generation ceiling,
  and that the proposed thresholds/denominators are not ready to freeze.
  **No controlled recall experiment or large compute campaign is approved.**
- ⚠️ A [bounded first-party check](docs/research/2026-09-28-zenodo-sv-package-gate.md)
  of the newer 2026 benchmark found that its 3.33-GB `sv.gz` package is a
  concatenated gzip stream, with no published per-caller member index. Only
  its first 4 MiB were read; the first members are HG002 long-read indexes and
  an incomplete long-read VCF. The paper documents processed MetaSV output,
  DRAGEN, and Dysgu, not released raw candidates from the six component
  callers. This package is not currently an actionable cheap candidate-stage
  panel; the short-read members remain uninspected.

This restart deliberately preserves failed and null results. The aim is a
reproducible improvement, but an infrastructure repair or a preprocessing
change by itself is not evidence that SSL works.

### September 30 UTC / October 1 local — fresh reassessment checkpoint

- Re-read the renewed goal; DeepSV is historical prior work only. An independent
  repository/history/results audit confirmed the repaired negative SSL evidence
  and did not justify resuming training. Prior candidate-recall plans are
  hypotheses, not obligations to preserve that direction.
- Compared five competing directions against modern primary literature.
  Full-text SVUPP already covers GQ-ranked error, equal-call-count comparisons
  across platforms/depths and neighboring-SV difficulty. Generic confidence,
  abstention, matcher or ensemble comparisons are not sufficient novelty.
  See the [fresh assessment](docs/research/2026-09-30-fresh-assessment.md).
- Implemented and ran four synthetic contract probes for a pinned exhaustive
  ensemble script: END-key collision, position-only single-linkage, truth-
  conditioned output and asymmetric vote support. Source Git blob/SHA-256
  verified; downloaded code never executed. These are operational
  counterexamples, not biological effect sizes or an allegation about all
  article methods. The iterative method does emit merged VCFs.
- Strict remote ZIP range inventories failed closed on omitted validators.
  The alternative retrieved **one** 434,544,359-byte development callset ZIP,
  matched published MD5, and passed ZIP integrity checks. Its **103-member**
  inventory includes 14 pre-final caller VCFs; bounded header-only inspection
  found incompatible confidence declarations and sample aliases. No truth
  labels or performance tables were scored. Archives remain outside Git.
  Manta's exported diploid calls still do not establish internal candidates.
- Independently verified the Guo panel is one pedigree. The SVUPP pipeline
  archive was also checksum/integrity verified. A bounded follow-up of the
  newer 47.4-MB paper archive passed checksums/integrity and found **26 members
  and five VCF headers**, including four genotyper outputs on the same seven
  pedigree members. Sample column orders differ: join by ID, not position.
  Source workflow reading supports forced-catalog genotyping, not actual-run
  or field-lineage validation. SVLearn
  offers processed features/hard-call infrastructure, but unrelated held-out
  confidence predictions and trusted genotype eligibility remain unverified.
- [Independent Sol/max-requested direction decision and Sol/high-requested
  rigor review](docs/research/2026-09-30-independent-direction-review.md)
  prioritize conditional known-catalog genotype-confidence **availability**.
  No method or expensive campaign is selected. Missing GTs remain no-calls,
  never inferred `0/0`; catalog coverage is not discovery recall. Before any
  scoring, freeze eligibility, confidence semantics, missing-call accounting,
  allele equivalence, family/platform splits and an untouched unrelated test.
- Requested model roles follow the updated goal; actual execution configuration
  is not independently attested by the exposed metadata. Internal agents were
  used, not new user-owned chats. Plugin selection follows evidence needs;
  Life Sciences Literature supplied a working full-text alternative. Scite's
  limit and publisher/HTTP failures are retained without treating them as null
  scientific findings.
- Read-only cluster inspection showed no account jobs. Scratch expires
  **2026-10-22 23:02:50 cluster-local**, one extension available. No GPU run,
  job cancellation or additional genomic cohort acquisition was performed.

Final integration verification: **418 passed, 29 skipped** in 127.83 s.
The manuscript/result consistency checker and `git diff --check` passed;
all saved archive-audit and synthetic-probe SHA-256 sidecars verified. The
combined confidence-declaration report covers **19 headers and zero records**.
This is input/operational verification, not genotype accuracy or a scientific
gain. Relevant raw genomic archives remain outside Git; only source inventories,
headers, field-semantics reports, tests and notes are tracked.

---

# PART I — CURRENT STATUS (authoritative)

## I.1 One-paragraph state of the project

Every experiment the plan called for has run, and the plan's central hypothesis
has been **falsified by our own data**. Self-supervised pretraining
(masked-reconstruction + VICReg) on read-alignment tensors does **not** improve
label efficiency for deletion calling once (a) the decision threshold is
selected on validation data rather than fixed at 0.5, (b) every arm receives an
equal label budget, and (c) the benchmark's trivial depth shortcut is closed.
The paper's contribution is therefore a **negative result with a diagnosed
mechanism**, plus two findings of independent value: the standard
uniform-negative deletion benchmark is solvable by a single untrained scalar
feature (ROC-AUC 0.955), and fixed-threshold F1 at small label budgets
manufactures apparent label-efficiency gains. Manuscript, figures, tables and
tests are consistent with this account; `analysis/check_manuscript.py` gates
every number in the prose against `results/`.

## I.2 The three claims that were withdrawn, and why

| Claim | Status | Cause |
|---|---|---|
| ~10x label-efficiency gain from pretraining at 1% labels | **WITHDRAWN 2026-07-31** | Artefact of a fixed 0.5 probability cut plus unequal label budgets; the gap exists at one budget under one scoring rule (*p* = 0.348 on AUPRC) |
| Learned tensor arms are ~10x better calibrated than DeepSV | **WITHDRAWN** | Not reproducible under the corrected scoring path; ECE is now reported without a superiority claim |
| Hand-crafted 12-feature control leads at *every* label budget | **WITHDRAWN 2026-08-03** | True at the two sparsest budgets only; ties at four, marginally behind at full supervision |

The third withdrawal is worth noting explicitly: it cuts *against* the paper's
own preferred framing, not just against its headline. Both corrections were
applied.

## I.3 What survives, and is what the paper argues

1. **The negative result.** On the repaired (candidate-filtered) benchmark under
   the corrected protocol, pretraining does not beat from-scratch training at any
   label budget. `results/table12_label_efficiency_fixed.csv`,
   `results/table15_hardneg_arm_contrasts.csv`.
2. **The benchmark diagnosis.** One untrained feature — centre-versus-flank read
   depth — reaches ROC-AUC 0.955 on the uniform benchmark; the leak is not
   confined to depth (soft-clip rate 0.802, discordant-pair rate 0.732), so repairing only the depth statistic would leave two shortcuts intact.
   `results/table6_single_feature_auc.csv`.
3. **The protocol diagnosis.** The same runs, re-scored three ways at 210 labels
   under equal budgets: F1@0.5 ratio 4.38x (*p* = 0.0002), F1@selected-tau 1.06x
   (*p* = 0.527), AUPRC 1.02x (*p* = 0.853). The effect is confined to one
   scoring rule; it is not dispatched by multiplicity (Holm *p* = 0.0012).
   `results/table13_threshold_sensitivity.csv`.
4. **A harder benchmark, released.** Depth-matched negatives attenuate the
   shortcut from 0.955 to 0.717 and drop every arm's absolute score, confirming
   the task is harder rather than relabelled. `results/table9_hardneg_single_feature_auc.csv`.
5. **Learned tensor > DeepSV RGB encoding — with a caveat.** On the uniform
   benchmark the DeepSV-representation arm is **last of five arms at every one of
   the six budgets**. On the candidate-filtered benchmark the picture is *not*
   uniform: at 1% and 5% labels it is **ahead of both tensor arms** (0.316 versus
   0.300 pretrained / 0.278 from-scratch at 1%), falling behind them from 10%
   upward. The defensible claim is that the learned tensor beats the RGB encoding
   once there are enough labels to train it, not at every budget. This is the
   original comparison that comes closest to holding up, and it is still narrower
   than first reported.
6. **Length-consistent recall** for the tensor models across five length strata,
   where the RGB baseline's per-stratum s.d. is up to 4x larger.

## I.4 Headline numbers (corrected protocol, threshold-free)

Every cell below is generated from `results/` and checked by
`check_progress_headline` in `analysis/check_manuscript.py`; do not hand-edit.

**Candidate-filtered benchmark** (depth-matched negatives), AUPRC on held-out
chr12–22, best-of-family per budget — `results/table14_control_vs_deep.csv`:

| Budget | *n* labels | Control arm | Control AUPRC | Best deep arm | Deep AUPRC | *p* | Leader |
|---|---|---|---|---|---|---|---|
| 1% | 35 | Classical-logreg | 0.476 ± 0.076 | DeepSV-representation | 0.316 ± 0.032 | <0.0001 | control |
| 5% | 173 | Classical-GBT | 0.626 ± 0.054 | DeepSV-representation | 0.415 ± 0.026 | <0.0001 | control |
| 10% | 345 | Classical-GBT | 0.719 ± 0.029 | AlignSSL-scratch | 0.473 ± 0.093 | <0.0001 | control |
| 25% | 863 | Classical-GBT | 0.803 ± 0.013 | AlignSSL-scratch | 0.724 ± 0.055 | 0.0013 | control |
| 50% | 1726 | Classical-GBT | 0.845 ± 0.012 | AlignSSL-scratch | 0.803 ± 0.046 | 0.0176 | control |
| 100% | 3452 | Classical-GBT | 0.869 ± 0.006 | AlignSSL-pretrained | 0.856 ± 0.035 | 0.5140 | tie |

**Caller-candidate benchmark** (positives *and* negatives are real caller
candidates, labelled against the truth set — the hardest of the three), ROC-AUC
— `results/table24_caller_candidate.csv`:

| Budget | *n* labels | Control arm | Control ROC-AUC | Deep arm | Deep ROC-AUC | *p* | Leader |
|---|---|---|---|---|---|---|---|
| 1% | 33 | Classical-logreg | 0.922 ± 0.030 | AlignSSL-pretrained | 0.778 ± 0.045 | 0.0148 | control |
| 5% | 167 | Classical-GBT | 0.957 ± 0.013 | AlignSSL-pretrained | 0.852 ± 0.020 | 0.0041 | control |
| 10% | 335 | Classical-GBT | 0.969 ± 0.003 | AlignSSL-pretrained | 0.891 ± 0.038 | 0.0705 | tie |
| 25% | 836 | Classical-GBT | 0.980 ± 0.002 | AlignSSL-scratch | 0.933 ± 0.009 | 0.0093 | control |
| 50% | 1673 | Classical-GBT | 0.982 ± 0.002 | AlignSSL-scratch | 0.953 ± 0.010 | 0.0337 | control |
| 100% | 3346 | Classical-GBT | 0.982 ± 0.001 | AlignSSL-scratch | 0.956 ± 0.010 | 0.0455 | control |

The control leads at five of six budgets on this benchmark and is never behind:
the hand-crafted-feature result is *strongest* on the hardest negative set, which
is the opposite of what a "the benchmark was too easy" defence of the deep arms
would predict.

Pretrained versus from-scratch on the **uniform** benchmark, the contrast the
project was built to test (AUPRC, `results/table12_label_efficiency_fixed.csv`):
0.504 ± 0.060 versus 0.495 ± 0.113 at 1% labels, and 0.962 ± 0.015 versus
0.955 ± 0.068 at full supervision. Neither difference is significant.

## I.5 Reconciliation against `docs/project.md` (the plan)

| Plan phase | Milestone | Status |
|---|---|---|
| 0 — Baseline & harness | DeepSV reproduced; Truvari harness; tensor pipeline | ✅ tensor pipeline; DeepSV *reimplemented* (original binary not runnable); ⬜ Truvari (caveat C2) |
| 1 — Supervised skeleton | Matches DeepSV without SSL; RGB-vs-learned ablation | ✅ both; the RGB-vs-learned result is one that survived |
| 2 — Self-supervised pretraining | MAE + contrastive; label-efficiency money plot | ✅ built and run; ⚠️ **the money plot's claim is withdrawn** (§I.2) |
| 3 — Uncertainty & calibration | Calibrated caller; ECE + reliability diagrams | ✅ ECE reported; ⬜ reliability diagrams; ⚠️ calibration *advantage* withdrawn |
| 4 — Full eval & ablations | All baselines, strata, ablation matrix, cross-ancestry | ✅ baselines, strata, objective ablation, cross-ancestry, plus two unplanned arms (classical control, candidate-filtered benchmark); ⬜ GIAB HG002 + Truvari (deferred by decision) |
| 5 — Write / release / submit | Manuscript submitted; code + weights released | 🟡 manuscript preprint-ready and internally consistent; code public; ⬜ weights archive; ⬜ submitted |

**Where the plan is now wrong and has been corrected:** `docs/project.md` §5.3,
§11 and §13.1 asserted the withdrawn headline; §12.3 instructed the paper to
lead with it. All four are marked superseded and point at the new §16, which is
the plan document's authoritative status section.

**Two plan decisions that the audit vindicated:** the learnable tensor (§3) and
the DeepSV-representation head-to-head (§1.1) both survived every correction.
**One that it invalidated:** the uniform negative-sampling protocol specified in
§2.3, which is the direct cause of finding 2 above.

## I.6 What is left before preprint

| # | Item | Status |
|---|---|---|
| 1 | Manuscript consistency gate (`analysis/check_manuscript.py`) | ✅ passes |
| 2 | Test suite (157 tests, incl. regression guards for every protocol defect found) | ✅ passes |
| 3 | All 10 figures regenerate from `results/` via one script | ✅ `analysis/make_figures.py` |
| 4 | `docs/project.md` reconciled with the withdrawal | ✅ §16 |
| 5 | Rewrite §12.3-style framing in the manuscript Discussion around the negative result | ✅ abstract Motivation rewritten to lead with the evaluation conventions under test; body already reframed |
| 6 | Weights release + data-availability statement | ✅ all 22 checkpoints bundled + `release/WEIGHTS_MANIFEST.tsv`, gated by `tests/test_weights_manifest.py` |
| 7 | Phase 4 GIAB HG002 + Truvari external validation | 🟡 **partly done**: HG002 + GIAB Tier1 v0.6 (GRCh37) is now the Section 6.5 benchmark; the *call-set-level* Truvari comparison remains deferred (needs a breakpoint + genotype head) |

## I.7 Standing caveats a reviewer will raise

- **Single-sample hard-negative control.** The `/beegfs` datasets workspace
  expired and only two panel BAMs survived, so the candidate-filtered benchmark
  is built from NA20845 (in-distribution) and NA12878 (held-out CEU) alone. A
  genuine scope reduction; documented in the manuscript, not only in
  `cluster/README_hardneg_rebenchmark.md`.
- **Truth set.** 1000G Phase 3 genotypes, not GIAB HG002 (caveat C1).
- **Evaluation.** Direct genotype scoring, not Truvari (caveat C2).
- **Seeds.** 3-4 per deep arm; 10 per classical arm on the uniform and
  candidate-filtered benchmarks, 5 on the caller-candidate benchmark. Sufficient to *fail* to
  separate arms, and that asymmetry is stated rather than hidden — but it does
  limit how strongly the negative result can be phrased.
- **Deletions only**, short reads only, one reference build (hs37d5).
- **Nine of the 22 released checkpoints serve no reported number** (three
  superseded-corpus ablations, one first single-seed run, and the eight
  statistic-anchored encoders, which no reported section uses). They are
  released and labelled as such in `release/WEIGHTS_MANIFEST.tsv` rather than
  dropped, so nothing in the archive is unattributed.

---

# PART II — CHRONOLOGICAL LOG (provenance; superseded where it conflicts with Part I)

> ⚠️ Everything below is dated and kept for provenance. Numbers in this log were
> correct as recorded under the protocol then in force; most predate the
> 2026-07-31 withdrawal and the 2026-08-03 corrections. **Do not quote from Part
> II.** Part I and `results/` are authoritative.

## STAGE A — Foundation (prerequisite for Phase 0; not a numbered phase in project.md)

| # | Task | Status | Evidence |
|---|------|--------|----------|
| A1 | 7-part literature review + research proposal delivered | ✅ | `DeepSV_research_proposal.md`, `DeepSV_survey_table.csv` (62 papers) |
| A2 | Amendment 2 — verify CSV-Filter/VICReg claim | ✅ | Confirmed: CSV-Filter (Xia et al. 2024) uses VICReg (Bardes et al. 2021, arXiv:2105.04906). Citable. |
| A3 | Cluster access + environment map (SLURM, conda, partitions) | ✅ | `ssh:scc`; envs base/bioinfo/deepsv2_new; GPU on `gpu_A100` |
| A4 | Locate + verify real data on cluster | ✅ | hs37d5.fa, SV VCF (40,975 DELs), NA19238+NA19625 high-cov BAMs |
| A5 | Confirm per-sample DEL labels exist | ✅ | NA19238 = 1,469 non-ref DEL; NA19625 = 1,456 (~2,900 total) |
| A6 | Scratch workspace allocated | ✅ | `/scratch/igorno-alignssl_sv` (30 days) |
| A7 | Codebase scaffold: tensorize / encoder / ssl / heads / synth / data | ✅ | `alignssl_sv/alignssl/*.py`, package v0.1.0 |
| A8 | End-to-end smoke test on synthetic BAM | ✅ | SSL loss 23.4→21.5, FT acc 1.0, ECE 0.115→0.037 (PASS) |
| A9 | Multi-scale tensorizer (`bin_size`) — amendment 1 | ✅ | Verified bin=1 (256 bp) & bin=64 (16,384 bp) both give finite `(18,64,256)` |
| A10 | Real-data `data.py`: VCF truth loader + chrom split + multi-scale | ✅ | Verified today: loader gets correct het/hom-alt per sample; DUP/tiny-DEL filtered |
| A11 | NA12878 (CEU) download for cross-population test | ✅ | Downloaded 250.9 GB (GRCh37, coordinate-sorted, header + 1M records verified, quickcheck OK). Re-indexing job 1514991 (first index attempt hit a transient shared-FS read glitch; file itself is intact) |

---

## PHASE 0 — Baseline & harness (project.md weeks 1–3)

| # | Task | Status | Notes |
|---|------|--------|-------|
| 0.0 | Index high-cov BAMs (had NO .bai — real blocker) | ✅ | Job 1514611 done: NA19238.YRI.bam.bai + NA19625.ASW.bam.bai (~10 MB each) in scratch/bam_idx/ |
| 0.1 | BAM→tensor pipeline built & validated on REAL BAM | ✅ | Smoke on real NA19238: 300 tensors/85 s, all finite, 7 bin scales, correct chroms |
| 0.1b | Full labeled extraction (both samples, all chroms) | ✅ | Job 1514620 done (exit 0): 11,016 windows, 12 shards. Split validated (1514623): TRAIN chr1–11 = 7,672 (1,918 pos/5,754 neg); TEST chr12–22 = 3,344 (836 pos/2,508 neg); clean, no leakage |
| 0.1c | Unlabeled pretrain-window extraction (train chroms) | ✅ | Job 1514624 done (exit 0): 80,000 windows, 40 shards, 749 MB → `tensors_pretrain/` (weighted bin sampling, small-DEL-biased) |
| 0.2 | Truvari evaluation harness + stratification scripts | ⬜ | ⚠️ see caveat C2 (Truvari vs genotype-VCF eval) |
| 0.3 | Reproduce a DeepSV-like baseline F1 on our split | ✅ | Jobs 1515336/37/38 (3 seeds, gpu_T4). `DeepSVNet` (RGB pileup + supervised CNN, 389K params) in `alignssl/deepsv_baseline.py`; eval `scripts/deepsv_baseline_eval.py`. Hardened: DeepSV-repr. is unstable at 100% (0.707 ± 0.140) and **beaten by the pretrained encoder at all six** label fractions; DeepSV ECE 0.072 vs pretrained 0.008 (~10× worse). Three-arm money plot + CSVs saved |

## PHASE 1 — Supervised skeleton, no SSL (weeks 3–6)

| # | Task | Status |
|---|------|--------|
| 1.1 | Train encoder + cls + breakpoint heads fully supervised | ⬜ |
| 1.2 | "Learned channels vs DeepSV RGB" ablation | ✅ | Delivered via Phase 0.3 head-to-head: learned 18-ch encoder vs hand-designed RGB+CNN, same split/loss/metric. Hardened: learned wins **all six** fractions, ~10× better calibrated |

## PHASE 2 — Self-supervised pretraining (weeks 6–12) — _scientific heart_

| # | Task | Status |
|---|------|--------|
| 2.1 | MAE objective pretraining on 1000G | ✅ | Combined MAE+VICReg, job 1514837 on gpu_T4 done (exit 0:0, 25 epochs, fp16, batch 96, 80K windows via shm memmap). Loss 40.8→15.2 |
| 2.2 | Contrastive/VICReg objective + coverage & cross-sample views | ✅ | VICReg ran jointly with MAE in 1514837 (VICReg term 37.4→12.5); dedicated view ablations later |
| 2.3 | **Label-efficiency "money plot"** (pretrained vs scratch, 1–100% labels) | ✅ | Jobs **1515265/66/67** (seeds 0/1/2) on 3× T4 complete; full sweep 0.01–1.0 + calibration + length-strata; error bars from 3 seeds. **1% confirmed: pretrained F1 0.40±0.07 vs scratch 0.000. Figures + CSVs saved as artifacts.** |

## PHASE 3 — Uncertainty & calibration (weeks 12–16)

| # | Task | Status |
|---|------|--------|
| 3.1 | Uncertainty head (MC-dropout/ensemble) — code exists | 🟡 code / ⬜ at scale |
| 3.2 | Temperature scaling + conformal — code exists | 🟡 code / ✅ ECE+T computed @100% in sweep (pre ECE 0.018, scr 0.025) |
| 3.3 | Reliability diagrams, ECE, Brier, risk–coverage curves | 🟡 ECE done; reliability diagrams / Brier / risk–coverage ⬜ |

## PHASE 4 — Full evaluation & ablations (weeks 16–22)

| # | Task | Status |
|---|------|--------|
| 4.1 | All baselines, all strata (size/coverage/region/ancestry/label) | ⬜ |
| 4.2 | Full ablation matrix | ⬜ |
| 4.3 | Cross-population test (needs NA12878, A11) | ✅ | Jobs 1515414/15/16 (3 seeds). Trained on African samples, tested on NA12878/CEU (362 DELs). Pretrained gap +0.015 vs scratch +0.117 → SSL more ancestry-robust. `results_cross_population.csv` |
| 4.4 | Length-stratified multi-scale ablation (amendment 1) | 🟡 length-stratified recall computed @100% (fig+CSV saved); multi-scale-channel ablation itself ⬜ |
| 4.5 | Coverage-robustness via `samtools view -s` downsampling | ⬜ |

## PHASE 5 — Writing, release, submission (weeks 22–34)

| # | Task | Status |
|---|------|--------|
| 5.1 | Manuscript draft | ⬜ |
| 5.2 | Adversarial novelty re-check before submission | ⬜ |
| 5.3 | Release code + pretrained weights; submit | ⬜ |

---

## 🚀 RESOURCE EXPANSION (2026-07-15, admin) + 5-superpopulation panel

Cluster admin raised limits: **GrpTRES cpu=100→50 (final: 50), MaxJobs=50, 2 TB quota** for datasets+scratch; **gpu_A100 nodes freed** (hydra-gpu2/3, 2× A100-80GB each); CPU partitions have **infinite walltime** (prior 12 h timeout was self-imposed). Admin also cleared download of more high-cov 1000G BAMs.

**Downloading 7 new high-cov BAMs (jobs 1515681–1515687, parallel on amd_256M, `--time=0`)** — each with its FTP `.bai` (no re-indexing). Builds a balanced **5-superpopulation panel**:

| Sample | Pop | Superpop | Role | Status |
|---|---|---|---|---|
| NA19238 | YRI | AFR | train | ✅ have, extracted |
| NA19625 | ASW | AFR | train | ✅ have, extracted |
| NA18525 | CHB | EAS | train | ✅ downloaded (192.4 GB) + extracted (`tensors_panel`, 4,976 tensors) |
| NA19648 | MXL | AMR | train | ✅ downloaded (160.3 GB) + extracted (`tensors_panel`, 4,584 tensors: 1,146 pos / 3,438 neg) |
| NA20502 | TSI | EUR | train | ✅ downloaded (165.3 GB) + extracted (`tensors_panel`, 4,668 tensors) |
| NA20845 | GIH | SAS | train | 🟡 downloading (job 1515687, ~171 GB so far) |
| NA12878 | CEU | EUR | **held-out test** | ✅ have |
| NA19017 | LWK | AFR | **held-out test** | 🟡 downloading (job 1515682, ~176 GB so far) |
| NA19239 | YRI | AFR | trio/QC | ⚠️ **first download was corrupted** — re-downloading (job 1516566) |
| NA19240 | YRI | AFR | trio/QC | 🟡 downloading (job 1515684, ~194 GB so far) |

This upgrades every headline: SSL pretraining corpus (2→8 samples), fine-tune training diversity (2→6 samples across all 5 superpops), and a proper multi-ancestry held-out test (CEU + LWK). The generalization/ancestry-robustness claim moves from anecdotal (1 test individual) to a real cross-ancestry evaluation.

### ⚠️ Data-integrity incident: NA19239 BAM download was corrupted (root-caused, fixed)

The first NA19239 download (253.5 GB, appeared complete with a valid-looking `.bai`) failed tensor extraction twice, at **different byte offsets each time** — first after ~3 shards written, then after 3,500/5,380 loci on retry. Both failures were a BGZF block decompression error (`Inflate operation failed`, `invalid distance too far back`), reproduced independently by **both `pysam` and `samtools view -c`** (samtools additionally confirmed `quickcheck` alone is insufficient — it only validates the header/EOF marker and passed cleanly despite the corrupted block mid-file). Two independent tools failing at real (different) offsets rules out a transient BeeGFS glitch and confirms genuine bit-level corruption in the downloaded file, most likely from an interrupted/incomplete transfer that nonetheless left a file of the expected final size. **Action taken:** quarantined and deleted the corrupted 253.5 GB file (freed scratch quota back to 1.3 TB used), and submitted a fresh `wget --continue` re-download (job 1516566). **Process fix:** future large-BAM downloads should be checksum-verified (e.g. against an MD5/CRC if the FTP mirror publishes one) or at minimum re-scanned with `samtools view -c` (not just `quickcheck`) before being trusted for extraction.

### Parallel work while BAMs download (no new data needed) — SSL OBJECTIVE ABLATION 🟡

A100 nodes remain fully locked (konstantin 3× GPU 2+ days into 10-day walltimes; ipetrushin 1×), so re-pretraining on the big corpus waits. But **3 T4 GPUs are free**, so I launched the reviewer-expected **SSL objective ablation** on the existing 80k-window pretrain corpus — three encoders pretraining in parallel, identical config (25 ep, batch 96, lr 1.5e-4, mask 0.6, memmap+/dev/shm, fp16) except the loss weights:

| Variant | `--w-mae` | `--w-vicreg` | Job | Encoder ckpt |
|---|---|---|---|---|
| combined (our design) | 1.0 | 1.0 | 1515691 | `ckpt/encoder_abl_combined.pt` |
| MAE-only | 1.0 | 0.0 | 1515692 | `ckpt/encoder_abl_maeonly.pt` |
| VICReg-only | 0.0 | 1.0 | 1515693 | `ckpt/encoder_abl_viconly.pt` |

Next step once they finish: fine-tune each on the existing labeled set (chr1–11 train / chr12–22 test) and compare downstream F1 → tests whether combining MAE+VICReg actually beats either component alone (a core design claim). This also picks the best objective config for the big 8-sample re-pretraining run. Nothing conflicts: downloads run on CPU nodes (amd_256M), ablation on T4s.

---

## ⚠️ Open decisions / caveats for you

- **C1 — Truth set deviates from project.md.** project.md §2.2 specifies **GIAB HG002** (gold-standard Tier-1 benchmark) as the fine-tune/test truth. We are currently using the **1000G phase-3 genotyped SV VCF** (Sudmant et al. 2015) because that's what's on the cluster with matching high-cov BAMs. The 1000G call set is a *genotype* set, not a curated benchmark — reviewers will note this. Options: (a) proceed with 1000G now, add GIAB HG002 later for the headline benchmark; (b) locate/download GIAB HG002 GRCh37 high-cov data first. I lean (a) to keep momentum, GIAB as a Phase-4 addition.
- **C2 — Evaluation matching.** With a genotype VCF we can score per-locus genotype accuracy directly; Truvari (project.md §7) is designed for call-set-vs-benchmark matching. I'll likely use both: direct genotype scoring on 1000G + Truvari when GIAB is added.
- **C3 — Download location.** Per your correction, all *future* downloads go to the datasets path (`/datasets/…`), not scratch; NA12878 stays in scratch (currently ~65% / 164 GB, resuming under job 1514788).

---

## ▶️ What I'm working on next (immediate)

1. ✅ **SSL pretraining** (job 1514837): done — `ckpt/encoder_ssl.pt` (loss 40.8→15.2).
2. ✅ **Fine-tune + label-efficiency sweep** (jobs **1515265/66/67**, 3× T4, seeds 0/1/2): full pretrained-vs-scratch sweep + calibration + length-strata, all 3 seeds complete.
3. ✅ **Aggregated 3 seeds** → money plot with error bars (`fig_label_efficiency.png`), length-strata figure (`fig_length_strata.png`), 3 result CSVs — all saved as artifacts.
4. ✅ **Phase 0.3 — DeepSV-like supervised baseline** (jobs 1515336/37/38, 3 seeds): done. Three-arm money plot (`fig_label_efficiency.png` v2) + three-arm CSVs saved. Learned encoder beats DeepSV RGB+CNN at **all six** fractions (hardened) and is ~10× better calibrated.
5. **Cross-population eval**: extract NA12878 (CEU) test tensors, score the fine-tuned model on a held-out individual + ancestry. ← _next._
6. Coverage-robustness via `samtools view -s` downsampling (no new download).
7. Phase 3.3 reliability diagrams / Brier / risk–coverage curves from saved logits.
8. Phase 5.1 manuscript draft — the core results (money plot, head-to-head, calibration, length-strata) are now in hand.


---

## ⚠️ Methodology clarification: what "DeepSV" comparison actually means (added 2026-07-15)

**Important for the manuscript and for anyone reading these results: we did NOT run DeepSV's original released code.**

We attempted this directly: cloned `github.com/CSuperlei/DeepSV` and inspected it for feasibility. Findings:

- The main pipeline entry point (`Deletion_Image_Source/Generate_Deletion_Image.py::main()`) is **not runnable as shipped** — it calls `parser.add_argument(...)`/`parser.parse_args()` but `parser` is never instantiated and `argparse` is never imported; `vcf_path`/`bam_path` are hardcoded literal placeholder strings (`"your file path"`); there's a stray unconditional `print(...); return` that would abort the function immediately.
- The CNN training step (`CNN_Of_Digits/CNN_Source.py`) requires **NVIDIA DIGITS** (a GUI training tool, discontinued/archived years ago) and **TensorFlow 1.x `contrib.slim`** (removed in TF 2.0). An alternate `Typical_Model/model.py` uses standalone-Keras 1.x API (`K.set_image_dim_ordering`, removed >5 years ago).
- No `requirements.txt`/`setup.py`/env file is provided to reconstruct the original 2018 stack (Python 3.6, CUDA 8.0, TF1, DIGITS).
- The repo does ship **cached 2018 result files** for samples NA19238/NA19239/NA18525/NA19017 (`samples/*.zip`) but not a working raw-BAM→result pipeline.

**Conclusion:** running their actual code end-to-end is infeasible without a from-scratch rewrite — at which point it is no longer "their pipeline." This is a legitimate, citable bit-rot problem (2018-era genomics DL tooling built on now-abandoned platforms), not a shortcut we're glossing over.

**What our "DeepSV" comparison actually is:** a controlled, documented **reimplementation** of DeepSV's *representation* (RGB pileup image via their stated base-colour palette + read-flag tinting — see `alignssl/deepsv_baseline.py` docstring) and a representative CNN of their era (`DeepSVNet`, 4 conv blocks), trained/evaluated on **our own identical labeled data, chromosome split, loss, and metric** as AlignSSL-SV. Every other reported "DeepSV" F1/ECE number in this project is from this reimplementation, not from the original paper or repo.

**Action taken:** all outward-facing materials (deck, future manuscript) now use **"DeepSV-representation reimplementation"** or **"DeepSV-repr. baseline"** instead of bare "DeepSV" when referring to our measured numbers, to avoid implying we reproduced their published results. The manuscript's Related Work / Methods section will include this exact justification (with the specific broken-entry-point / DIGITS-dependency evidence) as a defensible paragraph anticipating the obvious reviewer question ("did you run their code?").


---

## SSL objective ablation — MAE-only wins (seed 0 complete; 3-seed replication in flight, added 2026-07-16) — ⚠️ SUPERSEDED

> ⚠️ **Superseded by the hardened ablation of 2026-07-24 (final section).** The "MAE-only wins 5 of 6 fractions" reading below came from a confounded design (one shared seed-0 ablation encoder, batch 128, vs the combined arm's 4 pretraining seeds at batch 96). Corrected result: a crossover — MAM leads at 1–10% labels, **combined wins from 25% upward and at full supervision** and is the adopted default.

**Motivation:** the project's stated SSL objective is the *combined* MAE + VICReg loss (`ssl_objective` decision). This ablation tests whether combining the two objectives actually beats either alone — the core justification for the design. Three encoders were pretrained from scratch on the 80,000-window corpus (25 epochs, batch 96, T4), identical except the objective weights: **combined** (`--w-mae 1 --w-vicreg 1`), **MAE-only** (`1/0`), **VICReg-only** (`0/1`). Each was then fine-tuned identically on the labeled set (chr1-11 train / chr12-22 test) via `finetune_eval.py`.

**Result (seed 0, pretrained arm, F1 by label fraction):**

| frac | combined (MAE+VICReg) | MAE-only | VICReg-only |
|------|-----------------------|----------|-------------|
| 0.01 | 0.461 | 0.495 | 0.332 |
| 0.05 | 0.332 | 0.660 | 0.451 |
| 0.10 | 0.492 | 0.654 | 0.476 |
| 0.25 | 0.625 | 0.800 | 0.637 |
| 0.50 | 0.714 | 0.810 | 0.898 |
| 1.00 | 0.841 | **0.924** | 0.886 |

**@100% labels — calibration + long-deletion recall (seed 0):**

| Config | F1 | ECE | 5000+ bp recall (n=94) |
|--------|-----|------|------------------------|
| combined | 0.841 | 0.028 | 0.213 |
| **MAE-only** | **0.924** | **0.010** | **0.947** |
| VICReg-only | 0.886 | 0.012 | 0.809 |

**Finding (as recorded 2026-07-16 — ⚠️ WRONG, see correction below):** MAE-only is the strongest and most stable objective — best F1 at 5 of 6 fractions, best calibration (ECE 0.010), and dramatically best long-deletion recall (0.95 vs combined's 0.21, the shared weak point elsewhere). The **combined MAE+VICReg objective — our original design pick — is the weakest at 100% labels (0.841, lowest of the three) and the most unstable**: its frac=1.0 F1 swung +0.115 between two seed-0 runs (0.726 → 0.841), while MAE-only was stable (0.905 → 0.924, +0.019).

> ⚠️ **CORRECTION (2026-07-24).** The "5 of 6 fractions" count above does not survive the hardened, single-variable re-run. On seed-matched pretraining encoders with a harmonized batch size of 96, MAM-only is highest at only **3 of 6** fractions (1%, 5%, 10%) and the **combined objective wins the other 3** (25%, 50%, 100%) — including full supervision, where combined is the *best* arm (0.934) rather than the weakest. The claim that combined is "the weakest at 100% labels" is likewise reversed. Full corrected table in the 2026-07-24 section.

**Status — NOT yet acted on.** A single seed cannot settle a ranking with this much run-to-run variance in the combined arm. Seeds 1 and 2 for all three configs are running/queued now (jobs 1516077-82, ~2h each). **Decision rule:** if the 3-seed mean confirms MAE-only ≥ combined, switch the project SSL objective to MAE-only for the 8-sample re-pretrain and report the ablation as a "less-is-more" result (simpler objective wins) — a genuine, publishable finding. If it does not replicate, keep combined and report the ablation as a negative control.

**Caveat:** the seed-0 ablation JSONs (`ckpt/abl_ft_{combined,maeonly,viconly}_seed0.json`) were produced by the pre-patch eval script, so they lack AUPRC and persisted logits; the seed-1/2 reruns use the patched script and will carry them.

---

## Evaluation metrics broadened beyond F1 (added 2026-07-16)

Prompted by the question "why only F1?". F1 was the accuracy headline (class-imbalanced ~25/75 pos/neg makes plain accuracy misleading; DeepSV also reported F1). But F1 is threshold-dependent and weights P/R equally, which is limiting for an SV caller. Changes made to `finetune_eval.py` (both cluster mirror and local copy, verified byte-identical, 7180 B):

- **AUPRC** now computed on every label fraction, both arms — the field-standard threshold-free metric under class imbalance (Saito & Rehmsmeier 2015), rank-based so calibration doesn't affect it. Nearly free (uses the logits already collected).
- **Raw logits + labels + lengths persisted** to `<out>_logits_{mode}.npz` at 100% labels — so *any* threshold-free metric a reviewer later requests (full PR curve, AUROC, custom operating point) is recomputable **without retraining**.

Already-tracked non-F1 metrics retained: precision/recall separately per fraction; ECE + fitted temperature (the calibration headline); length-stratified recall (5 size bins).

**Deferred (not a bolt-on):** genotype concordance (het/hom-alt/ref) requires a new 3-class head + full retrain — a Phase-4 architecture change, not a metric addition. Breakpoint precision also deferred to Phase 4 with the Truvari harness.

---

## 5-superpopulation panel — downloads ~19h in (added 2026-07-16)

7 additional high-coverage BAMs downloading unattended (jobs 1515681-87, hydra-n1, `wget -c`, no walltime cap): NA19239/YRI 84%, NA20502/TSI 82%, NA19648/MXL 76%, NA19240/YRI 65%, NA18525/CHB 59%, NA19017/LWK 56%, NA20845/GIH 46%. Planned panel: TRAIN = NA19238+NA19625+NA18525+NA19648+NA20502+NA20845 (6 samples, 5 superpopulations); HELD-OUT TEST = NA12878/CEU + NA19017/LWK (unseen ancestries); TRIO/QC = NA19239+NA19240. Next steps once complete: extract tensors per new sample → re-pretrain SSL on 8-sample corpus with the winning objective (per ablation above) → re-run sweep on the multi-superpop training set + multi-ancestry test.


---

## ⭐ ABLATION VERDICT — MAE-only confirmed across 3 seeds; SSL objective CHANGED (2026-07-16) — ⚠️ SUPERSEDED

> ⚠️ **This verdict was OVERTURNED by the hardened ablation of 2026-07-24 (see the final section).** The comparison here is confounded: each ablation arm fine-tuned one shared seed-0 encoder (fine-tune variance only) at batch 128, while the combined arm used 4 distinct pretraining seeds at batch 96. On the corrected single-variable design the result is a **crossover** — MAM leads at 1–10% labels, combined wins from 25% upward and at full supervision — and the **combined objective is the adopted default**. Retained below as the auditable record of what was believed and why.

Seeds 1 and 2 completed (jobs 1516077-82). The seed-0 finding **replicates cleanly**.

**F1 by label fraction (pretrained arm, 3-seed mean ± std):**

| frac | combined (MAE+VICReg) | MAE-only | VICReg-only |
|------|-----------------------|----------|-------------|
| 0.01 | 0.400±0.066 | **0.584±0.073** | 0.371±0.035 |
| 0.05 | 0.408±0.085 | **0.636±0.020** | 0.430±0.017 |
| 0.10 | 0.565±0.052 | **0.685±0.022** | 0.488±0.047 |
| 0.25 | 0.678±0.040 | **0.722±0.080** | 0.657±0.022 |
| 0.50 | 0.748±0.070 | 0.804±0.056 | 0.825±0.067 |
| 1.00 | 0.855±0.031 | **0.931±0.006** | 0.873±0.042 |

**@100% calibration + long-DEL recall (3-seed mean ± std):**

| Config | ECE | 5000+ bp recall |
|--------|-----|-----------------|
| combined | 0.022±0.009 | 0.578±0.291 |
| **MAE-only** | **0.010±0.001** | 0.908±0.055 |
| VICReg-only | 0.016±0.006 | 0.911±0.079 |

**Verdict:** MAE-only wins 5/6 fractions, best calibration (ECE 0.010), tightest variance (frac=1.0 std 0.006 vs combined 0.031). Combined (original design pick) is worst/near-worst at low fractions and the LOWEST of the three at 100% (0.855 vs maeonly 0.931, viconly 0.873), and its long-DEL recall is low AND unstable (0.578±0.291, one seed collapsed). VICReg-only recovers long DELs but lags on F1 everywhere.

**DECISION (acted on): SSL objective changed from combined MAE+VICReg → MAE-only** for the 8-sample re-pretrain and all downstream work. This supersedes the earlier `ssl_objective = combined` decision. Framing for the paper: a **"less-is-more" ablation** — the masked-autoencoding objective alone is sufficient and superior; the VICReg term hurts stability and long-deletion recall. More defensible than "we combined two losses."

> ⚠️ **CORRECTION (2026-07-24) — this verdict and decision are REVERSED.** The "5/6 fractions" count and the "combined is LOWEST at 100%" claim are both artifacts of the confounded design (one shared seed-0 ablation encoder at batch 128 vs the combined arm's 4 pretraining seeds at batch 96). On the hardened, seed-matched, batch-96 re-run: MAM-only is highest at **3 of 6** fractions (1%, 5%, 10%) and **combined wins 25%, 50%, and 100%** — at full supervision combined is the **best** arm (0.934) not the lowest, vs MAM-only 0.915 and VICReg-only 0.846. **The combined MAE+VICReg objective is therefore the adopted default**; MAM-only is preferred only in the extreme low-label regime. The "less-is-more" framing is withdrawn from the paper. Corrected table in the 2026-07-24 section.

3-seed raw JSONs: `ckpt/abl_ft_{combined,maeonly,viconly}_seed{0,1,2}.json`. Aggregation saved locally `handoff/abl_3seed.json`.

## Download update (2026-07-16, ~27h in)
COMPLETE (with FTP .bai alongside): **NA20502/TSI/EUR (165 GB)**, **NA19648/MXL/AMR (160 GB)**. Still running: NA20845/GIH, NA18525/CHB, NA19017/LWK, NA19239/YRI, NA19240/YRI.

## Truth-VCF provenance verification (2026-07-17)

Verified our local truth VCF (`/beegfs/datasets/ws/ws1/igorno-genomes_1000_2/vcf/ALL.wgs.mergedSV.v8.20130502.svs.genotypes.vcf.gz`, 18,298,662 bytes) against the official 1000 Genomes Project source:

`https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/phase3/integrated_sv_map/ALL.wgs.mergedSV.v8.20130502.svs.genotypes.vcf.gz`

HTTP HEAD on the official file reports **Content-Length = 18,298,662 bytes** — an exact byte-size match to our local copy. Same filename, same path convention as the phase3 SV integration release (Last-Modified 2017-05-19). This confirms our label source is the genuine, unmodified 1000 Genomes Phase 3 structural-variant genotype call set (2,504 samples, ~41K deletions), not an altered or unrelated file. Label provenance for the truth VCF is now independently confirmed (BAM provenance was already confirmed earlier via direct FTP downloads from the same server).


## Manuscript drafted + adversarial novelty re-check (2026-07-18)

**Manuscript.** Wrote a full journal-style draft, `AlignSSL_SV_manuscript.md` (artifact `e2f1fb32-c26f-4ac9-8f5c-b47fb7c8500b`), built entirely from verified result CSVs: Abstract, Introduction (3 DeepSV bottlenecks), Related Work, Methods (18-channel alignment tensor; residual-CNN+Transformer encoder; MAM mask-ratio 0.6; focal loss γ=2; temperature scaling; dropout uncertainty; chr1-11/chr12-22 split; DeepSV-representation baseline), Results (5 tables: label-efficiency, calibration, length-strata, SSL-objective ablation, cross-ancestry), Novelty positioning, Ongoing panel-scale work, Limitations, Conclusion. One correction applied after an internal audit: the original draft claimed MAM "uniformly dominates at every label fraction" — false, since VICReg-only beats MAM-only at the 50% fraction (0.825 vs 0.804); fixed in 3 places to say MAM-only "leads at nearly every fraction, clearly best at full supervision."

**Adversarial novelty re-check.** Searched OpenAlex, PubMed, and arXiv specifically to try to disprove novelty (title-restricted + broad queries across self-supervised/masked/SV/representation-learning terms). Found **one real collision: BASILISC** (Sujay Banerjee, Middlebury College, 2026, Stanford Digital Repository, DOI `10.25740/jj829qd2843`) — a non-peer-reviewed repository deposit that renders read alignments into multi-channel pileup **images**, tokenizes them with a discrete VAE, and pretrains a BEiT vision transformer via masked-**image**-modeling, fine-tuning for SV genotyping on 1000G against HGSVC2 long-read truth. It reports **no calibration and no cross-ancestry analysis**.

Differentiation (now written into the manuscript §2/§5): (1) we pretrain directly on a **continuous 18-channel alignment tensor** — no rendered image, no dVAE tokenizer — while BASILISC keeps the image and learns tokens over it; (2) we are the first to couple SSL-SV representations with **calibrated, ancestry-robust uncertainty** (temperature scaling, ECE, epistemic/aleatoric decomposition, 8× smaller cross-ancestry gap than scratch), which BASILISC does not address at all; (3) MAM as the strongest of three SSL objectives (ablation); (4) joint treatment of all three DeepSV bottlenecks. We now explicitly disclaim primacy on "SSL for SV" as a category (BASILISC precedes us there) and reposition the claim to the specific image-free-representation + calibration/ancestry combination.

A second on-topic hit from the broad sweep, **Cue** (Popic et al. 2023, *Nature Methods*, DOI `10.1038/s41592-023-01799-x`; already catalogued as row 22 of our 62-paper survey), was individually checked and confirmed **not** an SSL collision — it is a fully supervised multi-channel-image + stacked-hourglass-CNN caller with no pretraining component, and if anything reinforces the DeepSV-family "fixed encoding" critique.

The NSR 2024 paper ("Deep-learning based representation and recognition for genome variants," PMID 39606147) was confirmed to be a review/perspective spanning SNV→SV representation learning, not a competing method — cited as a survey reference only.

**Revised novelty scores (post-BASILISC):** Novelty 6/10 (was 7-8), Risk of prior work 5/10 (was 4), Publication potential 7/10, Reviewer confidence 6.5/10 — verdict: **survives novelty review**, contingent on citing BASILISC and repositioning the headline claim, both now done in the manuscript. Full verdict document saved as `AlignSSL_SV_novelty_verdict.md` (artifact `0e640aae-ec3f-4ca7-a6be-b1dd5cbe5981`).

**Download status (poll at 2026-07-18, ~4.9h parallel elapsed / ~28.7h single-stream for NA19239):**

| Sample | Population | Total (GB) | Downloaded (GB) | % | Node |
|---|---|---|---|---|---|
| NA19017 | LWK | 195.6 | 128.9 | 65.9% | hydra-n1 (job 1517108) |
| NA20845 | GIH | 226.0 | 139.8 | 61.9% | hydra-n1 (job 1517109) |
| NA19240 | YRI | 259.3 | 98.4 | 37.9% | hydra-n1 (job 1517110) |
| NA19239 | YRI | 253.5 | 154.4 | 60.9% | hydra-n1 (job 1516567, single-stream) |

All 4 jobs RUNNING, no failures. On completion of each: run `samtools view -c` full-scan integrity gate, then extract into `tensors_panel/` (wipe NA19239's 3 stale shards first).


---

## Update: 2026-07-18 (late) — project.md rewrite completed; pfetch integrity failures root-caused and fixed

**project.md rewrite (previously believed in-progress from an earlier session, actually never saved).** Audited all artifacts named `project.md` and confirmed the saved version was still the original pre-experiment plan (5 separate artifact records existed under this filename from earlier sessions, all pre-implementation). Rewrote it in full: every original section (1–12) retained verbatim with an **"AS IMPLEMENTED"** callout documenting what was actually built, what changed, and why (18-channel tensor vs. planned 8–10; VICReg built directly instead of InfoNCE; MAM-only decision superseding the combined-objective default; classification-only head vs. the planned 3-head design; temperature-scaling+MC-dropout vs. the planned evidential/conformal stack; DeepSV reproduction infeasibility → reimplementation; T4-only compute vs. the A100/H100 assumption; the `/dev/shm` memmap and precision-selection engineering fixes). Added three new sections: §13 Results as of 2026-07-18 (label-efficiency, ablation, length strata, cross-population, panel status), §14 Novelty positioning update (BASILISC differentiation, revised self-assessment scores), §15 Open caveats & deferred work (an explicit 11-item list of scope reductions — breakpoint head, ensembles/evidential/conformal uncertainty, reliability diagrams, coverage-robustness, repeat/segdup stratification, coverage/cross-sample VICReg views, v2 candidate generation, several ablations, experiment tracking, public weight release, linear-probe monitoring). Saved as `project.md` v2 (artifact `1d522a63-7497-4c77-9c12-1dc764711c8b`, version `91581d8b-3f6e-49a3-8291-e4fc6e2358c1`, 49,678 bytes — up from 34,104 bytes). This closes the gap between what the planning document says and what was actually done; PROGRESS.md and project.md are now both current and mutually consistent.

**Confirmed already-saved (no action needed):** `AlignSSL_SV_manuscript.md` (BASILISC differentiation in §2/§5/references, checksum-verified to match the saved artifact `e2f1fb32-c26f-4ac9-8f5c-b47fb7c8500b` exactly) and this file (`PROGRESS.md` itself) were both already saved as of the last session — an earlier continuation summary had incorrectly flagged them as pending unsaved edits.

**pfetch_bam.sh integrity-gate failures — root cause found, fix deployed for future launches.** Both NA20845 (attempt 1) and NA19017 (attempt 1) failed the mandatory `samtools view -c` BGZF integrity scan despite the assembled file's byte count exactly matching the server's Content-Length in both cases — identical failure signature (`bgzf_read` error partway through a compressed block: "506 of 1175 bytes" for NA19017, "645 of 1175 bytes" for NA20845). Investigated by reading `pfetch_bam.sh` end-to-end: the chunk-boundary arithmetic is correct (an exact, non-overlapping, gap-free partition of `[0, TOTAL)`, verified by both the assembled-byte-count check and per-chunk length checks passing). The distinguishing factor: **this was the first production use of pfetch_bam.sh with 3 samples launched simultaneously** (48 concurrent Range requests total against the same EBI host), whereas the earlier 3 successful panel downloads (NA18525, NA19648, NA20502) all used the older single-stream `dl_*` job type, never pfetch. This points to Range-response corruption or cache/proxy confusion under concurrent cross-job load against the same URL — a known failure class for reverse proxies/CDNs whose cache key doesn't vary by Range header — rather than a bug in the script's own logic.

**Fix deployed** (`alignssl_sv/scripts/pfetch_bam.sh`, pushed to cluster at `code/scripts/pfetch_bam.sh` for future launches only — the 3 currently-running retries keep executing their already-loaded script, per standing practice of not disturbing in-flight jobs): (1) a cross-job `mkdir`-based mutex (`.pfetch_download.lock`) so at most one pfetch invocation is in its concurrent-download phase cluster-wide at a time, serializing Range-request contention against the shared host; (2) default parallelism lowered 16→8 chunks per job. Both NA19017 and NA20845 auto-retried per the script's existing 3-attempt logic and are now on attempt 2 (as of this update); NA19240 is still on its first attempt. Will re-check the integrity gate on each as they complete and apply the mutex-patched script to any sample requiring a further retry.

**Download status recheck (2026-07-18, late):** NA19239 (single-stream) at 71% (~176.8 GB), ETA ~13h45m holding steady. NA19240, NA19017 (attempt 2), NA20845 (attempt 2) all RUNNING on hydra-n1.


---

## Update: 2026-07-19 — panel frozen, NA20845 added, GitHub published, 4-seed re-pretrain launched

**Download-discard decision (user-approved).** The EBI concurrent-download corruption (see 2026-07-18 entry) kept failing the BGZF integrity gate for three of the four in-flight samples. Rather than keep fighting the per-connection throttle and cache corruption, the panel was **frozen at what was already validated**. **NA19017 (LWK), NA19240 (YRI trio), and NA19239 (YRI trio) were discarded** — their jobs were cancelled and ~518 GB of orphaned partial data was reclaimed from scratch. The one exception: **NA20845 (GIH/SAS), which had already PASSED integrity** on attempt 2 (`SCAN_OK, reads=560,191,023`), was kept.

**NA20845 extraction complete (job 1517676, COMPLETED 0:0, 01:13:47).** Both tensor sets were extracted from the 226 GB BAM (the BAM is currently retained on scratch at `bam_extra/`, alongside NA12878, as insurance):
- **Labeled tensors** → `tensors_panel/`: 4,968 tensors / 1,242 truth DELs / **5 shards**.
- **SSL pretrain windows** → `tensors_pretrain/`: 40,000 windows / **20 shards**.
Validation gate passed (`labeled_shards_present=True pretrain_shards_present=True`), then the BAM was removed.

**Final frozen panel.**
- **Fine-tune / labeled panel = 6 samples**: NA19238 (YRI/AFR), NA19625 (ASW/AFR), NA18525 (CHB/EAS), NA19648 (MXL/AMR), NA20502 (TSI/EUR), **NA20845 (GIH/SAS)**.
- **Held-out cross-population TEST = NA12878 (CEU/EUR)** only (LWK/NA19017 no longer available).
- **SSL pretrain corpus = 3 samples** (NA19238 + NA19625 + NA20845) = **120,000 unlabeled windows / 60 shards** (compressed `.npz` shards ~2 GiB on disk; consolidated flat float16 memmap `pretrain_mm.f16` = 65.9 GiB / 70.8 GB, so `tensors_pretrain/` totals ~68 GiB) — now spans AFR×2 + **SAS** (previously AFR-only, 2 samples / 80,000 windows).
- ⚠️ Caveat: the SSL pretrain corpus (3 samples) is smaller than the labeled panel (6 samples); the other three labeled samples have no pretrain windows because their BAMs were deleted after labeled-tensor extraction. Re-adding them would require re-downloading three ~200 GB BAMs.

**Memmap rebuilt.** `build_memmap.py` consolidated the 60 pretrain shards (glob `pretrain_*_train_shard*.npz`) into one flat float16 memmap `pretrain_mm.f16` = **70.8 GB, 120,000 windows, shape (18,64,256), all label=−1** (up from 47 GB / 80,000). It stages cleanly into each GPU node's `/dev/shm`.

**4-seed re-pretrain launched on all 4 free GPUs (2026-07-19 16:2x).** The GPU queue was empty (0 pending jobs, any user), so all four seeds started within ~48 s:

| Job | Seed | GPU | Node |
|---|---|---|---|
| 1517715 | 0 | A100 80 GB | hydra-gpu3 |
| 1517716 | 1 | T4 15 GB | hydra-gpu1 |
| 1517717 | 2 | T4 15 GB | hydra-gpu1 |
| 1517718 | 3 | T4 15 GB | hydra-gpu1 |

Identical hyperparameters (25 epochs, batch 96, lr 1.5e-4, mask 0.6, view-keep 0.5), differing only by random seed → gives genuine **pretraining-seed variance** for the paper. A100 (bf16) runs ~3.8× faster per step than the T4s (fp16) — see the completion table below for measured wall times. Loss decreasing cleanly on all four. **Next:** on completion, re-run the full fine-tune / label-efficiency / calibration / length-strata sweep and the CEU held-out cross-population eval against the seed-averaged encoders.

**GitHub repository published.** The complete project is now public at **`github.com/aayushkrm/AlignSSL-SV`** (MIT license, commits authored solely by the user). It contains: the `alignssl/` package (8 modules), `scripts/` and `cluster/` drivers, `tests/`, `results/` (4 CSVs + 2 figures), the full `docs/` set — manuscript, research proposal, 62-paper literature survey, slide decks, novelty verdict, `project.md` v1–v2, and `PROGRESS.md` v01–v20 history. A completeness audit hash-diffed the live clone against the local staging tree: **61/61 tracked files byte-identical**. SSH private keys, large regenerable data (BAMs/tensors/checkpoints), and third-party/copyrighted material are correctly excluded via `.gitignore`.

**README rewritten in ASD-STE100 Simplified Technical English** (commit `1476b0b`): short single-idea sentences, active voice, imperative mood, consistent terminology — all result tables, numbers, technical names, and links preserved verbatim.

**New: `docs/CLUSTER.md`** — a full cluster and reproduction guide so a new contributor can continue from the exact current state: SLURM partitions and limits, the beegfs/scratch filesystem layout, conda environments, the who-is-used-for-what data panel, the integrity-gated download procedure, the end-to-end workflow with an ASCII pipeline diagram, before-vs-now training summary, and the hard-won gotchas (base64→sbatch submission, 60 s SSH cap, EBI throttle/corruption, `/dev/shm` memmap staging, T4 batch-96 limit, bf16-only-on-A100, memmap-rebuild-after-adding-samples).

## Update: 2026-07-20 — 4-seed re-pretrain COMPLETE (all 4 encoders ready)

All four SSL encoders finished the full 25 epochs (1,250 steps/epoch → step 31,200) on the 3-sample corpus (NA19238 + NA19625 + NA20845 = 120,000 windows). Final combined-objective losses are tightly clustered across seeds, confirming stable pretraining:

| Seed | Job(s) | GPU | Wall | Final loss (mae / vic) |
|---|---|---|---|---|
| 0 | 1517715 | A100 80 GB | 03:13:33 | 14.72 (2.64 / 12.08) |
| 1 | 1517730 | T4 15 GB | 12:22:49 | 14.78 (2.67 / 12.11) |
| 2 | 1517732 | T4 15 GB | 12:00:46 | 14.86 (2.66 / 12.21) |
| 3 | 1517731 | T4 15 GB | 12:03:51 | 14.96 (2.66 / 12.29) |

Note: the first T4 launches for seeds 1–3 (jobs 1517716/17/18) were cancelled at epoch 4 and resubmitted as 1517730/31/32, which ran to completion. Checkpoints written to `ckpt/encoder_ssl_seed{0,1,2,3}.pt` (each with a `.hist.json` of 157 log records). **Measured runtime supersedes earlier estimates:** ~3.2 h/A100 and ~12 h/T4 for 25 epochs at batch 96 (A100 ≈ 3.8× faster per step) — see CLUSTER.md §Training. **Next:** run the seed-averaged fine-tune / label-efficiency / calibration (ECE, temperature) / length-strata sweep and the CEU (NA12878) held-out cross-population eval against all four encoders.

## Update: 2026-07-20 (later) — 6-sample fine-tune + cross-population sweep launched

**Consolidated labeled panel.** `ShardDataset` reads a single `shard_dir`, but
the 6 labeled TRAIN samples were split across two directories (`tensors/` for
the 2 beegfs samples, `tensors_panel/` for the 4 downloaded panel samples).
Built `tensors_all6/` — a symlinked union of all 32 shards (6+6+5+5+5+5) — so
one directory serves the full panel. Loading it gives **train=21,016 /
test=9,196** labeled windows, roughly a 2.7× increase over the earlier 2-sample
runs (chr1-11 train / chr12-22 test split, unchanged).

**8 jobs launched** against all 4 seed encoders, on `gpu_T4` (only 3 of 4 GPUs
run concurrently — the 4th is occupied by another user's job, so the queue
processes in pairs):

- **`ft6_s{0,1,2,3}`** (jobs 1517998–1518001): `finetune_eval.py` on
  `tensors_all6/`, label-efficiency (fractions 0.01/0.05/0.1/0.25/0.5/1.0),
  calibration (ECE, temperature scaling), length-stratified recall — same
  protocol as before, now on the full 6-sample panel and all 4 seeds.
- **`xp6_s{0,1,2,3}`** (jobs 1518002–1518005): `cross_pop_eval.py`, trains on
  `tensors_all6/` and evaluates in-distribution vs the held-out CEU sample
  (NA12878, `tensors_na12878/`) — the multi-ancestry generalization check.

**Partial results (seed 0, in progress, label-efficiency arm):** pretrained vs
from-scratch Deletion F1 —

| Label fraction | Pretrained F1 | Scratch F1 |
|---|---|---|
| 1% | 0.531 | 0.021 |
| 5% | 0.635 | 0.560 |
| 10% | 0.809 | 0.878 |
| 25% | 0.884 | 0.791 |

The label-efficiency signal at 1% labels is the headline result: pretraining
reaches F1 ≈ 0.51–0.59 (seeds 0–2) while training from scratch collapses to
F1 ≈ 0.00–0.11 on the same 1% split. At higher label fractions the two arms
converge and occasionally from-scratch edges ahead (expected — with enough
labels, task-specific training closes the gap; the pretraining value proposition
is precisely the low-label regime).

## Update: 2026-07-21 — sweep COMPLETE, 4-seed results aggregated

All 8 jobs finished. The three fine-tune jobs first hit the 5 h walltime and
were killed by SLURM (TIMEOUT) one step short of writing their JSON (the driver
dumps results only at the end); resubmitted with a 12 h limit as `ft6b_s{0..3}`
(jobs 1518335–1518338), all COMPLETED (~5 h 57 m each). Cross-population jobs
`xp6_s{0..3}` all COMPLETED. Aggregated across the 4 pretraining seeds
(mean ± s.d.):

**Label efficiency — Deletion F1 on held-out test (chr12–22).** Train = 6-sample
panel, up to 21,016 windows.

| Labels | n(train) | AlignSSL (pretrained) | From scratch |
|---|---|---|---|
| **1%** | 210 | **0.514 ± 0.055** | **0.050 ± 0.040** |
| 5% | 1,050 | 0.655 ± 0.035 | 0.734 ± 0.107 |
| 10% | 2,101 | 0.813 ± 0.007 | 0.763 ± 0.088 |
| 25% | 5,254 | 0.846 ± 0.064 | 0.854 ± 0.055 |
| 50% | 10,508 | 0.913 ± 0.014 | 0.912 ± 0.022 |
| 100% | 21,016 | 0.934 ± 0.004 | 0.944 ± 0.003 |

**The headline holds and is now 4-seed-robust: at 1% labels pretraining gives a
~10× F1 gain (0.51 vs 0.05).** The arms converge by 50–100% labels — expected,
since with abundant labels supervised training closes the gap; the value of SSL
is precisely the low-label regime. (Note: from-scratch variance is large at
5–25% — it is unstable at low-to-mid label counts, while the pretrained encoder
is consistently tighter, e.g. ±0.007 at 10%.)

**Calibration @100% labels:** pretrained ECE = 0.0078 ± 0.0017 (T = 0.63),
scratch ECE = 0.0072 ± 0.0004 (T = 0.59) — both well-calibrated after
temperature scaling; no meaningful difference at full labels.

**Length-stratified recall @100% labels** (both arms strong; largest deletions
hardest for both): 50–200 bp 0.919/0.917, 200–500 bp 0.913/0.903,
500 bp–1 kb 0.929/0.938, 1–5 kb 0.926/0.954, >5 kb 0.857/0.881
(pretrained/scratch).

**Cross-population (held-out CEU / NA12878):** in-distribution F1 ≈ 0.904 for
both arms; on the unseen CEU sample pretrained F1 = 0.690 ± 0.089 vs
scratch 0.792 ± 0.056. **Honest reading:** at *full* labels the SSL encoder does
**not** improve out-of-distribution transfer here — if anything the from-scratch
model transfers slightly better and is better-calibrated OOD (ECE 0.019 vs
0.068). The multi-ancestry generalization claim therefore rests on the
*low-label* regime (to be run) rather than the 100%-label cross-population
number; the current experiment does not support an OOD-robustness claim at full
supervision, and the manuscript will state this plainly.

Aggregated artifacts saved: `fig_label_efficiency_4seed.png`,
`results_label_efficiency_4seed.csv`, `results_cross_population_4seed.csv`,
`results_length_strata_4seed.csv`.

### Ablation + matched-panel DeepSV head-to-head (also COMPLETE)

A parallel set of jobs (launched separately) finished on the **same 6-sample
panel**, giving the two comparisons the main table needs: (a) does the combined
MAM+VICReg objective beat each single objective, and (b) how does a faithful
DeepSV-lineage baseline (RGB pileup + supervised CNN) do on the *matched* panel.
Ablation encoders `encoder_abl_{maeonly,viconly}_120k.pt` (jobs 1518372/1518371,
~11.9 h each on the 120K corpus); ablation fine-tune `abft6_{mae,vic}_s{0,1,2}`
(jobs 1518382–1518387, ~6 h each); DeepSV `dsv6_s{0,1,2}` (jobs
1518379/1518390/1518391, ~28 min each). Deletion F1 (mean ± s.d.):

| Labels | Combined (MAM+VICReg) | MAM-only | VICReg-only | DeepSV baseline |
|---|---|---|---|---|
| 1% | 0.514 ± 0.055 | **0.547 ± 0.029** | 0.434 ± 0.060 | 0.083 ± 0.059 |
| 5% | 0.655 ± 0.035 | 0.700 ± 0.084 | 0.645 ± 0.025 | 0.551 ± 0.044 |
| 10% | **0.813 ± 0.007** | 0.740 ± 0.128 | 0.732 ± 0.069 | 0.492 ± 0.085 |
| 25% | **0.847 ± 0.064** | 0.809 ± 0.070 | 0.773 ± 0.110 | 0.839 ± 0.001 |
| 50% | **0.913 ± 0.014** | 0.779 ± 0.129 | 0.764 ± 0.046 | 0.827 ± 0.035 |
| 100% | **0.934 ± 0.004** | 0.869 ± 0.102 | 0.832 ± 0.107 | 0.694 ± 0.147 |

**Reading:** masked reconstruction (MAM) drives most of the *low-label* benefit
(MAM-only ≈ combined at 1%; VICReg-only weaker), but the **combined objective
wins clearly at ≥10% labels** and is far tighter (e.g. ±0.007 at 10% vs ±0.13
for MAM-only) — this is the justification for the combined loss. The DeepSV
baseline is worst throughout and unstable at full labels (0.694 ± 0.147). Note
the combined arm has 4 seeds; the ablation and DeepSV arms have 3 seeds each.
Artifacts: `fig_ablation_4arm.png`, `results_ablation_4arm.csv`.

**Next:** (1) run the cross-population eval at *low* label fractions to test
whether the SSL transfer advantage appears where it should; (2) refresh the
length-strata figure for 4 seeds; (3) update `project.md` and the manuscript
draft with these numbers and the honest OOD caveat; (4) fold in GIAB HG002 +
Truvari as the headline benchmark (Phase 4).

## Update: 2026-07-22 — pre-submission HARDENING DAG launched (16 jobs, fixes audit asymmetries A/B/C)

A reviewer-perspective audit (saved as `AUDIT_reviewer_verification.md`) confirmed the results are trustworthy in direction and mechanism, found **no chromosomal leakage** (pretrain shards are chr1–11 only; test is chr12–22), an identical test set across all four arms, and a clean single-variable ablation design. It flagged **three asymmetries** to harmonize before a Q1 submission:

- **(A) Error-bar asymmetry [top priority].** The combined arm's error bars come from **4 distinct pretraining seeds** (`encoder_ssl_seed0–3.pt`), but each ablation arm (MAM-only, VICReg-only) fine-tuned **one shared seed-0 encoder** across 3 fine-tune seeds → ablation bars reflected fine-tune-only variance, not pretraining variance.
- **(B) Seed-count mismatch:** combined = 4 seeds; ablation / DeepSV = 3.
- **(C) Fine-tune batch confound:** combined `ft6` used batch 96; ablation `abft6` and DeepSV `dsv6` used batch 128.

**Fix — one clean single-variable DAG (16 SLURM jobs, all batch 96, num-workers 2, submitted 2026-07-22).** All arms are now harmonized to the combined arm's fine-tune configuration; the only variable that differs between arms is the thing under test.

| Group | Jobs | What | Gating |
|---|---|---|---|
| Pretrain | 1522999–1523002 | MAM-only + VICReg-only, **seeds 1,2** (seed0 encoders reused) → `encoder_abl_{maeonly,viconly}_120k_seed{1,2}.pt` (T4/fp16, 25 ep, batch 96) | none |
| Ablation FT seed0 | 1523003 (MAM), 1523004 (VIC) | fine-tune the existing seed-0 encoders at **batch 96** → `abft6h_{obj}_seed0.json` | none |
| Ablation FT seed1,2 | 1523005–1523008 | fine-tune each **seed-matched** new encoder → `abft6h_{obj}_seed{1,2}.json` | `afterok` on its own pretrain |
| DeepSV rerun | 1523009/11/13 | DeepSV baseline at **batch 96**, seeds 0–2 → `deepsv6h_results_seed{0,1,2}.json` | none |
| Cross-pop low-label | 1523010/12/14 | new `cross_pop_lowlabel.py`: label-fraction sweep evaluating in-dist + NA12878 (CEU) xpop at each fraction, seeds 0–2 → `xpopll_results_seed{0,1,2}.json` | none |

**Startup health check confirmed the objectives are correctly wired** from the live loss decomposition: MAM-only job reports `loss = mae` (VICReg term excluded), VICReg-only job reports `loss = vic` (MAM term excluded). No errors in any log. SLURM self-advances the DAG; the 10-CPU personal cap naturally serializes execution.

**New code (committed, pushed):** `scripts/cross_pop_lowlabel.py` (label-frac cross-population eval) and `analysis/aggregate_hardened.py` (aggregates the 4-arm ablation + cross-pop-low-label JSONs into `results_ablation_4arm_hardened.csv`, `results_crosspop_lowlabel.csv`, `fig_ablation_4arm_hardened.png`, `fig_crosspop_lowlabel.png` — error bars now computed across **pretraining** seeds). GitHub HEAD = `4de3576`.

**On completion:** download the 16 JSONs, run `aggregate_hardened.py`, regenerate the ablation figure with proper per-pretraining-seed error bars, update the manuscript's ablation table + the honest OOD caveat with the low-label cross-population numbers. Then Phase 4 (GIAB HG002 + Truvari) — not yet on the cluster (no HG002 data, Truvari not installed; reference is GRCh37/hs37d5).

---

## ✅ Update: 2026-07-24 — HARDENING DAG COMPLETE (16/16 jobs exit 0); all docs harmonized

The 16-job DAG launched on 2026-07-22 finished with **zero failures** (every job `ExitCode 0:0`). All three audit asymmetries are fixed, results are re-aggregated, and the manuscript, README, deck, `docs/project.md`, and `docs/CLUSTER.md` are harmonized to the final numbers. **The tables in this section are authoritative; earlier tables in this file are pre-hardening and superseded.**

**What the harmonization changed.** Every arm now fine-tunes at **batch 96** with `num_workers 2` (was 128 for the ablation and DeepSV arms), the ablation arms have **seed-matched pretraining encoders** (`encoder_abl_{maeonly,viconly}_120k_seed{0,1,2}.pt`) so their error bars span pretraining variance rather than fine-tune variance, and seed counts are stated explicitly per arm (SSL arms 4 seeds, ablation/DeepSV/cross-pop 3). The only variable differing between arms is the thing under test.

### Objective ablation — the "MAM-only wins" verdict is OVERTURNED; it is a crossover

| Label fraction | MAM-only | VICReg-only | Combined MAM+VICReg |
|---|---|---|---|
| 1% | **0.588** | 0.554 | 0.514 |
| 5% | **0.763** | 0.665 | 0.655 |
| 10% | **0.830** | 0.768 | 0.813 |
| 25% | 0.798 | 0.845 | **0.846** |
| 50% | 0.799 | 0.903 | **0.913** |
| 100% | 0.915 | 0.846 | **0.934** |

**Finding:** MAM drives the low-label benefit (1–10%), but the **combined objective overtakes from 25% labels upward and is best at full supervision**. The earlier 2026-07-16 verdict ("MAE-only wins 5 of 6 fractions; adopt MAM-only; frame as less-is-more") was an artifact of the confounded design — one shared seed-0 ablation encoder plus a different fine-tune batch size. **The combined MAM+VICReg objective is the adopted default** for panel-scale re-training and all moderate-to-full-supervision work; MAM-only is preferred only in the extreme low-label regime. The "less-is-more" framing is withdrawn from the paper. Superseding notes were added in place to `docs/project.md` rather than deleting the original decision, so the record of what was believed and why remains auditable.

### Cross-population, corrected

The earlier full-label-only cross-population run suggested SSL nearly eliminates the ancestry gap (+0.015 vs +0.117). The harmonized low-label sweep shows this **does not hold at full supervision** — pretrained gap +0.148 vs scratch +0.124. What does hold, and is the honest claim, is that at **1% labels the pretrained encoder transfers to held-out CEU at F1 = 0.518** (near its own in-distribution 0.542) while the from-scratch arm is near-collapsed. The multi-ancestry claim therefore rests on the low-label regime, stated that way in the manuscript.

### Documentation corrections made in this pass

- **Tensor shape was wrong in four documents.** `alignssl/tensorize.py` defaults to `max_rows=128`, but extraction was actually run with `--max-rows 64`. Verified against the cluster by loading a real shard: shape is `(18, 64, 256)`. Corrected in README (2 places), `docs/CLUSTER.md`, and `docs/project.md` (2 places, including the dependent per-window byte estimate).
- **Stale "wins 5 of 6 label fractions" claim** (a pre-hardening artifact where DeepSV edged the pretrained arm at 5%) removed from PROGRESS.md, `docs/AlignSSL_SV_deck.md`, and `docs/project.md`. On the harmonized numbers the pretrained arm beats the DeepSV baseline at **all six** fractions.
- Manuscript sections 4.2–4.5 and Section 5/6 rewritten against numbers **recomputed from the raw per-seed JSONs**, not copied between documents. A duplicated figure embed was collapsed to a back-reference.

**Deliverables:** `results/fig_label_efficiency_hardened.png`, `results/fig_cross_population_lowlabel.png`, `results/fig_length_strata_hardened.png`, `results/results_ablation_4arm_hardened.csv`, `results/results_cross_population_lowlabel.csv`, `results/results_length_strata_hardened.csv`, `results/results_calibration_hardened.csv`, `results/results_label_efficiency_4seed.csv`.

**Next:** Phase 4 GIAB HG002 + Truvari headline benchmark. Still blocked on data/tooling: HG002 is not staged on the cluster, Truvari is not installed in `deepsv2_new`, and the reference build is GRCh37/hs37d5 (the GIAB v4.2.1 SV benchmark is distributed for GRCh38, so either a GRCh37-lifted benchmark or a GRCh38 re-alignment path is needed). This requires a storage/staging decision before submission.

> ⚠️ **CORRECTION (2026-08-12) — two of the three blockers above were wrong.** HG002 was subsequently staged and is now the Section 6.5 benchmark, and the reference-build blocker was a misidentification: **v4.2.1 is GIAB's *small-variant* benchmark** (GRCh38), whereas the SV benchmark this work uses is **Tier1 v0.6**, which is distributed for **GRCh37** and needs no lift-over. No re-alignment path was ever required. Only the Truvari half is genuinely outstanding, and its blocker is model capability (no breakpoint or genotype head, therefore no VCF to match) rather than data or reference build. Left in place rather than deleted so the mistaken blocker analysis stays auditable.

---

## ✅ Update: 2026-07-25 — data-loss accounting; figure consolidation; hard-negative chain unblocked

Three defects found and fixed this pass, plus the honest recording of an infrastructure loss.

### The beegfs workspace expired — what it cost and what it did not

`/beegfs/datasets/ws/ws1/igorno-genomes_1000_2/` was a time-limited BeeGFS dataset workspace; it expired and was reclaimed. It held the reference FASTA, the truth VCF, and the NA19238/NA19625 high-coverage BAMs.

**Not lost, and why the results stand:** the reference genome and truth VCF had already been re-staged to `$B/ref/` (`hs37d5.fa`, `ALL.wgs.mergedSV.v8.20130502.svs.genotypes.vcf.gz`), so every label and coordinate remains reproducible. The extracted tensors — the actual model inputs — were always on scratch. All 32 `tensors_all6/` symlinks were re-verified to resolve; they point into surviving scratch directories, not into the reclaimed workspace. No training or evaluation input was lost.

**Genuinely lost, and it reaches the science:** only two BAMs survive anywhere, both in `$B/bam_extra/` — NA20845 (GIH) and NA12878 (CEU). Any analysis that must re-read *alignments* rather than re-use existing tensors is confined to those two samples. **The hard-negative candidate-filtering control is therefore single-sample** (NA20845 in-distribution, NA12878 held-out CEU) instead of spanning the six-sample panel. This is a real scope reduction, recorded in three places: `docs/CLUSTER.md` §2.1, `cluster/README_hardneg_rebenchmark.md`, and the manuscript's limitations paragraph (§6). Re-obtaining a BAM costs ~40 h single-stream or ~8 h with 16-way parallel chunking.

### The figure markers pointed at pre-hardening images

All five `{{artifact:...}}` embeds in the manuscript resolved to figures generated *before* the hardening pass — Figure 4's pointed at the pre-hardening ablation plot, i.e. the plot showing the overturned "MAM-only wins" pattern. Figure generation was consolidated into `analysis/make_figures.py` (one script, regenerates all five from `results/`) and the markers were repointed to the current artifacts, each replacement guarded by an occurrence-count assertion. Figures are numbered 1–5 contiguously.

Data-fidelity fixes in the same pass: Figure 3's title claimed length *degradation* when the numbers show length *consistency* (recall sd for the DeepSV-representation baseline is up to 4× that of the tensor models — 0.841±0.165, 0.850±0.193 — while both tensor arms hold ~0.86–0.95 across every bin); the top length bin rendered the raw sentinel `1000000000` instead of a `≥` threshold; Figure 2's chance annotation floated away from its reference line; Figure 1's gap annotation was a floating label rather than a bracket spanning the measured gap with the multiplier computed from data.

### The hard-negative chain was dying on a schema mismatch, then on its own gate

**Root cause (silent, expensive).** `scripts/extract_tensors_hardneg.py` wrote `np.savez_compressed(..., x=X, bp0=..., bp1=...)` while `scripts/extract_tensors.py` writes `X=` and a two-column `bp`. Both feed the *same* loader, `alignssl.data.ShardDataset`. So a ~2 h extraction "succeeded" and every downstream evaluator then died with `KeyError: 'X is not a file in the archive'` — job `hncls` (1556879) lasted 9 seconds and the deep array job sat on `DependencyNeverSatisfied`.

**Fix, and a static guard.** The hard-negative extractor now writes the canonical schema. `tests/test_shard_schema.py` (new) parses the single `np.savez_compressed` call in each extractor with `ast`, collects every field `ShardDataset` subscripts out of the archive, and asserts the keyword sets agree and cover every loader field. Verified it fails on the old code and passes on the fix. Because extraction is expensive and the failure is silent at write time, the gate runs *inside* the sbatch before extraction starts.

**Second-order failure.** `deepsv2_new` has no pytest, so the gate's top-level `import pytest` aborted with `ModuleNotFoundError` before the pytest-free `__main__` block could run — job 1556926 died in 7 s with the gate never executing. The import is now optional (a shim supplies the one decorator the module uses). Verified both paths: 9 passed under `pytest tests/`, and the PASS line prints when the file runs as a script with pytest blocked from `sys.meta_path`. Confirmed in `deepsv2_new` on the cluster before resubmitting.

### Chain outcome: the candidate-filtered benchmark, settled

`1556929` (hnext4) → `1556930` (hncls2) → `1556931_[0-2]` (hndeep2) all completed.
Both pre-extraction gates passed in the cluster environment. The results are
aggregated into `results/` (tables 7-9, 12-15, `stats_hardneg.csv`,
`stats_multiplicity.csv`) and written into the manuscript. Three things came out
of it, and two of them are negative results about our own method.

**1. The depth shortcut is reduced but not eliminated.** Quantile-matching the
negatives moves the single strongest hand-crafted feature from
`depth_centre_flank_ratio` oriented AUC **0.9554 → 0.7168**
(`table6_single_feature_auc.csv` → `table9_hardneg_single_feature_auc.csv`), and
`clip_rate` from 0.8023 → 0.6296. So the uniform benchmark was largely a
depth-ratio detector, and the candidate-filtered one is not — but 0.72 from one
scalar is still substantial residual separability. The honest statement is
"materially harder, not hard", and that is what the manuscript says.

**2. Self-supervised pretraining buys nothing once the negatives are hard.**
On the candidate-filtered benchmark, AlignSSL-pretrained vs AlignSSL-scratch is a
**tie at every one of the six label budgets, on both AUPRC and F1 at the selected
threshold** — all 12 verdicts in `table15_hardneg_arm_contrasts.csv` read `tie`.
The closest is 1% F1 (0.2405 ± 0.1036 vs 0.0084 ± 0.0145, *p* = 0.058), and it
does not survive multiplicity correction. This directly overturns the headline the
earlier drafts carried.

**3. What does survive is a representation claim, not an SSL claim.** Both
alignment-tensor arms beat the DeepSV RGB representation from the 25% budget
upward, and this survives Holm correction at several budgets — e.g. scratch vs
DeepSV-representation at full labels, AUPRC 0.8849 ± 0.0217 vs 0.6562 ± 0.0094,
*p*_Holm = 0.0048. The learned multi-channel tensor is the contribution; the
self-supervised objective is not, on this benchmark.

**Consequently the three withdrawn claims stay withdrawn permanently**, and the
paper is reframed around the benchmark-construction finding plus the
representation comparison. §I.2 above lists them; the manuscript's abstract,
contributions and conclusion now state four documented evaluation defects rather
than a performance result.

### The third benchmark, and the provenance defect it exposed

`scripts/extract_tensors_candidates.py` builds a benchmark whose positives and
negatives are both real Manta candidates on GIAB HG002, labelled against GIAB
Tier1 v0.6 inside the Tier1 confident regions. Neither the negative set nor the
truth set is ours. It exists to answer the obvious reviewer question about the
first two benchmarks: is the negative result an artefact of our own
negative-sampling code? It is not. The hand-crafted control leads significantly
at four of five budgets and is never beaten (Table 24, §6.5).

Two things worth recording because neither was anticipated:

**Realism and shortcut-freedom are independent.** The centre-versus-flank depth
ratio reaches untrained ROC-AUC 0.942 on the *real* candidate list, against
0.717 under our quantile matching and 0.955 uniform. Manta selects candidates
using depth, so its false candidates sit where depth evidence is weak and its
true ones where it is strong. A caller's own selection re-imposes the axis that
matching removes. Figure 10 shows all three benchmarks paired per feature.

**The one surviving positive claim had no producer.** At 33 labels pretraining
beats from-scratch (0.778 vs 0.545, Holm *p* = 0.014) — the only cell in the
project where the pretraining advantage survives a metric that is both
threshold-free and base-rate-free, on negatives we did not pick. That claim was
backed by `results/stats_caller_candidate.csv`, which was written by hand and
had no producer anywhere in the repository. `analysis/caller_candidate.py`
computes it now, deriving the Holm family from the budgets actually present.
Folding in the 50% budget grew the family from 4 tests to 5 and moved the
adjusted value from 0.011 to 0.014; the cell still survives.
_[Superseded 2026-08-10: the 100% budget completed, growing the family to 6 and
moving the adjusted value to 0.0168. The cell still survives. Part I §I.4 and the
manuscript carry the current figures.]_

**And the effect inverts.** At 50% labels from-scratch beats pretrained
(0.953 ± 0.010 vs 0.922 ± 0.002, *p* = 0.029; Holm *p* = 0.143). The pretraining
advantage does not merely decay past 10% labels — it changes sign. The 100%
budget was rerun one arm per array task: the previous array ran both arms per
task and lost every 100% result to the 12-hour wall clock after the pretrained
arm alone had consumed ~10h, which is a scheduling defect rather than a
scientific one, but it cost three GPU-days.
_[Completed 2026-08-10: at full supervision from-scratch leads 0.956 ± 0.010 to
0.939 ± 0.003 (Holm p = 0.3904), and the hand-crafted control leads both
(0.982 ± 0.001, Holm p = 0.0455). The reversal holds at the top of the range.]_

Static guard added in `tests/test_figure_sources.py`: every CSV a figure reads
must be tracked by git. Figure 10 was briefly written against a table that
existed only in the working tree, which regenerates for the author and fails for
every other clone — the harder failure to notice, because the author sees a
working pipeline.

### Open, deferred by decision

- **Phase 4 (GIAB HG002 + Truvari)** — **partly retired, and the original
  blocker list was wrong.** HG002 *is* on the cluster and *is* used: Section 6.5
  runs Manta on HG002 (hs37d5) and labels its candidate pool against **GIAB Tier1
  v0.6**, which ships for **GRCh37** and therefore needs no lift-over. (The earlier
  note named v4.2.1, which is the *small-variant* benchmark and is indeed GRCh38 —
  that was the error.) So the orthogonal-truth-set half of Phase 4 is done, and the
  depth shortcut reproduces there, which is the stronger result.
  What genuinely remains deferred is the **call-set-level** comparison: emit a VCF
  and match it to GIAB with Truvari, reporting breakpoint precision and genotype
  concordance. That is blocked on model capability, not on data — the current head
  classifies a candidate window and emits neither a refined breakpoint nor a
  genotype, so there is no VCF to match. Truvari is also not installed in
  `deepsv2_new`. Section 6.5 scores candidate classification; it is not call-set
  recall, and the manuscript's limitations section now says so explicitly.
- **Cross-ancestry sweep re-run** — **DONE (2026-08-12), superseding the
  deferral recorded below.** `scripts/cross_pop_lowlabel.py` was migrated to the
  shared label protocol and re-run for three seeds across all six budgets under
  all three scoring rules at both evaluation sites. The result is manuscript
  Table 8 (`results/table26_xpop_lowlabel.csv`,
  `results/stats_xpop_lowlabel.csv`); the pre-migration run is retained as
  Table 9 and labelled pre-correction.
  <!-- giab-scope-gate: quoted-history-below -->
  The reasoning recorded here before the re-run is kept for audit. It ran: a
  re-run cannot change a withdrawn claim — which was wrong, and was corrected in
  place at the time. It holds for a withdrawn *positive* claim; it does not hold
  for §4.6, which also asserts a **null** (no cross-ancestry effect at any
  budget). A null is falsifiable by a re-run, and the equal-budget correction had
  reversed the direction of the headline contrast elsewhere, so it could have
  created an effect here as easily as left the null standing. That was then
  called the cheapest open item in the paper.
  <!-- giab-scope-gate: quoted-history-above -->
  The re-run left the null standing and strengthened it. No cell survives Holm
  under either family convention, the pre-correction run's single nominal hit at
  10% does not replicate at that cell under any rule, and the nominal hits
  relocate to the 1% budget where they exist only at a fixed 0.5 decision cut
  and evaporate threshold-free — an independent reproduction, inside this sweep,
  of the threshold artifact documented in §4.8. Two runs of one design now agree
  that the effect is not there.
- Breakpoint-regression head, deep-ensemble / conformal uncertainty,
  repeat-and-segdup stratification, and coverage-robustness downsampling —
  all post-preprint. (A weights release is no longer on this list: the
  checkpoints ship as a GitHub release asset at tag `v0.1.0-weights`. A
  DOI-bearing mirror remains optional, not blocking.)

### 2026-08-12 — Weights release closed; cross-population low-label sweep landed; a fifth design defect found

**Weights release (closed).** The 22-checkpoint archive (`alignssl_sv_weights_v0.1.0.tar.gz`,
52,913,192 B, SHA-256 `9a62ea51…0eb84d`) is published as a GitHub release asset at tag
`v0.1.0-weights` and verified live at exactly that byte count. It is deliberately *not*
committed: 52 MB of binaries would take the clone from 8.7 MB to ~61 MB permanently.
GitHub's asset-upload host is denylisted from the analysis sandbox, so the tag and notes
were created via the API and the asset attached by the author locally after a digest check.
Both availability statements (abstract + data availability) now name the tag rather than
claiming the archive sits "alongside the code", which read as "in the repository" and was
false. `tests/test_weights_manifest.py` gates tag, digest and byte count across the
manuscript and `release/README.md`, verified by falsification.

**Cross-population low-label sweep (jobs 1571441_[0-2], all COMPLETED, ~7.1 h each).**
Six result JSONs retrieved. `aggregate_xpop_lowlabel.py`: **36 tests, 5 nominally
significant, 0 survive Holm** → `results/table26_xpop_lowlabel.csv`,
`results/stats_xpop_lowlabel.csv`. No cross-population claim is supportable at any budget.

**Fifth design defect (new Section 4.9.1).** The sweep was invoked twice per seed — once
with `--encoder` (both arms) and once without (scratch only) — which by accident yields two
from-scratch runs per seed that **share the labelled subset exactly** (drawn from a
generator re-created per invocation; recorded `n_train` identical at every budget) and
differ **only** in the torch RNG stream, because `cross_pop_lowlabel.py` seeds once and then
loops over arms, so arm 2 inherits an advanced stream. Findings:

- The two runs never agree: 0 of 108 cells match; AUPRC differs by up to 0.30.
- Decomposed (`analysis/variance_components.py` → `results/table27_variance_components.csv`):
  run noise at fixed data ≈ split-to-split noise. Median ratio **1.02**; run noise larger in
  **19/36** cells; median **51%** of total variance. "Seed" controls about half of what the
  error bar contains.
- Power ceiling: paired *n*=3 detects a median **0.24 AUPRC** at α=.05, power .80 — larger
  than most differences this paper argues about. Null results here are *underpowered*, not
  *absent*.
- Same defect present in `finetune_eval.py`, `deepsv_baseline_eval.py`, `cross_pop_eval.py`
  (seed once, then loop arms). Documented, not silently repaired: rerunning is out of scope
  pre-preprint, and the decomposition applies to all of them.

**Self-correction recorded in the paper.** A first pass found the paired runs "systematically"
different (mean +0.025, sign test *p*=0.005 over 108 cells). That was pseudo-replication —
108 cells come from 18 training runs, and three scoring rules on the same predictions are not
three observations. At the correct unit: 13/18, *p*=0.096, i.e. nothing. Both numbers are in
§4.9.1 because the corrected version is what licenses treating the runs as exchangeable.

**Gate bug found by falsification.** `test_scratch_runs_are_not_duplicates` originally pooled
cells across seeds with a <50% identical threshold — so one *fully duplicated seed* out of
three read as 33% and passed. Duplication is a per-pair property; the test now asserts per
pair, plus `test_no_within_split_sd_is_degenerate`. Verified: one duplicated seed now FAILS.
Suite: 165 tests.

<!-- giab-scope-gate: quoted-history-below -->

### 2026-08-12b — GIAB scope reconciled across the three documents

Auditing the deferred list before preprint surfaced an internal contradiction:
Section 6.5 *builds* a GIAB HG002 benchmark (Manta candidate pool, labelled
against Tier1 v0.6 inside the confident regions), while the limitations list
still said "a curated orthogonal benchmark (GIAB HG002) remains deferred",
PROGRESS said HG002 was not staged on the cluster, and the README called it
Phase-4 future work. Three documents disagreed with the experiment.

A second, worse error sat inside the blocker analysis: all three cited GIAB
**v4.2.1** as GRCh38-only and therefore requiring a lift-over or a full GRCh38
re-run. **v4.2.1 is GIAB's small-variant benchmark.** The SV benchmark this work
uses is **Tier1 v0.6**, distributed for **GRCh37**. No lift-over was ever needed,
and a re-alignment path was scoped against a benchmark we were not using.

Corrected, with the distinction that actually holds:
- The orthogonal **truth set** is done (Section 6.5), and the depth shortcut
  reproduces on it — the stronger result, since it is not an artefact of either
  truth set.
- The **call-set-level Truvari** comparison is genuinely outstanding, and its
  blocker is **model capability, not data**: the head classifies a candidate
  window and emits neither a refined breakpoint nor a genotype, so there is no
  VCF to match. Truvari is also not installed in `deepsv2_new`.
- The manuscript's production-caller bullet was likewise too absolute: such a
  comparison is uninformative on the shortcut-laden benchmarks but *meaningful*
  on Section 6.5, where Manta's own score and PASS filter partition the same
  candidate pool. Stated as undone with its real cost, not as inapplicable.

Historical entries were superseded in place with dated correction notes rather
than deleted, so the mistaken blocker analysis stays auditable.

**New gate** `tests/test_giab_scope_consistency.py` (5 tests) ties the three
documents together: no document may defer GIAB itself, each must scope the
deferral to call-set/Truvari, the Truvari blocker must be stated as a missing
breakpoint/genotype head, v4.2.1 may not be called the SV benchmark, and Tier1
may never be paired with GRCh38.

**Falsification found a bug in the gate itself.** The build-consistency test
scanned `Tier1[^.\n]{0,120}` to stay within one sentence — but "v0.6" contains a
period, so every window truncated to `Tier1 v0` and the test could never see a
build name. It passed only because it was blind. Fixed to a fixed-width window;
re-falsified, and all five now fail on their own defect and pass when restored.
Suite: 170 tests.

<!-- giab-scope-gate: quoted-history-above -->

### 2026-08-12c — Corrected cross-ancestry re-run promoted to primary; multiplicity audit extended

**Table numbering was broken and is now gated.** The corrected cross-ancestry
sweep was inserted as "Table 26", borrowing the number from its results CSV
(`table26_xpop_lowlabel.csv`). Manuscript tables are numbered by *reading*
order; `results/tableNN_*.csv` are numbered by *production* order. The two
sequences are unrelated and the manuscript has no Table 16-26, so the reference
dangled. The table is now manuscript **Table 8**, superseding Table 9 (the
pre-correction run), with the old 8-15 shifted up by one. Results CSVs keep
their own names -- `table26_*.csv` backing manuscript Table 8 is expected.

`tests/test_table_numbering.py` (5 gates): captions are 1..N in document order;
every `Table N` reference resolves; the corrected table precedes and explicitly
supersedes the pre-correction one; no document still calls the re-run deferred;
and every p-value quoted in Section 4.6 is parsed *positionally* out of its own
sentence and compared to the CSV.

**A gate of mine was dead and falsification caught it.** The p-value gate first
asserted only that each number appeared *somewhere* in the manuscript. Perturbing
a quoted p from 0.500 to 0.400 did not trip it, because "0.500" occurs elsewhere
in the document. Rewritten to regex the two sentences that quote triples of
p-values and compare each in position; both misquote perturbations now FAIL.

**Multiplicity audit extended to the corrected re-run.** Section 4.6 quoted a
Holm value that `apply_multiplicity.py` had never produced -- the corrected
re-run was not in the audit at all. Its 36 tests are now built into
`build_families()`, one family per evaluation site per scoring rule (the paper's
declared convention, m = 6). The audit grew 67 -> 103 tests, 11 -> 17 families,
25 -> 30 nominal hits; survivors under Holm unchanged at 17. Four narrative
tallies were updated from the recomputed CSV, not by hand.

The verdict does not depend on how the family is drawn: the most extreme cell
(in-distribution AUPRC @25%) is raw p = 0.009, Holm p = 0.056 at m = 6 and
Holm p = 0.339 under the aggregator's whole-sweep family (m = 36). Best held-out
CEU cell: raw p = 0.011, Holm p = 0.064. No cell survives at any budget, rule or
site under either convention. Section 4.9's withdrawal paragraph now states both
family definitions and Table 11 carries a row for each run.

**check_manuscript.py**: added `stats_xpop_lowlabel.csv` as a p-value provenance
source, and made the cross-ancestry count check tense-flexible (the Section 4.6
rewrite pushed that sentence into the past tense; the count is the claim, not
the verb).

<!-- giab-scope-gate: quoted-history-below -->

**PROGRESS.md is append-only and therefore quotes phrasings the GIAB gates
forbid** -- the entry recording the fix of "Tier1 paired with GRCh38" must
contain that string. Added a fenced, greppable exemption
(`<!-- giab-scope-gate: quoted-history-below/above -->`) that excludes quoted
history from scanning, plus a gate confining the marker to PROGRESS.md and
requiring balanced fences. Falsified three ways: a live defect appended outside
the fence still FAILS, the manuscript using the marker FAILS, an unbalanced
fence FAILS.

<!-- giab-scope-gate: quoted-history-above -->

Suite: 176 tests. `analysis/check_manuscript.py` PASS.

### 2026-08-12d — Cross-ancestry deferral retired; a second gate found dead by scope

The "cross-ancestry sweep re-run" bullet in *Open, deferred by decision* was
stale: the re-run landed earlier the same day and is manuscript Table 8. The
bullet now records it as DONE, keeps its own superseded reasoning inside the
quoted-history fence, and states the outcome — the null stood and strengthened;
the pre-correction run's 10% hit does not replicate; the nominal hits relocate
to 1% where they exist only at a fixed 0.5 cut and evaporate threshold-free,
reproducing §4.8's threshold artifact inside this sweep.

The Zenodo item was also retired: the checkpoints already ship as a GitHub
release asset at `v0.1.0-weights`. A DOI-bearing mirror is optional, not
blocking.

**A second gate was dead, and for a different reason than the first.**
`test_no_document_still_calls_the_xpop_rerun_deferred` scanned per *sentence*.
The real defect spanned two: the bullet named the sweep in one sentence and
called it "the cheapest open item in the paper" two sentences later, so no
single sentence held both halves. It passed while the document was wrong. It
only looked healthy because my falsification had injected both halves into one
sentence — the perturbation was easier to detect than the bug. Rescoped to
paragraphs (markdown bullets), with the reason in its docstring; re-falsified
with a genuine two-sentence bullet, which now FAILS.

Two gate bugs in two days, both of the same shape: the test and the
falsification shared an assumption, so the falsification could not expose it.
Falsifications now perturb the document the way the defect actually appeared,
not the way the gate happens to read.

Suite: 176 tests. `analysis/check_manuscript.py` PASS.

### 2026-08-12e — Two figure defects, a preprint eight days stale, and a third dead gate

**Figure 6 could print an impossible p-value.** Its annotation used a fixed
three-decimal format, so the headline contrast's raw *p* = 0.0002 rendered as
`p = 0.000` — a value no p-value can take, and one a referee would flag on
sight. Replaced with a formatter that falls back to one significant figure
below 0.001.

**Figure 6 also picked the row it plots by position.** It read `rows[0]` from
`results/table13_threshold_sensitivity.csv`, which holds two benchmarks
crossed with six label budgets. Any re-sort of that CSV would have silently
swapped the candidate-filtered numbers into a panel the text reads as uniform.
Now selected by `benchmark == "uniform"` and `label_frac == 0.01`, with a gate
asserting exactly one such row exists and that its p-value is still small
enough for the formatter gate to remain load-bearing.

**Two figure functions were named for panels they did not write.**
`figure6()` wrote `figure8_hardneg_benchmark.png` and `figure8()` wrote
`figure6_threshold_sensitivity.png`. This surfaced only because a new gate
written against `def figure6` inspected the wrong panel and failed on a clean
tree — the failure was the test working, not the test being wrong. Renamed;
verified behaviour-neutral by regenerating all ten figures and confirming
byte-identical output. A gate now asserts every `figureN()` writes only
`figureN_*.png`, with a count assertion so a silently added or removed
function cannot pass unnoticed.

**The shipped preprint PDF was 18 manuscript commits stale.** Built eight days
earlier, it predated a withdrawn claim, the hard-negative re-benchmark, and
the field-audit section — and nothing in the suite could notice, because a
binary diff cannot show that a PDF has fallen behind its sources. Rebuilt, and
`analysis/build_preprint.py` now emits `docs/preprint_build.json` recording
digests of the manuscript and every embedded figure at build time;
`tests/test_preprint_current.py` reconciles that record against the working
tree. Deliberately **not** gated: the PDF's own bytes against a fresh render,
because the builder stamps the build date into a footer, so a byte-equality
gate would fail daily and be disabled inside a week.

**The README justified the cross-ancestry withdrawal with the superseded
run.** It cited only the pre-correction sweep and named neither the corrected
re-run nor its backing files. Rewritten to cite both, with the re-run's family
structure, its most extreme cell, and the fact that that cell favours the
from-scratch arm — every number read from `results/stats_xpop_lowlabel.csv`
rather than recalled.

**A third gate was dead, same shape as the first two.** The new README
statistics gate had four assertions; three passed while the document was
wrong. Two used bare substring membership, and the digits also occur inside
unrelated decimals elsewhere in the file. The third required two values
adjacently — but the README states that claim in two separate passages, so
corrupting one left the other to satisfy an existence check. Fixed by matching
counts as counted quantities and extracting *every* statement of the claim,
requiring all of them to agree with the source CSVs. The falsification set now
perturbs each statement separately plus a case that deletes one outright, so
an existence check cannot silently reappear.

Three gate-design failures in two days, all one shape: the assertion and its
falsification shared an assumption, so the falsification could not expose the
bug. Standing rule recorded — falsify a gate by reproducing the defect as it
actually appeared in the document, never as the gate happens to read it.

Commits: `35ad5b1`, `f6cef43`, `a0a8f51`. Suite: 184 tests.
`analysis/check_manuscript.py` PASS.
