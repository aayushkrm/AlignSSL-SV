#!/usr/bin/env bash
# Initialize one isolated setup attempt. This script never submits a job.
set -Eeuo pipefail
umask 077

PILOT=/scratch/igorno-alignssl-del-pilot
SCHEDULER_LOGS="$PILOT/alignment-workflow-logs"
SOURCE_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
ATTEMPT_ID=${1:?usage: init_hg002_alignment_attempt_20261205.sh attemptNN}

if [[ ! "$ATTEMPT_ID" =~ ^attempt[0-9]{2}$ ]]; then
  echo "attempt id must match attemptNN, for example attempt02 or attempt03" >&2
  exit 2
fi

SETUP="$PILOT/setup_20261205_$ATTEMPT_ID"
if [[ -e "$SETUP" || -L "$SETUP" ]]; then
  echo "attempt path already exists; preserve it and choose a new attempt id: $SETUP" >&2
  exit 3
fi

workflow_files=(
  README_hg002_novaseq_alignment_20261205_attempt02.md
  RECOVERY_hg002_novaseq_alignment_20261205.md
  prepare_hg002_reference_toolchain_20261205_attempt02.sbatch
  align_hg002_novaseq_20261205_attempt02.sbatch
  run_hg002_novaseq_alignment_20261205_attempt02.sh
  validate_hg002_novaseq_fastq_receipts_attempt02.py
  check_hg002_fastq_pairs_20261205_attempt02.c
  hg002_toolchain_identity_20261205.py
  verify_hg002_scheduler_script_20261205.sh
  validate_hg002_setup_artifacts_20261205.py
  init_hg002_alignment_attempt_20261205.sh
)
for file in "${workflow_files[@]}"; do
  [[ -s "$SOURCE_DIR/$file" ]] || { echo "workflow file is missing: $SOURCE_DIR/$file" >&2; exit 4; }
done

# Slurm opens output files before it starts a batch script.
mkdir -p -m 700 "$SCHEDULER_LOGS"
mkdir -m 700 "$SETUP"
mkdir -m 700 \
  "$SETUP/reference" \
  "$SETUP/tools" \
  "$SETUP/provenance" \
  "$SETUP/workflow" \
  "$SETUP/logs" \
  "$SETUP/alignment" \
  "$SETUP/alignment/logs" \
  "$SETUP/alignment/runs"

for file in "${workflow_files[@]}"; do
  install -m 0644 "$SOURCE_DIR/$file" "$SETUP/workflow/$file"
done
chmod 0755 \
  "$SETUP/workflow/prepare_hg002_reference_toolchain_20261205_attempt02.sbatch" \
  "$SETUP/workflow/align_hg002_novaseq_20261205_attempt02.sbatch" \
  "$SETUP/workflow/run_hg002_novaseq_alignment_20261205_attempt02.sh" \
  "$SETUP/workflow/validate_hg002_novaseq_fastq_receipts_attempt02.py" \
  "$SETUP/workflow/init_hg002_alignment_attempt_20261205.sh"

printf 'attempt_id\t%s\ncreated_utc\t%s\nworkflow_source\t%s\n' \
  "$ATTEMPT_ID" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$SOURCE_DIR" \
  > "$SETUP/attempt_metadata.tsv"

echo "Initialized $SETUP with workflow files and Slurm log directories. No job was submitted."
