#!/usr/bin/env bash
#SBATCH --job-name=hg002_novaseq_align_a2
#SBATCH --partition=amd_256M
#SBATCH --account=stud
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=1-00:00:00
#SBATCH --no-requeue
#SBATCH --chdir=/scratch/igorno-alignssl-del-pilot
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/alignment-workflow-logs/alignment.%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/alignment-workflow-logs/alignment.%j.err

set -Eeuo pipefail
umask 077

PILOT=/scratch/igorno-alignssl-del-pilot
SETUP=${HG002_SETUP_DIR:?export HG002_SETUP_DIR to the completed setup attempt}
RUN_DIR="$SETUP/alignment/runs/${SLURM_JOB_ID:?Slurm job id is required}"
WORKFLOW="$SETUP/workflow"
PROV="$SETUP/provenance"
RUNNER="$WORKFLOW/run_hg002_novaseq_alignment_20261205_attempt02.sh"
SCRIPT_DIGEST_HELPER="$WORKFLOW/verify_hg002_scheduler_script_20261205.sh"
SCHEDULER_LOGS="$PILOT/alignment-workflow-logs"
CLAIM_DIR="$PILOT/.hg002_novaseq_alignment.active_claim"
COMPLETE_MARKER="$PILOT/hg002_novaseq_alignment.complete.tsv"
TIME_LOG="$SCHEDULER_LOGS/resources.$SLURM_JOB_ID.txt"

case "$SETUP" in
  "$PILOT"/setup_20261205_attempt[0-9][0-9]) ;;
  *) echo "HG002_SETUP_DIR must be a dedicated setup_20261205_attemptNN directory: $SETUP" >&2; exit 2 ;;
esac
[[ -d "$SETUP/alignment/runs" && -d "$SCHEDULER_LOGS" ]] || {
  echo "attempt and scheduler log directories must be initialized before submission" >&2
  exit 70
}
[[ -f "$PROV/workflow_sha256sums.txt" ]] || {
  echo "setup workflow checksum manifest is missing: $PROV/workflow_sha256sums.txt" >&2
  exit 70
}
(cd "$SETUP" && sha256sum --check provenance/workflow_sha256sums.txt)
source "$SCRIPT_DIGEST_HELPER"
verify_scheduler_script_digest \
  "$SLURM_JOB_ID" \
  "$WORKFLOW/align_hg002_novaseq_20261205_attempt02.sbatch" \
  "$PROV/workflow_sha256sums.txt" \
  workflow/align_hg002_novaseq_20261205_attempt02.sbatch
if [[ -e "$COMPLETE_MARKER" || -L "$COMPLETE_MARKER" ]]; then
  echo "an HG002 alignment is already recorded as complete; refusing another run" >&2
  exit 78
fi

# mkdir is the cross-node atomic claim. The completion check is repeated after
# acquisition to close the race between the first check and mkdir.
mkdir -m 700 "$CLAIM_DIR" || {
  echo "another job holds the HG002 alignment claim: $CLAIM_DIR" >&2
  exit 79
}
OWNER_TMP="$CLAIM_DIR/owner.tsv.part.$SLURM_JOB_ID"
printf 'job_id\t%s\nacquired_utc\t%s\n' "$SLURM_JOB_ID" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$OWNER_TMP"
mv -T -- "$OWNER_TMP" "$CLAIM_DIR/owner.tsv"
if [[ -e "$COMPLETE_MARKER" || -L "$COMPLETE_MARKER" ]]; then
  echo "a completion marker appeared after claim acquisition; this job will not run" >&2
  rm -- "$CLAIM_DIR/owner.tsv"
  rmdir "$CLAIM_DIR"
  exit 78
fi

wrapper_rc=1
claim_finish() {
  rc=$?
  trap - EXIT
  ended=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  if (( rc == 0 )); then
    temp="$COMPLETE_MARKER.part.$SLURM_JOB_ID"
    printf 'COMPLETE\t%s\t%s\t%s\n' "$SLURM_JOB_ID" "$RUN_DIR" "$ended" > "$temp"
    mv -T "$temp" "$COMPLETE_MARKER"
    rm -- "$CLAIM_DIR/owner.tsv"
    rmdir "$CLAIM_DIR"
  else
    printf 'FAILED\t%s\t%s\t%s\n' "$SLURM_JOB_ID" "$rc" "$ended" \
      > "$CLAIM_DIR/finished.tsv"
  fi
  return "$rc"
}
trap claim_finish EXIT

# A job id names one run. Atomic mkdir refuses reuse after any partial failure.
mkdir -m 700 "$RUN_DIR"
printf 'job_id\t%s\ncreated_utc\t%s\n' "$SLURM_JOB_ID" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$RUN_DIR/run_owner.tsv"
printf 'job_id\t%s\nnode\t%s\ncpus\t%s\nmem_mb\t%s\nstarted_utc\t%s\n' \
  "$SLURM_JOB_ID" "${SLURMD_NODENAME:-unknown}" "${SLURM_CPUS_PER_TASK:-unknown}" \
  "${SLURM_MEM_PER_NODE:-unknown}" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$RUN_DIR/job_metadata.tsv"

set +e
/usr/bin/time -v -o "$TIME_LOG" \
  env RUN_DIR="$RUN_DIR" HG002_SETUP_DIR="$SETUP" bash "$RUNNER"
wrapper_rc=$?
set -e

cp -- "$TIME_LOG" "$RUN_DIR/resources.gnu-time.txt"
{
  printf 'snapshot_utc\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf '\n[sstat]\n'
  sstat --jobs="${SLURM_JOB_ID}.batch" --format=JobID,MaxRSS,AveRSS,AveCPU,MaxVMSize 2>&1 || true
  printf '\n[sacct snapshot before wrapper exit]\n'
  sacct -j "$SLURM_JOB_ID" --parsable2 \
    --format=JobID,State,Elapsed,TotalCPU,MaxRSS,ReqCPUS,ReqMem,ExitCode 2>&1 || true
} > "$RUN_DIR/slurm_resource_snapshot.txt"
printf 'wrapper_exit_code\t%s\nfinished_utc\t%s\n' \
  "$wrapper_rc" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$RUN_DIR/job_metadata.tsv"

if (( wrapper_rc == 0 )); then
  (cd "$RUN_DIR" && find . -maxdepth 1 -type f ! -name outputs.sha256 -print0 \
    | sort -z | xargs -0 sha256sum > outputs.sha256)
  if ! (cd "$RUN_DIR" && sha256sum --check outputs.sha256); then
    wrapper_rc=80
  fi
fi
exit "$wrapper_rc"
