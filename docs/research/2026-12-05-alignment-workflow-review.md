# Independent review of proposed HG002 alignment workflow

5 December 2026. A separate reviewer was dispatched as `gpt-6.1-terra` with
`high` effort; backend routing is not independently attested. The files were
uncommitted and could change during review. No alignment was launched by the
reviewer. The reviewer found blockers that must be resolved and rechecked
before submission:

1. The wrapper writes metadata and timing files before the runner checks for
   an empty directory, so the proposed run would fail before alignment.
2. Setup can reuse an existing decompressed reference or BWA binary without
   proving derivation from the pinned compressed reference or source commit.
   Reused indexes and dictionaries also require validated provenance.
3. The runner checks samtools version but does not enforce the executable
   digest recorded by setup. Runtime libraries need a reproducible identity.
4. Independent byte checks of the two FASTQ files do not establish equal
   record counts and matching mate names through the entire pair. Add a
   streaming check that rejects mismatches and unequal EOFs.
5. Setup retries can collide with partial artifacts or overwrite logs. Use
   distinct attempt directories and retain failures.
6. The active-job claim needs a post-acquisition completion check and a
   documented stale-claim recovery procedure based on scheduler state.
7. SLURM opens output paths before scripts start; create required log
   directories before submission.

The reviewer considered the collate, fixmate, coordinate-sort, markdup order
structurally appropriate, and observed pipeline error handling and intermediate
quickchecks. Read-group and optical-duplicate policy still need explicit
recording. Job `1655260` was already running setup while the review occurred;
its submitted script and resulting artifacts must be identified and checked,
not assumed to match later edited files. The author was asked to correct the
workflow and preserve the running job and logs. A fresh review is required.

## Setup submission provenance check

While job `1655260` was still running, `scontrol write batch_script 1655260 -`
returned a script whose SHA-256 was
`968097b2310bfa33253cd514c3cb3c6bbea0d5a28757d70ebc6286292855b8e0`.
The locally retained initial setup script and the author's submission receipt
record the same digest. This checks the scheduler-stored script bytes; it does
not establish that setup artifacts or dependent executable libraries are
valid. The independent review blockers still apply before alignment.

## BWA version-string observation

The finished setup manifest records `0.7.18-r1243-dirty`. A read-only check of
the checked-out source found a clean tracked worktree and confirmed that
`git show HEAD:main.c` itself contains the same `-dirty` version literal at
commit `79b230de48c74156f9d3c26795a360fc5a2d5d3b`. Thus the string alone is
not evidence of a modified checkout. This observation does not independently
prove the binary's build provenance or its runtime-library identity.

## Revised packet review — 6 December

A separate `gpt-6.1-terra` agent requested at high effort reviewed the
uncommitted attempt02 packet. Backend routing is not independently attested.
It found four remaining gates before alignment:

- The runner passes literal tabs to `bwa mem -R`; the pinned BWA requires
  escaped `\\t` sequences. Keep literal tabs only for the SAM-header check.
- Hashing staged scripts does not prove which batch scripts SLURM executed.
  Compare scheduler-stored script digests for setup and alignment jobs.
- FASTQ validation and BWA reopen mutable paths. Bind the input bytes across
  validation and alignment, or explicitly characterize any residual gap.
- A failure between creating a global claim and writing its owner can leave an
  ownerless claim. Document conservative scheduler-verified recovery.

The review found that the earlier empty-directory error, fresh setup artifacts,
samtools/runtime identity checks, paired-read checking, separate attempts,
post-claim completion check and pre-created SLURM log directories were
addressed in the revised packet. Synthetic pair-check tests passed; the
reviewer did not run the cluster workflow. These findings are being corrected
and require re-review before alignment.

## Final packet review — 6 December

The independent reviewer rechecked the final setup, runner and validator
hashes and found no remaining blocking defect in that code snapshot. It
verified the atomic artifact manifest, required coverage, final setup status
and matching job ID, and the snapshot-receipt comparison. Fifteen focused
synthetic tests and shell syntax checks passed. The review did not execute a
full setup or alignment on SLURM or verify the actual attempt02 artifacts.
The workflow relies on a documented trust assumption that another process with
the same user ID does not alter and restore files between hash checks;
read-only permissions alone are not immutability. Scheduler-stored script
verification must succeed on the cluster. Acceptance is limited to the
reviewed bytes and these stated conditions.
