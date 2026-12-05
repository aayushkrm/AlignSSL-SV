#!/usr/bin/env bash
#SBATCH --job-name=manta-del-exome
#SBATCH --account=stud
#SBATCH --partition=debug
#SBATCH --chdir=/scratch/igorno-alignssl_manta_syn_delpc_20261205_run01
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:15:00
#SBATCH --output=/scratch/igorno-alignssl_manta_syn_delpc_20261205_run01/logs/slurm-%j.out
#SBATCH --error=/scratch/igorno-alignssl_manta_syn_delpc_20261205_run01/logs/slurm-%j.err
#SBATCH --export=ALL

# Small synthetic Manta deletion positive control plus reference control.
# No project or real sequencing data are read or transferred.

set -Eeuo pipefail
umask 022

readonly ROOT=/scratch/igorno-alignssl_manta_syn_delpc_20261205_run01
readonly IMAGE=/home/igorno/alignssl_restart_20260922/tools/manta-1.6.0--py27h9948957_6.sif
readonly BIOINFO_BIN=/home/igorno/miniconda3/envs/bioinfo/bin
readonly JOB_ID=${SLURM_JOB_ID:-unknown}
readonly EVENT_FILE="$ROOT/logs/events_${JOB_ID}.tsv"
readonly RUN_DIR="$ROOT/runs/$JOB_ID"
readonly SRC_DIR="$ROOT/source"
readonly FIXTURE_DIR="$RUN_DIR/fixture"

log_event() {
  local record
  printf -v record '%s\t%s\tjob_id=%s\tstep_id=%s\tpid=%s\tnode=%s\t%s' \
    "$(date -u '+%Y-%m-%dT%H:%M:%S.%NZ')" "$1" "$JOB_ID" \
    "${SLURM_STEP_ID:-batch}" "$$" "$(hostname)" "${2:-}"
  printf '%s\n' "$record"
  printf '%s\n' "$record" >> "$EVENT_FILE"
}

mark_event() {
  log_event "$1" "${2:-}"
  if [[ -d "$RUN_DIR" ]]; then
    printf '%s\n' "$1" > "$RUN_DIR/.last_marker.$$"
    mv -f "$RUN_DIR/.last_marker.$$" "$RUN_DIR/last_marker.txt"
  fi
}

on_error() {
  local rc=$?
  local line="$1"
  local command="$2"
  trap - ERR
  log_event COMMAND_ERROR "status=$rc line=$line command=$command"
  exit "$rc"
}

on_exit() {
  local rc=$?
  trap - EXIT
  log_event SCRIPT_EXIT "status=$rc"
  if [[ -d "$RUN_DIR" ]]; then
    printf 'exit_status=%s\nended_utc=%s\n' "$rc" \
      "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" > "$RUN_DIR/exit-status.txt"
    if [[ ! -s "$RUN_DIR/RESULT.txt" ]]; then
      cat > "$RUN_DIR/RESULT.txt" <<EOF
purpose=synthetic_engineering_positive_control_only
scientific_claims=none
job_id=$JOB_ID
node=$(hostname)
status=FAIL
exit_status=$rc
last_marker=$(cat "$RUN_DIR/last_marker.txt" 2>/dev/null || printf 'unknown')
EOF
    fi
  fi
  exit "$rc"
}

trap 'on_error "$LINENO" "$BASH_COMMAND"' ERR
trap 'on_exit' EXIT

log_event SCRIPT_ENTERED \
  "cpus=${SLURM_CPUS_PER_TASK:-unset} nodes=${SLURM_JOB_NUM_NODES:-unset}"
: "${SLURM_JOB_ID:?SLURM_JOB_ID is required}"
: "${SLURM_CPUS_PER_TASK:?SLURM_CPUS_PER_TASK is required}"
[[ "$SLURM_CPUS_PER_TASK" == 1 ]]
[[ -x "$BIOINFO_BIN/samtools" ]]
[[ -r "$IMAGE" ]]
[[ -r "$SRC_DIR/generate_fixture.py" ]]
[[ -r "$SRC_DIR/evaluate_outputs.py" ]]
[[ ! -e "$RUN_DIR" ]]
mkdir -p "$RUN_DIR/logs" "$RUN_DIR/manta" "$RUN_DIR/outputs"
cp "$0" "$RUN_DIR/submitted-script.sbatch"
cp "$SRC_DIR/generate_fixture.py" "$RUN_DIR/source-generate_fixture.py"
cp "$SRC_DIR/evaluate_outputs.py" "$RUN_DIR/source-evaluate_outputs.py"

env | LC_ALL=C sort | awk '/^SLURM_/' > "$RUN_DIR/slurm-environment.txt"
scontrol show job --oneliner "$SLURM_JOB_ID" > "$RUN_DIR/scontrol-job.txt" 2>&1
"$BIOINFO_BIN/samtools" --version > "$RUN_DIR/samtools-version.txt"
singularity --version > "$RUN_DIR/singularity-version.txt" 2>&1
sha256sum "$0" "$SRC_DIR/generate_fixture.py" "$SRC_DIR/evaluate_outputs.py" \
  "$IMAGE" > "$RUN_DIR/source-image.sha256"
mark_event RUNTIME_METADATA_CAPTURED "script_generator_evaluator_image_and_versions_saved"

run_step() {
  local label="$1"
  local command_text
  shift
  local -a pipeline_status
  printf -v command_text '%q ' "$@"
  printf '%s\t%s\n' "$label" "$command_text" >> "$RUN_DIR/exact-commands.txt"
  mark_event STEP_STARTED "name=$label argv0=${1:-unset}"
  trap - ERR
  set +e
  "$@" 2>&1 | tee "$RUN_DIR/logs/$label.log"
  pipeline_status=("${PIPESTATUS[@]}")
  set -e
  trap 'on_error "$LINENO" "$BASH_COMMAND"' ERR
  mark_event STEP_FINISHED \
    "name=$label command_status=${pipeline_status[0]} tee_status=${pipeline_status[1]:-unset}"
  if [[ "${pipeline_status[0]}" -ne 0 ]]; then
    return "${pipeline_status[0]}"
  fi
  return "${pipeline_status[1]:-0}"
}

run_step generate_fixture python3 "$SRC_DIR/generate_fixture.py" \
  --output-dir "$FIXTURE_DIR"
run_step reference_index "$BIOINFO_BIN/samtools" faidx "$FIXTURE_DIR/synthetic.fa"

for sample in positive reference_control; do
  run_step "${sample}_bam_convert" "$BIOINFO_BIN/samtools" view -b \
    -T "$FIXTURE_DIR/synthetic.fa" -o "$FIXTURE_DIR/${sample}.unsorted.bam" \
    "$FIXTURE_DIR/${sample}.sam"
  run_step "${sample}_bam_sort" "$BIOINFO_BIN/samtools" sort -@ 1 \
    -o "$FIXTURE_DIR/${sample}.bam" "$FIXTURE_DIR/${sample}.unsorted.bam"
  run_step "${sample}_bam_index" "$BIOINFO_BIN/samtools" index \
    "$FIXTURE_DIR/${sample}.bam"
  run_step "${sample}_bam_quickcheck" "$BIOINFO_BIN/samtools" quickcheck -v \
    "$FIXTURE_DIR/${sample}.bam"
  "$BIOINFO_BIN/samtools" flagstat "$FIXTURE_DIR/${sample}.bam" \
    > "$FIXTURE_DIR/${sample}.flagstat.txt"
done
sha256sum "$FIXTURE_DIR/synthetic.fa" "$FIXTURE_DIR/synthetic.fa.fai" \
  "$FIXTURE_DIR/truth.json" "$FIXTURE_DIR/positive.sam" \
  "$FIXTURE_DIR/reference_control.sam" "$FIXTURE_DIR/positive.bam" \
  "$FIXTURE_DIR/positive.bam.bai" "$FIXTURE_DIR/reference_control.bam" \
  "$FIXTURE_DIR/reference_control.bam.bai" > "$RUN_DIR/fixture.sha256"
mark_event SYNTHETIC_FIXTURE_READY \
  "reference_bp=200000 positive_deletion_pairs=100 reference_control_deletion_pairs=0"

run_step manta_version singularity exec --bind /scratch:/scratch "$IMAGE" \
  configManta.py --version
for sample in positive reference_control; do
  run_step "manta_config_${sample}" singularity exec --bind /scratch:/scratch \
    "$IMAGE" configManta.py --exome --bam "$FIXTURE_DIR/${sample}.bam" \
    --referenceFasta "$FIXTURE_DIR/synthetic.fa" \
    --runDir "$RUN_DIR/manta/${sample}"
  run_step "manta_workflow_${sample}" singularity exec --bind /scratch:/scratch \
    "$IMAGE" python "$RUN_DIR/manta/${sample}/runWorkflow.py" \
    -m local -j "$SLURM_CPUS_PER_TASK"
done

for sample in positive reference_control; do
  variant_dir="$RUN_DIR/manta/${sample}/results/variants"
  for kind in candidate scored; do
    if [[ "$kind" == candidate ]]; then
      source_vcf="$variant_dir/candidateSV.vcf.gz"
      output_dir="$RUN_DIR/outputs/${sample}/candidate"
    else
      source_vcf="$variant_dir/diploidSV.vcf.gz"
      output_dir="$RUN_DIR/outputs/${sample}/scored"
    fi
    [[ -s "$source_vcf" ]]
    gzip -t "$source_vcf"
    mkdir -p "$output_dir"
    cp -p "$source_vcf" "$output_dir/"
    if [[ -s "$source_vcf.tbi" ]]; then
      cp -p "$source_vcf.tbi" "$output_dir/"
    fi
  done
done

run_step evaluate_outputs python3 "$SRC_DIR/evaluate_outputs.py" \
  --truth "$FIXTURE_DIR/truth.json" \
  --positive-candidate "$RUN_DIR/outputs/positive/candidate/candidateSV.vcf.gz" \
  --positive-scored "$RUN_DIR/outputs/positive/scored/diploidSV.vcf.gz" \
  --reference-candidate "$RUN_DIR/outputs/reference_control/candidate/candidateSV.vcf.gz" \
  --reference-scored "$RUN_DIR/outputs/reference_control/scored/diploidSV.vcf.gz" \
  --json "$RUN_DIR/assessment.json" --tsv "$RUN_DIR/assessment.tsv"

control_status=$(python3 - "$RUN_DIR/assessment.json" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as handle:
    data = json.load(handle)
print("PASS" if data["overall_control_pass"] else "FAIL")
PY
)
positive_candidate=$(python3 - "$RUN_DIR/assessment.json" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as handle:
    data = json.load(handle)
print(str(data["outputs"]["positive_candidate"]["exact_ground_truth_deletion_emitted"]).lower())
PY
)
positive_scored=$(python3 - "$RUN_DIR/assessment.json" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as handle:
    data = json.load(handle)
print(str(data["outputs"]["positive_scored"]["exact_ground_truth_deletion_emitted"]).lower())
PY
)
reference_candidate=$(python3 - "$RUN_DIR/assessment.json" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as handle:
    data = json.load(handle)
print(str(data["outputs"]["reference_candidate"]["exact_ground_truth_deletion_emitted"]).lower())
PY
)
reference_scored=$(python3 - "$RUN_DIR/assessment.json" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as handle:
    data = json.load(handle)
print(str(data["outputs"]["reference_scored"]["exact_ground_truth_deletion_emitted"]).lower())
PY
)

cat > "$RUN_DIR/RESULT.txt" <<EOF
purpose=synthetic_engineering_positive_control_only
scientific_claims=none
job_id=$JOB_ID
node=$(hostname)
caller=Manta 1.6.0
mode=exome_depth_filter_diagnostic
reference=deterministic_synthetic_chrFixture_200000bp
positive_deletion=chrFixture:100001-100600_1based_closed_length_600bp
positive_deletion_pairs=100
reference_control_deletion_pairs=0
resource_cpus=$SLURM_CPUS_PER_TASK
resource_mem=${SLURM_MEM_PER_NODE:-unset}
positive_candidate_exact_deletion=$positive_candidate
positive_scored_exact_deletion=$positive_scored
reference_candidate_exact_deletion=$reference_candidate
reference_scored_exact_deletion=$reference_scored
control_status=$control_status
EOF
sha256sum "$0" "$SRC_DIR/generate_fixture.py" "$SRC_DIR/evaluate_outputs.py" \
  "$FIXTURE_DIR/synthetic.fa" "$FIXTURE_DIR/truth.json" \
  "$FIXTURE_DIR/positive.sam" "$FIXTURE_DIR/positive.bam" \
  "$FIXTURE_DIR/reference_control.sam" "$FIXTURE_DIR/reference_control.bam" \
  "$RUN_DIR/outputs/positive/candidate/candidateSV.vcf.gz" \
  "$RUN_DIR/outputs/positive/scored/diploidSV.vcf.gz" \
  "$RUN_DIR/outputs/reference_control/candidate/candidateSV.vcf.gz" \
  "$RUN_DIR/outputs/reference_control/scored/diploidSV.vcf.gz" \
  > "$RUN_DIR/SHA256SUMS"
mark_event CONTROL_COMPLETE "control_status=$control_status"

if [[ "$control_status" != PASS ]]; then
  echo "Synthetic control failed; see retained assessment" >&2
  exit 1
fi
