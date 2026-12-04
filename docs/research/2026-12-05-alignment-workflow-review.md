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
