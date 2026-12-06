# HG002 Manta real-data control-selection protocol

**Status (2026-12-06): draft under revision; do not use for selection or a
headroom decision.** An independent review found unresolved issues in the
control design and allocation described below. Controls have not been
selected. The current
workspace contains no frozen 10-positive/10-reference manifest. This document
defines how to select one before a real-data Manta run. It does not report a
Manta result.

## Decision and scope

Select controls for a bounded HG002 short-read Manta 1.6.0 diagnostic. Use the
generation-pinned, PCR-free NovaSeq 2×151 FASTQs and the fixed CMRG territory
used by the current headroom design. The controls check the real input and
caller path. They do not estimate general sensitivity or precision.

Call a positive a **benchmark-positive deletion**. CMRG v1.00 and GIAB v5.0q
are both HG002 resources and can share evidence. Their agreement supports a
benchmark label; it is not independent biological confirmation. Call a
negative an **SV-reference interval** only when an orthogonal,
sample-matched, SV-capable witness covers it. An absent VCF row is not that
witness. An assembly may be orthogonal to the short-read run and still share
upstream evidence with a benchmark release.

HG002 truth and parts of its target-gene frame were exposed before this
protocol. This is development evidence, not a held-out test. Do not use the
20 controls to tune Manta, tune a detector, or claim independent replication.
Retain eligible positive-control groups in the primary headroom bounds and
report their contribution separately. Removing them could create a false
stop. A control-excluded analysis has a different, restricted estimand and
cannot support the original full-territory stop claim.

## Independent review: revisions required

A separate reviewer was requested as `gpt-6.1-terra` with high effort; backend
routing is not independently attested. Before this draft governs selection:

- Define and verify junction-read support and mappability for the original
  high-confidence positives, and match or stratify reference controls by
  repeat or segmental-duplication context. Do not generalize a deliberately
  easy control set's pass rate to all eligible deletions.
- Specify diploid reference evidence for every 50–2,000 bp deletion whose
  deleted span overlaps the core, including out-of-core breakpoints. Pinned
  haplotype alignments need uniquely anchored flanks, competing-placement
  checks and sufficient sequence context; disputed cases remain unresolved.
  An absent VCF row or a generic assembly label is insufficient.
- Treat the size quotas and location caps below as provisional diversity
  preferences, not established necessities. Specify a joint deterministic
  allocation, tie-break and reviewed fallback before opening caller results.
  A shortfall makes validation incomplete; it says nothing about biological
  headroom.
- The strict interior and mask rules below are control-selection restrictions
  only. Primary eligibility follows the original design's qualifying
  placement and territory-union anchor rules. Preserve plausible ambiguous,
  one-source and boundary cases in the conservative upper bound.
- Freeze a reviewed control pass rule before opening outputs. Report candidate,
  scored and PASS non-reference stages separately, preserve sample filters,
  reconcile scored-only records, and retain exact versus possible matches.

Until these issues are resolved and reviewed, the following detailed rules
are proposals, not an approved executable protocol.

```mermaid
flowchart LR
  A[Pin truth, reference, masks and territory] --> B[Build candidate pools without Manta outputs]
  B --> C[Apply positive and reference evidence gates]
  C --> D[Rank by fixed SHA-256 rule]
  D --> E[Freeze and hash the 10 plus 10 manifest]
  E --> F[Run Manta and score outcomes separately]
```

## Evidence in the workspace

| Item | Current evidence | Limit |
|---|---|---|
| CMRG and v5.0q truth | The four source files are in the workspace cache `../runs/cmrg-shared-scope-20261122-run01/`. Their current SHA-256 values match the 2026-11-22 audit. | The files are outside Git. Their earlier crosswalk did not apply the current size, repeat, flank, territory, and locus filters. |
| Earlier deletion crosswalk | The audit reports 84 exact shared deletions over 50 bp, four additional CMRG deletions inside both masks without an exact v5.0q match, and four rows outside one of the masks. | The 84 are a starting pool, not 84 qualified controls. The audit did not validate REF against the FASTA, resolve all repeat shifts, apply the 2 kb size ceiling, check the v3.6 tracks, or validate the read evidence. |
| Fixed target territory | [`territory.bed`](../../results/cmrg_gene_territory_20261205_run01/territory.bed), SHA-256 `96e3d603e3eb73d8fcb69f8738d0fdfde233e522cd9085316edf1d42c51a12dc`. It has 375 merged intervals and 24,166,203 bases; 390 of 395 roster names are placed. | Five roster names remain unplaced. Do not describe this frame as all 395 genes. |
| FASTQ input | Staging receipt pins both object generations and SHA-256 values. The pair-order check passed for 355,791,257 pairs; both mates are 151 bp. | The reads are outside Git. The checks do not fingerprint sample identity or establish an alignment. |
| Reference | The NCBI GRCh38 no-alt FASTA passed the publisher MD5 and has uncompressed SHA-256 `9cce8b926416dd96b152deea85188495b75f7ac8d634cc723a017067be8702b7`. | The index smoke check used one reference-derived read. It does not establish a completed HG002 alignment. |
| Repeat and segmental-duplication tracks | The headroom design names GIAB v3.6 `GRCh38_AllTandemRepeats` and `GRCh38_segdups`. | No copies or hashes for these tracks were found in the checked workspace. |
| SV-reference witness | No HG002 Q100 phased assembly, SV-aware gVCF, or equivalent per-interval reference evidence was found. | A benchmark BED and absence of a variant row do not support a reference claim by themselves. |
| Manta real-data run | No real-HG002 Manta output or real-control manifest is recorded. | Synthetic Manta fixtures test plumbing only. The reviewed real-data alignment has not started; the latest progress record says fresh setup was still running. |

### Frozen source identities

These are the hashes recorded by [`audit.json`](../../results/cmrg_shared_scope_20261122_run02/audit.json)
and verified against the current cache. Recheck all four before selection.

| Source | Bytes | SHA-256 |
|---|---:|---|
| CMRG v1.00 GRCh38 SV VCF | 38,549 | `06a8740ad93dd0ede325fcf04c85f687a835699da715c72bdcfade5d588fd19e` |
| CMRG v1.00 SV BED | 12,681 | `3306319595ffa472d8ba9a8ca8932304b01ec663e102900a61604410737ddf81` |
| v5.0q GRCh38 SV VCF | 48,040,012 | `d66b2d2496ff5418763813d3195599007dbff950514d10e5bc27b6c8b76e34b8` |
| v5.0q SV benchmark BED | 230,609 | `2f75ce942e1dd9e1a443e4e04fac640104aae5e23fba24d7d3f2c1f1f9985b00` |

The source VCF headers name `HG002` as the sample. The earlier 84-row audit
did not establish an eligible 10-row genotype set. Keep each source `FILTER`
value. The prior crosswalk accepted `PASS` and `.`; `.` means filter status was
unavailable or not applied. Do not rewrite `.` as `PASS`.

## Freeze these inputs before selection

1. Use the exact `territory.bed` hash above as both the candidate frame and
   Manta `--callRegions` input. Do not redraw intervals from truth coordinates.
2. Pin the four truth files, the NCBI FASTA, and both GIAB v3.6 stratification
   tracks by source URL, byte count, and SHA-256. Verify every VCF REF allele
   against that FASTA. Preserve all source rows and all exclusions.
3. Use the read generations and SHA-256 values in
   [`hg002_novaseq_staging`](../../results/hg002_novaseq_staging_20261205_run01/receipt.json).
   Record the completed BAM and its reference, index, and tool hashes before
   Manta. Do not use the older BAM unless its exact FASTA is proved identical.
4. Pin Manta 1.6.0, its container SHA-256, command line, sample name, ploidy,
   filters, and `--callRegions` bytes. The synthetic runtime receipt records a
   Manta image hash, but the real run must hash the image it actually uses.
5. Before selection, make the selector blind to `candidateSV`, `diploidSV`,
   Manta logs, Manta statistics, and any earlier Manta-derived list. The
   selection input allowlist is the truth files, masks, fixed territory,
   reference, stratification tracks, and—only for reference controls—the
   orthogonal reference witness defined below.

If the approved Manta design changes its target BED or caller mode, issue a
new protocol version and select again before opening that run's outputs.

## Positive controls: 10 benchmark-positive deletions

Build the positive pool from the intersection of these fixed rules. Do not
replace a failed rule with manual review of Manta output.

1. Keep autosomal, biallelic, sequence-resolved HG002 records from both CMRG
   and v5.0q. Accept only source `FILTER=PASS` or `FILTER=.`; preserve the
   literal value, and exclude named non-PASS filters. Require an unambiguous
   non-reference `GT` for the target allele in both records. If either record
   lacks a usable genotype, keep it unresolved; do not infer genotype from
   caller output.
2. Require the same deletion allele in both truth sources. Reconcile repeat
   shifts by alternate-sequence equivalence over common flanks. Require a
   unique one-to-one match. A symbolic, complex, multi-allelic, conflicting,
   or breakpoint-only match is not a control.
3. After trimming shared REF/ALT bases and validating REF against the pinned
   FASTA, require a pure deletion of 50–2,000 bp inclusive. Do not use `SVLEN`
   alone to define the event.
4. Require the full deletion and 200 bp on each side inside **each** truth
   benchmark BED for every plausible repeat-equivalent placement. Require the
   deletion cut to overlap a v3.6 tandem-repeat or segmental-duplication
   interval, using the headroom design convention `start <= cut < end`.
5. Require the event and its 2 kb calling-edge margin to fit inside one
   interval of the frozen target territory. Reject events whose region-edge
   status is uncertain.
6. Treat sequence-equivalent placements as one event. Select no more than one
   positive from a territory interval and no more than two from a chromosome.

Use fixed size quotas: **3** deletions of 50–99 bp, **4** of 100–499 bp, and
**3** of 500–2,000 bp. These bins total 10 and have no discretionary
reallocation. If a bin cannot supply its quota after all gates, report fewer
than 10 selected and stop. Do not relax the filters.

## Reference controls: 10 SV-reference intervals

Each control is a 1,000 bp core interval. It tests the absence of the target
SV class—deletions from 50 to 2,000 bp—not the absence of all sequence
variation.

1. Enumerate 1 kb grid windows whose 0-based starts are multiples of 1,000
   from the contig start. For a core
   `[start0, start0+1000)`, define the evidence envelope as
   `[start0-2000, start0+3000)`. Require the core and full envelope to fit in
   one territory interval and both benchmark BEDs.
2. Exclude any envelope that touches a truth record from either VCF, including
   insertions, duplications, inversions, complex records, and unresolved rows.
   Also exclude any envelope that overlaps a selected positive's event or
   calling-edge margin.
3. Require an SV-capable, sample-matched orthogonal reference witness over the full
   envelope. Accept either (a) a validated HG002 SV-aware genotype resource
   with explicit reference state and complete callability for the target SV
   class, or (b) both Q100 phased haplotypes spanning the envelope without
   gaps or ambiguous placement and showing no 50–2,000 bp deletion there.
   Record the witness identity and hashes. Q100 is orthogonal to the Illumina
   run, but may share upstream evidence with v5.0q; do not call it independent
   truth. A small-variant-only gVCF is not sufficient unless it also
   establishes callability for this SV class.
4. Reject copy-number ambiguity, assembly gaps, low-complexity placement that
   prevents adjudication, truth disagreement, and any interval whose reference
   state depends only on no VCF row or no Manta call.
5. Select no more than one reference interval per territory interval and no
   more than two per chromosome. If fewer than 10 pass, report fewer than 10.
   Do not relabel benchmark-unlisted intervals as reference to fill the set.

Without the witness in rule 3, a window may be listed as a **candidate
benchmark-negative interval** for later review. It is not a reference control
and does not count toward 10.

## Deterministic selection and freeze

After all gates, rank candidates by SHA-256. Use UTF-8 bytes and lowercase
hex. Do not use a language-specific random-number generator.

```text
protocol_salt = HG002-MANTA-REAL-CONTROLS-v1-2026-12-06

positive_rank = SHA256(protocol_salt + "|POS|" + canonical_allele_key)
reference_rank = SHA256(protocol_salt + "|REF|" + chrom + "|" + start0 + "|1000")
```

The canonical allele key is `GRCh38|chrom|leftmost_equivalent_start0|deleted_sequence`;
derive it from sequence-equivalent repeat placements against the pinned
reference. For each positive size bin, sort by `(positive_rank, key)` and take
the first candidates that satisfy the interval and chromosome caps. For the
reference pool, sort by `(reference_rank, chrom, start0)` and take the first
10 that satisfy its caps. A shortfall is a protocol result, not a reason to
change the seed or hand-pick replacements.

Before Manta starts, freeze one manifest with:

- protocol version, commit, timestamp, selector identity, source URLs, sample,
  build, byte counts, SHA-256 values, FASTQ generations, reference hash,
  territory hash, mask hashes, track hashes, and the Manta image hash;
- every positive candidate and exclusion reason, its source row IDs, `GT`,
  `FILTER`, normalized allele, repeat-equivalent key, length, context, BED
  margins, territory interval, rank, and selected status;
- every reference window and exclusion reason, its 1 kb core, 5 kb envelope,
  two-mask status, explicit witness, territory interval, rank, and selected
  status;
- the final 10+10 list, or the exact shortfall by class, with a SHA-256 of the
  manifest.

Have a second reviewer confirm the manifest hashes and eligibility without
seeing Manta outputs. Keep source VCF/BED/FASTA payloads out of Git; retain
the manifest and source receipts in the designated result packet. Do not
change the frozen list after Manta output is opened. A necessary correction
requires a new version, new hash, and a fresh run or a result explicitly
labelled post hoc.

## Score after the freeze

Keep selection and scoring as separate steps. For each positive, report
sequence-equivalent matches in `candidateSV` and `diploidSV` separately. Also
report `FILTER`, `GT`, and whether the record is exact, possible, or
unresolved. A candidate-stage record is not a scored non-reference call.
Breakpoint proximity or compatible orientation alone is not an exact allele
match.

For each reference interval, report all candidate and scored calls that
overlap its core or can span it within the 2 kb event limit. A call that is
unmatched to benchmark truth is not automatically a false positive; use the
frozen orthogonal reference witness and retain ambiguous calls as unknown.
Do not use these outcomes to alter control membership, caller settings, or the
primary headroom denominator.

The existing scientific reviews do not set a pass-rate threshold for these 20
real-data controls. Report every selected control. Before describing Manta as
validated, obtain a reviewed pass rule. Do not invent a threshold after seeing
the results.

## What is actually selected today

| Class | Proposed rule | Actually selected |
|---|---|---:|
| Positive | 10 benchmark-concordant, sequence-resolved deletions; 3/4/3 size quotas above | 0 |
| Reference | 10 SV-reference intervals with explicit orthogonal evidence | 0 |

The 84 shared deletions are not selected controls. The current files and
receipts support source identity and a historical crosswalk only. No local
v3.6 track hashes, final eligible positive table, reference witness, control
manifest, or real-HG002 Manta output is present.

## Hard blockers before selection or interpretation

1. **Positive-set eligibility is unknown.** Re-run the frozen truth
   reconciliation with the pinned FASTA, genotype checks, v3.6 tracks,
   repeat shifts, both masks, target-territory margins, size quotas, and
   distinct-locus rules. The 84-row count cannot answer whether each quota
   reaches 3/4/3.
2. **No defensible reference set is available.** The checked workspace has no
   Q100 assembly or SV-aware HG002 reference-call resource. Until one is
   pinned and validated, there are zero reference controls. A BED-only or
   VCF-absence rule would make a false reference claim.
3. **No real-data Manta input is ready.** FASTQ bytes and mate order are
   recorded, and the NCBI FASTA bytes are verified. But the fresh HG002 BAM
   has not been produced. The existing BAM's dictionary compatibility does
   not prove its exact mapping reference. The latest progress record says the
   reviewed setup was still running and alignment had not started.
4. **No end-to-end scorer has been reviewed on real data.** The matching
   primitives were reviewed on synthetic cases only. The revised planted
   deletion fixture has a weak automated pass rule, and the independent review
   does not treat it as HG002 validation. Validate the exact/possible,
   genotype, and filter rules before scoring real outputs.
5. **No real-data validation threshold is reviewed.** The successful Manta
   runtime and revised planted-deletion fixtures are synthetic engineering
   checks. Freeze a pass rule before the real run if a binary validation
   claim is required.

Resolve these gates before publishing a selected 10+10 list or calling a
Manta result a real-data validation. If the strict evidence yields fewer than
10 in either class, report the shortfall. Do not manufacture a complete set.

## Repository basis

- [Manta headroom design](2026-12-05-manta-headroom-design.md)
- [Independent headroom review](2026-12-06-headroom-scientific-review.md)
- [Independent pilot review](2026-12-05-independent-pilot-review.md)
- [CMRG/v5.0q source protocol](2026-11-22-cmrg-shared-scope-protocol.md)
- [CMRG/v5.0q crosswalk receipt](../../results/cmrg_shared_scope_20261122_run02/README.md)
- [HG002 territory receipt](../../results/cmrg_gene_territory_20261205_run01/receipt.json)
- [HG002 FASTQ pair-order receipt](../../results/hg002_fastq_pair_check_20261205_run01/README.md)
- [Cluster check](2026-12-05-cluster-check.md)
- [Alignment workflow review](2026-12-05-alignment-workflow-review.md)
- [Synthetic Manta positive-control review](2026-12-05-manta-control-independent-review.md)
