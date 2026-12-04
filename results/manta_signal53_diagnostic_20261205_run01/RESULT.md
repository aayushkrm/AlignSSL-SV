# Manta signal 53 diagnostic

**Outcome:** job `1655259` completed. Manta 1.6.0 ran on `hydra-n12` with a generated engineering fixture.

## Run path

```mermaid
flowchart LR
  A[SLURM startup and signal traps] --> B[Generate 1 Mb synthetic reference and 128 read pairs]
  B --> C[Singularity Manta configuration]
  C --> D[Manta workflow]
  D --> E[Check VCF files]
```

## Job status

| Job ID | SLURM status | Exit | Elapsed | Result |
|---|---|---:|---:|---|
| `1655258` | `FAILED` | `1:0` | `00:03:23` | First fixture had 32 high-confidence read pairs. Manta requires at least 100 to estimate pair orientation. |
| `1655259` | `COMPLETED` | `0:0` | `00:00:08` | Manta workflow completed. Required VCF checks passed. |

Both jobs ran on `hydra-n12` in the `debug` partition. Each requested one CPU, 4 GiB, and 15 minutes. The final accounting is in `final-sacct-both.txt`. The final queue check has no entries for either job.

## Verified outputs

The successful run created non-empty `candidateSV.vcf.gz`, `diploidSV.vcf.gz`, and `candidateSmallIndels.vcf.gz` files, with `.tbi` indexes. A remote `gzip -t` check passed for all three VCFs. The instrumented script also checked the VCF headers and record counts for `candidateSV` and `diploidSV`; both have zero records.

The fixture is deterministic, synthetic sequence and alignments. Zero records are an engineering-fixture outcome. They are not a biological result or a claim about caller recall.

## Signal evidence and limits

Job `1655259` logged script startup, allocation details, installed a handler for signal 53 (`RTMIN+19`), ran the Manta version check, configured Manta, and completed the workflow. Its accounting exit code is `0:0`. No signal 53 handler event was recorded.

This shows that the instrumented Manta/Singularity workflow ran on this allocation at this time. It does not identify the sender or cause of the earlier signal 53 failures.

## Queue and scope

The first read-only queue check was empty. Before the first submission, two running array tasks appeared. `scontrol` identified them as `alignssl_fastq` jobs using `stage_fastq.sbatch` under `/scratch/igorno-alignssl-del-pilot`; both were left unchanged. The queue was empty before the corrected submission and after the diagnostic.

The fresh scratch workspace is `/scratch/igorno-alignssl_manta_sig53_diag_20261205`. The job generated the fixture there. No scientific data or image was transferred. The configured SSH helper handled authentication; the key was not inspected or changed.

## Files

- Reproducible batch script: `cluster/manta_signal53_instrumented_diagnostic_20261205.sbatch`
- Successful run evidence and outputs: `attempt_1655259/`
- Failed fixture calibration evidence: `attempt_1655258/`
- Remote SLURM logs: `/scratch/igorno-alignssl_manta_sig53_diag_20261205/logs/`
- Remote run directories: `/scratch/igorno-alignssl_manta_sig53_diag_20261205/runs/1655258/` and `/scratch/igorno-alignssl_manta_sig53_diag_20261205/runs/1655259/`

The workspace and logs remain in place. No larger run was started.
