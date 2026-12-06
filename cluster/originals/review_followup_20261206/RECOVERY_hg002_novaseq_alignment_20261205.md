# HG002 workflow recovery

This procedure preserves each attempt and each scheduler log.

## 1. Check job 1655260

The setup submission receipt records the submitted script SHA-256. Read that receipt first. The review already verified the scheduler-stored script bytes against the receipt. The current scheduler state and resulting artifacts still need a live check before another setup attempt.

Run on the cluster:

~~~bash
squeue --jobs=1655260 --format='%.18i %.9T %.20S'
sacct -j 1655260 --format=JobID,JobName,State,ExitCode,Elapsed,End
scontrol show job 1655260
~~~

If the job is pending, running, completing, or its state is unknown, leave its files and claim alone. If the job is terminal, inspect its retained log, setup status, manifest, and artifact checksum file. Do not treat a completed job state as proof that setup artifacts passed their checks.

The preserved receipt is in cluster/hg002_setup_job_1655260_submission.json. Its original workflow script is cluster/prepare_hg002_reference_toolchain_20261205.sbatch.

## 2. Recover a failed setup

A setup attempt is single-use. Keep its partial files, setup status, claim, and logs. Do not clear the claim or reuse that directory.

Copy the workflow files to the cluster as one bundle. Run the initializer from that directory with a new attempt id:

~~~bash
./init_hg002_alignment_attempt_20261205.sh attempt03
~~~

Use the new path for any later setup submission. The initializer creates all required directories, including alignment-workflow-logs, before Slurm opens output files. It does not submit a job.

## 3. Recover a failed alignment

The alignment claim is global across setup attempts:

- Claim: /scratch/igorno-alignssl-del-pilot/.hg002_novaseq_alignment.active_claim
- Completion marker: /scratch/igorno-alignssl-del-pilot/hg002_novaseq_alignment.complete.tsv

Read the claim owner and query Slurm. Do not move a claim while its job is pending, running, completing, or unknown.

~~~bash
PILOT=/scratch/igorno-alignssl-del-pilot
CLAIM="$PILOT/.hg002_novaseq_alignment.active_claim"
cat "$CLAIM/owner.tsv"
squeue --jobs=JOB_ID --format='%.18i %.9T %.20S'
sacct -j JOB_ID --format=JobID,JobName,State,ExitCode,Elapsed,End
~~~

Replace JOB_ID with the id in owner.tsv. Confirm that the top-level job has a terminal state in sacct and that the completion marker does not exist. Preserve the failed run directory and all logs.

Only after those checks, archive the stale claim by renaming it. Do not delete it:

~~~bash
JOB_ID=the_confirmed_terminal_job_id
OWNER_ID=$(awk -F '\t' '$1 == "job_id" {print $2}' "$CLAIM/owner.tsv")
test "$OWNER_ID" = "$JOB_ID"
test ! -e "$PILOT/hg002_novaseq_alignment.complete.tsv"
mv -T "$CLAIM" "$PILOT/.hg002_novaseq_alignment.stale.$JOB_ID.$(date -u +%Y%m%dT%H%M%SZ)"
~~~

Then initialize and prepare a new setup attempt. A fresh setup attempt creates a new run path. It does not reuse any partial BAM, index, tool, or run directory.

If the completion marker exists, stop. The workflow blocks another alignment across all setup attempts. Preserve the marker and inspect the named run.

## 4. Submission boundary

The alignment job file is not submitted by the initializer or setup script. This implementation submitted no alignment job. Follow the project authorization before any later alignment submission.

