# HG002 NovaSeq alignment workflow

This bundle prepares a pinned reference and toolchain. It also contains a separate alignment job file.

No alignment was submitted or run by this change.

## Workflow

~~~mermaid
flowchart LR
  A[Initialize unique attempt] --> B[Prepare reference and tools]
  B --> C[Check staged and scheduler script digests]
  C --> D[Check tool and library digests]
  D --> E[Snapshot FASTQs and check receipts and bytes]
  E --> F[Stream-check every R1/R2 pair]
  F --> G[Alignment job file, held for explicit later use]
~~~

The pair checker reads both gzip streams to EOF. It checks FASTQ structure, equal record counts, mate labels, and normalized read-name order. A mismatch or unequal EOF fails before BWA runs. The runner copies both FASTQs and their receipts into a run-local snapshot. It validates and aligns those same snapshot files. It compares the post-validation snapshot checksum list with the SHA-256 values in the validator receipt, then checks the list before and after BWA. The snapshot uses about 49 GiB of additional scratch space. The runner requires 300 GiB free before copying so that about 250 GiB remain afterward.

Snapshot file and directory modes are read-only permissions, not immutability. A process with the same user id can change those permissions and modify the files. Hash checks detect changes that remain at the pre- or post-BWA check; they cannot rule out a same-owner change that is restored between checks. The workflow trusts that same-owner processes do not make transient changes during alignment.

## Files and paths

The cluster initializer copies this frozen workflow bundle into a fresh path such as:

**/scratch/igorno-alignssl-del-pilot/setup_20261205_attempt02**

The word attempt02 in the workflow filenames identifies this reviewed bundle. A retry uses a new setup directory, such as setup_20261205_attempt03. It keeps the same frozen workflow filenames and hashes.

The setup script reuses only the compressed FASTA after it verifies the official MD5, size, and gzip stream. It rebuilds the decompressed FASTA, samtools indexes, BWA source tree, BWA binary, and BWA indexes inside the new attempt directory. It records binary digests and SHA-256 digests for every resolved runtime library. The alignment runner verifies those identities before it reads the FASTQs.

The initializer creates the Slurm log directory before any job can be submitted. It refuses to use an existing attempt directory. Do not retry in a failed or partial directory.

The run wrapper creates one run directory with atomic mkdir. The runner accepts only the wrapper's owner record and metadata files. It does not reject the directory because those files already exist. Slurm timing output stays outside the run directory until the runner exits.

## Provenance and policy

- BWA source must match the pinned v0.7.18 commit. The installed BWA bytes must match the built bytes.
- Samtools must be version 1.24 and must match the setup binary digest.
- The runtime identity records BWA, samtools, the compiler, Python, google-crc32c, and their resolved shared libraries.
- Workflow files are hashed at setup. Setup artifacts and workflow files are checked again before alignment.
- The setup manifest is marked `PREPARED`; only the final atomic `setup_status.tsv` row can mark setup complete. Alignment checks that row has exit code 0 and the same job id as the setup manifest.
- The artifact checksum list is written atomically. Verification requires exact coverage of the setup artifact tree and the required reference, index, tool, and provenance files.
- Setup and alignment jobs compare the scheduler-stored batch script digest with the staged workflow checksum.
- The pair checker source and built binary have separate SHA-256 records.
- The read group is fixed to HG002, the PCR-free NovaSeq library, and Illumina.
- The BAM pipeline uses coordinate sort, collate, fixmate -m, coordinate sort, then markdup.
- markdup marks duplicates. It does not remove them. Template-coordinate selection is used. The optical-distance option is unset.

## Existing setup job

Job 1655260 has a preserved submission receipt at cluster/hg002_setup_job_1655260_submission.json. The receipt binds it to its submitted script hash. Keep that job, script, logs, and outputs intact. Check its current scheduler state and resulting artifacts before starting any fresh setup attempt.

The workflow files in this bundle do not change the submitted script for job 1655260.

## Submission state

This implementation does not submit setup or alignment jobs by itself. Before
submission, verify the reviewed script hashes, input and setup gates, live
scheduler state, and available resources. The project objective authorizes
cluster work and requires independent scrutiny before expensive campaigns.

