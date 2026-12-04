#!/usr/bin/env bash
#SBATCH --job-name=alignssl-manta-sig53diag
#SBATCH --account=stud
#SBATCH --partition=debug
#SBATCH --chdir=/scratch/igorno-alignssl_manta_sig53_diag_20261205
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:15:00
#SBATCH --output=/scratch/igorno-alignssl_manta_sig53_diag_20261205/logs/slurm-%j.out
#SBATCH --error=/scratch/igorno-alignssl_manta_sig53_diag_20261205/logs/slurm-%j.err
#SBATCH --export=ALL

# Engineering-only Manta/Singularity startup diagnostic.
# It creates a deterministic synthetic reference and SAM/BAM on the cluster.
# It does not read or transfer project or scientific data.

set -Eeuo pipefail
umask 022

readonly ROOT=/scratch/igorno-alignssl_manta_sig53_diag_20261205
readonly IMAGE=/home/igorno/alignssl_restart_20260922/tools/manta-1.6.0--py27h9948957_6.sif
readonly BIOINFO_BIN=/home/igorno/miniconda3/envs/bioinfo/bin
readonly JOB_ID=${SLURM_JOB_ID:-unknown}
readonly EVENT_FILE="$ROOT/logs/events_${JOB_ID}.tsv"
readonly RUN_DIR="$ROOT/runs/$JOB_ID"

log_event() {
  local record
  printf -v record '%s\t%s\tjob_id=%s\tstep_id=%s\tpid=%s\tnode=%s\t%s' \
    "$(date -u '+%Y-%m-%dT%H:%M:%S.%NZ')" "$1" "$JOB_ID" \
    "${SLURM_STEP_ID:-batch}" "$$" "$(hostname)" "${2:-}"
  printf '%s\n' "$record"
  printf '%s\n' "$record" >> "$EVENT_FILE"
}

mark_event() {
  local marker="$1"
  log_event "$marker" "${2:-}"
  if [[ -d "$RUN_DIR" ]]; then
    printf '%s\n' "$marker" > "$RUN_DIR/.last_marker.$$"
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

on_signal() {
  local signal_name="$1"
  local exit_code="$2"
  trap - RTMIN+19 TERM INT HUP USR1 USR2
  log_event SIGNAL_RECEIVED "signal=$signal_name mapped_exit=$exit_code"
  exit "$exit_code"
}

on_exit() {
  local rc=$?
  trap - EXIT
  log_event SCRIPT_EXIT "status=$rc"
  if [[ -d "$RUN_DIR" ]]; then
    printf 'exit_status=%s\nended_utc=%s\n' "$rc" \
      "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" > "$RUN_DIR/exit-status.txt"
    if [[ "$rc" -ne 0 ]]; then
      cat > "$RUN_DIR/result.txt" <<EOF
purpose=engineering_fixture_only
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
trap 'on_signal TERM 143' TERM
trap 'on_signal INT 130' INT
trap 'on_signal HUP 129' HUP
trap 'on_signal USR1 138' USR1
trap 'on_signal USR2 140' USR2
trap 'on_signal RTMIN+19 181' RTMIN+19

log_event SCRIPT_ENTERED \
  "cpus=${SLURM_CPUS_PER_TASK:-unset} nodes=${SLURM_JOB_NUM_NODES:-unset} gpu=${SLURM_GPUS_ON_NODE:-0}"
mark_event SIGNAL_TRAPS_INSTALLED "signal_53=RTMIN+19"

: "${SLURM_JOB_ID:?SLURM_JOB_ID is required}"
: "${SLURM_CPUS_PER_TASK:?SLURM_CPUS_PER_TASK is required}"
: "${SLURM_JOB_NUM_NODES:?SLURM_JOB_NUM_NODES is required}"
[[ "$SLURM_CPUS_PER_TASK" == 1 ]]
[[ "$SLURM_JOB_NUM_NODES" == 1 ]]
[[ "${SLURM_GPUS_ON_NODE:-0}" == 0 ]]
[[ -x "$BIOINFO_BIN/samtools" ]]
[[ -r "$IMAGE" ]]
mkdir -p "$RUN_DIR/fixture" "$RUN_DIR/manta"

mark_event ALLOCATION_ACCEPTED \
  "partition=${SLURM_JOB_PARTITION:-unset} cpus=$SLURM_CPUS_PER_TASK mem=${SLURM_MEM_PER_NODE:-unset}"

env | LC_ALL=C sort | awk '/^SLURM_/' > "$RUN_DIR/slurm-environment.txt"
uname -a > "$RUN_DIR/uname.txt"
cat /proc/self/cgroup > "$RUN_DIR/cgroup.txt"
grep -E '^(MemTotal|MemAvailable):' /proc/meminfo > "$RUN_DIR/memory-info.txt"
scontrol show job --oneliner "$SLURM_JOB_ID" > "$RUN_DIR/scontrol-job.txt" 2>&1
sha256sum "$0" "$IMAGE" > "$RUN_DIR/source-image.sha256"
"$BIOINFO_BIN/samtools" --version > "$RUN_DIR/samtools-version.txt"
singularity --version > "$RUN_DIR/singularity-version.txt" 2>&1
mark_event RUNTIME_METADATA_CAPTURED "script_image_slurm_and_tool_versions_saved"

readonly FIXTURE_DIR="$RUN_DIR/fixture"
python3 - "$FIXTURE_DIR" <<'PY'
from pathlib import Path
import random
import sys

out = Path(sys.argv[1])
rng = random.Random(53053)
reference = ''.join(rng.choices('ACGT', k=1_000_000))
with (out / 'synthetic.fa').open('w', encoding='ascii') as handle:
    handle.write('>chrFixture synthetic_engineering_fixture=true\n')
    for offset in range(0, len(reference), 80):
        handle.write(reference[offset:offset + 80] + '\n')

def reverse_complement(sequence):
    return sequence.translate(str.maketrans('ACGT', 'TGCA'))[::-1]

sam = out / 'synthetic.sam'
with sam.open('w', encoding='ascii') as handle:
    handle.write('@HD\tVN:1.6\tSO:unsorted\n')
    handle.write('@SQ\tSN:chrFixture\tLN:1000000\n')
    handle.write('@RG\tID:synthetic\tSM:synthetic\tPL:ILLUMINA\tLB:fixture\n')
    for index in range(128):
        left = 10_000 + index * 1_000
        right = left + 220
        left_seq = reference[left:left + 100]
        right_seq = reverse_complement(reference[right:right + 100])
        name = f'fixture_pair_{index:03d}'
        quality = 'I' * 100
        handle.write(
            f'{name}\t99\tchrFixture\t{left + 1}\t60\t100M\t=\t{right + 1}\t320\t'
            f'{left_seq}\t{quality}\tRG:Z:synthetic\tNM:i:0\tMD:Z:100\n'
        )
        handle.write(
            f'{name}\t147\tchrFixture\t{right + 1}\t60\t100M\t=\t{left + 1}\t-320\t'
            f'{right_seq}\t{quality}\tRG:Z:synthetic\tNM:i:0\tMD:Z:100\n'
        )
PY

"$BIOINFO_BIN/samtools" faidx "$FIXTURE_DIR/synthetic.fa"
"$BIOINFO_BIN/samtools" view -b -o "$FIXTURE_DIR/unsorted.bam" "$FIXTURE_DIR/synthetic.sam"
"$BIOINFO_BIN/samtools" sort -@ 1 -o "$FIXTURE_DIR/synthetic.bam" "$FIXTURE_DIR/unsorted.bam"
"$BIOINFO_BIN/samtools" index "$FIXTURE_DIR/synthetic.bam"
"$BIOINFO_BIN/samtools" quickcheck -v "$FIXTURE_DIR/synthetic.bam"
"$BIOINFO_BIN/samtools" flagstat "$FIXTURE_DIR/synthetic.bam" > "$FIXTURE_DIR/flagstat.txt"
sha256sum "$FIXTURE_DIR/synthetic.fa" "$FIXTURE_DIR/synthetic.fa.fai" \
  "$FIXTURE_DIR/synthetic.sam" "$FIXTURE_DIR/synthetic.bam" \
  "$FIXTURE_DIR/synthetic.bam.bai" > "$RUN_DIR/fixture.sha256"
mark_event SYNTHETIC_FIXTURE_READY \
  "reference_bp=1000000 read_pairs=128 bam_bytes=$(stat -c %s "$FIXTURE_DIR/synthetic.bam")"

run_step() {
  local label="$1"
  shift
  local -a pipeline_status
  mark_event STEP_STARTED "name=$label argv0=${1:-unset}"
  trap - ERR
  set +e
  "$@" 2>&1 | tee "$RUN_DIR/$label.log"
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

run_step manta_version singularity exec --bind /scratch:/scratch \
  "$IMAGE" configManta.py --version
run_step manta_config singularity exec --bind /scratch:/scratch \
  "$IMAGE" configManta.py \
  --bam "$FIXTURE_DIR/synthetic.bam" \
  --referenceFasta "$FIXTURE_DIR/synthetic.fa" \
  --runDir "$RUN_DIR/manta_run"
run_step manta_workflow singularity exec --bind /scratch:/scratch \
  "$IMAGE" python "$RUN_DIR/manta_run/runWorkflow.py" -m local -j 1

readonly VARIANT_DIR="$RUN_DIR/manta_run/results/variants"
for vcf_name in candidateSV.vcf.gz diploidSV.vcf.gz; do
  vcf="$VARIANT_DIR/$vcf_name"
  [[ -s "$vcf" ]]
  gzip -t "$vcf"
  records=$(gzip -cd "$vcf" | awk '
    /^#CHROM/ { header = 1 }
    !/^#/ { count++ }
    END { if (!header) exit 2; print count + 0 }
  ')
  printf '%s\trecords=%s\n' "$vcf_name" "$records" >> "$RUN_DIR/vcf-checks.tsv"
done

cat > "$RUN_DIR/result.txt" <<EOF
purpose=engineering_fixture_only
scientific_claims=none
job_id=$SLURM_JOB_ID
node=$(hostname)
caller=Manta 1.6.0
reference=deterministic_synthetic_chrFixture_1000000bp
read_pairs=128
resource_cpus=$SLURM_CPUS_PER_TASK
resource_mem=${SLURM_MEM_PER_NODE:-unset}
status=PASS
EOF
sha256sum "$0" "$IMAGE" "$FIXTURE_DIR/synthetic.fa" \
  "$FIXTURE_DIR/synthetic.bam" "$FIXTURE_DIR/synthetic.bam.bai" \
  "$VARIANT_DIR/candidateSV.vcf.gz" "$VARIANT_DIR/diploidSV.vcf.gz" \
  > "$RUN_DIR/SHA256SUMS"
mark_event DIAGNOSTIC_PASS "synthetic_manta_outputs_present_and_gzip_valid"
