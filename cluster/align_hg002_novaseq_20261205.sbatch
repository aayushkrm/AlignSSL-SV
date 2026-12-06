#!/usr/bin/env bash
#SBATCH --job-name=hg002_novaseq_align
#SBATCH --partition=amd_256M
#SBATCH --account=stud
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=1-00:00:00
#SBATCH --no-requeue
#SBATCH --chdir=/scratch/igorno-alignssl-del-pilot
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/setup_20261205/alignment/logs/alignment.%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/setup_20261205/alignment/logs/alignment.%j.err

set -Eeuo pipefail
umask 077
PILOT=/scratch/igorno-alignssl-del-pilot
SETUP="$PILOT/setup_20261205"
RUN_DIR="$SETUP/alignment/runs/${SLURM_JOB_ID:?}"
RUNNER="$SETUP/workflow/run_hg002_novaseq_alignment_20261205.sh"
CLAIM_DIR="$SETUP/alignment/.active_claim"
COMPLETE_MARKER="$SETUP/alignment/alignment.complete.tsv"

if [[ -e "$COMPLETE_MARKER" ]]; then
  echo "an alignment is already recorded as complete; refusing a second run" >&2
  exit 78
fi
mkdir "$CLAIM_DIR" || { echo "another alignment run holds $CLAIM_DIR" >&2; exit 79; }
printf 'RUNNING\t%s\t%s\n' "$SLURM_JOB_ID" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$CLAIM_DIR/job.tsv"
claim_finish() {
  rc=$?
  ended=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  if (( rc == 0 )); then
    printf 'COMPLETE\t%s\t%s\t%s\n' "$SLURM_JOB_ID" "$RUN_DIR" "$ended" \
      > "$COMPLETE_MARKER"
    rm -- "$CLAIM_DIR/job.tsv"
    rmdir "$CLAIM_DIR"
  else
    printf 'FAILED\t%s\t%s\t%s\n' "$SLURM_JOB_ID" "$rc" "$ended" \
      > "$CLAIM_DIR/job.tsv"
  fi
}
trap claim_finish EXIT

mkdir -m 700 "$RUN_DIR"
printf 'job_id\t%s\nnode\t%s\ncpus\t%s\nmem_mb\t%s\nstarted_utc\t%s\n' \
  "$SLURM_JOB_ID" "${SLURMD_NODENAME:-unknown}" "${SLURM_CPUS_PER_TASK:-unknown}" \
  "${SLURM_MEM_PER_NODE:-unknown}" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$RUN_DIR/job_metadata.tsv"

set +e
/usr/bin/time -v -o "$RUN_DIR/resources.gnu-time.txt" \
  env RUN_DIR="$RUN_DIR" bash "$RUNNER"
rc=$?
set -e

{
  printf 'snapshot_utc\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf '\n[sstat]\n'
  sstat --jobs="${SLURM_JOB_ID}.batch" --format=JobID,MaxRSS,AveRSS,AveCPU,MaxVMSize 2>&1 || true
  printf '\n[sacct snapshot before wrapper exit]\n'
  sacct -j "$SLURM_JOB_ID" --parsable2 \
    --format=JobID,State,Elapsed,TotalCPU,MaxRSS,ReqCPUS,ReqMem,ExitCode 2>&1 || true
} > "$RUN_DIR/slurm_resource_snapshot.txt"

printf 'wrapper_exit_code\t%s\nfinished_utc\t%s\n' \
  "$rc" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$RUN_DIR/job_metadata.tsv"
if (( rc == 0 )); then
  (cd "$RUN_DIR" && find . -maxdepth 1 -type f ! -name outputs.sha256 -print0 \
    | sort -z | xargs -0 sha256sum > outputs.sha256)
  (cd "$RUN_DIR" && sha256sum --check outputs.sha256)
fi
exit "$rc"
