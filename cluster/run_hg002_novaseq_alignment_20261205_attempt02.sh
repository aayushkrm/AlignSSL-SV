#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

PILOT=/scratch/igorno-alignssl-del-pilot
SETUP=${HG002_SETUP_DIR:?HG002_SETUP_DIR is required}
RUN_DIR=${RUN_DIR:?set RUN_DIR in the sbatch wrapper}
FASTQ_DIR="$PILOT/fastq"
INPUT_SNAPSHOT_DIR="$RUN_DIR/input_snapshot"
REF="$SETUP/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna"
INDEX_PREFIX="$SETUP/reference/bwa_index/GCA_000001405.15_GRCh38_no_alt_analysis_set"
BWA_BIN="$SETUP/tools/bin/bwa-0.7.18"
SAMTOOLS_BIN=/home/igorno/miniconda3/envs/celllines/bin/samtools
WORKFLOW="$SETUP/workflow"
PROV="$SETUP/provenance"
VALIDATOR="$WORKFLOW/validate_hg002_novaseq_fastq_receipts_attempt02.py"
PAIR_CHECKER_SOURCE="$WORKFLOW/check_hg002_fastq_pairs_20261205_attempt02.c"
IDENTITY_TOOL="$WORKFLOW/hg002_toolchain_identity_20261205.py"
ARTIFACT_TOOL="$WORKFLOW/validate_hg002_setup_artifacts_20261205.py"
PAIR_CHECKER="$RUN_DIR/check_hg002_fastq_pairs_20261205"

case "$SETUP" in
  "$PILOT"/setup_20261205_attempt[0-9][0-9]) ;;
  *) echo "HG002_SETUP_DIR must be a dedicated setup_20261205_attemptNN directory: $SETUP" >&2; exit 2 ;;
esac
case "$RUN_DIR" in
  "$SETUP"/alignment/runs/*) ;;
  *) echo "RUN_DIR is outside this setup attempt's alignment/runs directory: $RUN_DIR" >&2; exit 2 ;;
esac
[[ -d "$RUN_DIR" ]]
[[ -f "$RUN_DIR/run_owner.tsv" && -f "$RUN_DIR/job_metadata.tsv" ]]
grep -Fxq $'job_id\t'"${SLURM_JOB_ID:?Slurm job id is required}" "$RUN_DIR/run_owner.tsv"
for path in "$RUN_DIR/run_status.tsv" "$RUN_DIR/run_status.tsv.part"; do
  [[ ! -e "$path" && ! -L "$path" ]] || { echo "run state already exists: $path" >&2; exit 3; }
done
while IFS= read -r entry; do
  case "$entry" in
    run_owner.tsv|job_metadata.tsv) ;;
    *) echo "run directory contains an unexpected entry before runner start: $entry" >&2; exit 3 ;;
  esac
done < <(find "$RUN_DIR" -mindepth 1 -maxdepth 1 -printf '%f\n' | sort)

started=$(date -u +%Y-%m-%dT%H:%M:%SZ)
printf 'RUNNING\t%s\t%s\n' "$SLURM_JOB_ID" "$started" > "$RUN_DIR/run_status.tsv"
finish() {
  rc=$?
  trap - EXIT
  ended=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  if (( rc == 0 )); then state=COMPLETE; else state=FAILED; fi
  printf '%s\t%s\t%s\t%s\n' "$SLURM_JOB_ID" "$state" "$rc" "$ended" >> "$RUN_DIR/run_status.tsv"
  return "$rc"
}
trap finish EXIT

[[ -f "$PROV/setup_manifest.json" && -f "$PROV/artifact_sha256sums.txt" ]]
[[ -f "$PROV/workflow_sha256sums.txt" && -f "$PROV/toolchain_runtime_identity.json" ]]
(cd "$SETUP" && sha256sum --check provenance/workflow_sha256sums.txt)
python3 "$ARTIFACT_TOOL" verify-status --setup-dir "$SETUP"
python3 "$ARTIFACT_TOOL" verify \
  --setup-dir "$SETUP" \
  --manifest "$PROV/artifact_sha256sums.txt"

source /home/igorno/miniconda3/etc/profile.d/conda.sh
conda activate celllines
[[ "$CONDA_PREFIX" == /home/igorno/miniconda3/envs/celllines ]]
[[ "$(command -v samtools)" == "$SAMTOOLS_BIN" ]]
export PYTHONPATH="$PILOT/python${PYTHONPATH:+:$PYTHONPATH}"
PYTHON3=$(command -v python3)
CC_BIN=$(command -v cc)

[[ -x "$BWA_BIN" && -s "$REF" && -s "$REF.fai" ]]
for ext in amb ann bwt pac sa; do [[ -s "$INDEX_PREFIX.$ext" ]]; done
python3 - "$PROV/setup_manifest.json" <<'PY'
import json, sys
p = json.load(open(sys.argv[1], encoding="utf-8"))
assert p.get("schema_version") == 3 and p.get("status") == "PREPARED"
assert p["reference"]["assembly_accession"] == "GCA_000001405.15"
assert p["reference"]["official_compressed_md5"] == "a08035b6a6e31780e96a34008ff21bd6"
assert p["bwa"]["tag"] == "v0.7.18"
assert p["bwa"]["commit"] == "79b230de48c74156f9d3c26795a360fc5a2d5d3b"
assert p["samtools"]["version_line"] == "samtools 1.24"
assert p["runtime"]["google_crc32c"]["version"]
PY

python3 "$IDENTITY_TOOL" verify \
  --manifest "$PROV/toolchain_runtime_identity.json" \
  --bwa "$BWA_BIN" --samtools "$SAMTOOLS_BIN" --cc "$CC_BIN" --python3 "$PYTHON3" \
  --python-module google_crc32c \
  --output "$RUN_DIR/toolchain_runtime_check.json"

"$SAMTOOLS_BIN" --version > "$RUN_DIR/samtools.version.txt"
expected_samtools_version=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["samtools"]["version_line"])' "$PROV/setup_manifest.json")
grep -Fxq "$expected_samtools_version" "$RUN_DIR/samtools.version.txt"
set +e
"$BWA_BIN" > "$RUN_DIR/bwa.version.txt" 2>&1
set -e
expected_bwa_version=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["bwa"]["version_line"])' "$PROV/setup_manifest.json")
grep -Fxq "$expected_bwa_version" "$RUN_DIR/bwa.version.txt"

available_bytes=$(df --output=avail -B1 "$PILOT" | tail -n 1 | tr -d ' ')
minimum_bytes=$((300 * 1024 * 1024 * 1024))
if (( available_bytes < minimum_bytes )); then
  echo "need at least 300 GiB free before the FASTQ snapshot; available=${available_bytes} bytes" >&2
  exit 4
fi
THREADS=${SLURM_CPUS_PER_TASK:-8}
if (( THREADS != 8 )); then
  echo "workflow resource contract is 8 CPUs; allocation has $THREADS" >&2
  exit 5
fi

cc --version > "$RUN_DIR/cc.version.txt"
expected_cc_version=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["runtime"]["cc_version_line"])' "$PROV/setup_manifest.json")
grep -Fxq "$expected_cc_version" "$RUN_DIR/cc.version.txt"
cc -std=c11 -O2 -Wall -Wextra -Werror "$PAIR_CHECKER_SOURCE" -lz -o "$PAIR_CHECKER"
python3 "$IDENTITY_TOOL" describe-binary \
  --binary "$PAIR_CHECKER" --output "$RUN_DIR/pair_checker_identity.json"

R1="$INPUT_SNAPSHOT_DIR/HG002.novaseq.pcr-free.30x.R1.fastq.gz"
R2="$INPUT_SNAPSHOT_DIR/HG002.novaseq.pcr-free.30x.R2.fastq.gz"
python3 "$VALIDATOR" \
  --fastq-dir "$FASTQ_DIR" \
  --snapshot-dir "$INPUT_SNAPSHOT_DIR" \
  --pair-checker "$PAIR_CHECKER" \
  --output "$RUN_DIR/input_receipt_validation.json"

SNAPSHOT_SHA256="$RUN_DIR/input_snapshot.sha256"
SNAPSHOT_FILES=(
  "$(basename "$R1")"
  "$(basename "$R2")"
  "$(basename "$R1").receipt.json"
  "$(basename "$R2").receipt.json"
)
(cd "$INPUT_SNAPSHOT_DIR" && sha256sum "${SNAPSHOT_FILES[@]}" > "$SNAPSHOT_SHA256")
(cd "$INPUT_SNAPSHOT_DIR" && sha256sum --check "$SNAPSHOT_SHA256")
python3 "$VALIDATOR" \
  --verify-snapshot-manifest \
  --report "$RUN_DIR/input_receipt_validation.json" \
  --manifest "$SNAPSHOT_SHA256"

python_version=$(python3 --version 2>&1)
crc32c_package_version=$(python3 -c 'from importlib.metadata import version; print(version("google-crc32c"))')
BWA_SHA256=$(sha256sum "$BWA_BIN" | awk '{print $1}')
SAMTOOLS_SHA256=$(sha256sum "$SAMTOOLS_BIN" | awk '{print $1}')
PAIR_SOURCE_SHA256=$(sha256sum "$PAIR_CHECKER_SOURCE" | awk '{print $1}')
PAIR_BINARY_SHA256=$(sha256sum "$PAIR_CHECKER" | awk '{print $1}')
RG=$'@RG\tID:HG002.NovaSeq.PCRfree.30x\tSM:HG002\tLB:HG002.NovaSeq.PCRfree.30x\tPL:ILLUMINA\tPU:HG002.NovaSeq.PCRfree.30x'
RG_ESCAPED=${RG//$'\t'/\\t}
COORD_BAM="$RUN_DIR/alignment.coordinate.bam"
FIXMATE_COORD_BAM="$RUN_DIR/alignment.fixmate.coordinate.bam"
FINAL_BAM="$RUN_DIR/HG002.novaseq.pcr-free.30x.GRCh38_no_alt_analysis_set.bwa0.7.18.markdup.bam"
TMP="$RUN_DIR/tmp"
mkdir -m 700 "$TMP"

cat > "$RUN_DIR/run_metadata.tsv" <<EOF
sample=HG002
input=Google Health PCR-free NovaSeq 2x151; generations are in input_receipt_validation.json
reference_accession=GCA_000001405.15
reference_path=$REF
reference_sha256=$(sha256sum "$REF" | awk '{print $1}')
input_source_fastq_dir=$FASTQ_DIR
input_snapshot_dir=$INPUT_SNAPSHOT_DIR
input_snapshot_sha256_manifest=$SNAPSHOT_SHA256
input_snapshot_policy=copy_then_receipt_crc32c_sha256_and_pair_validation; read-only files and directory; sha256 checked before and after BWA
bwa_version=$expected_bwa_version
bwa_binary_sha256=$BWA_SHA256
bwa_index_command=$BWA_BIN index -a bwtsw -p $INDEX_PREFIX $REF
bwa_mem_command=$BWA_BIN mem -t 6 -R '<fixed read group>' $INDEX_PREFIX R1.fastq.gz R2.fastq.gz
samtools_version=$expected_samtools_version
samtools_binary_sha256=$SAMTOOLS_SHA256
runtime_library_identity=toolchain_runtime_check.json
python_version=$python_version
google_crc32c_version=$crc32c_package_version
pair_checker_source_sha256=$PAIR_SOURCE_SHA256
pair_checker_binary_sha256=$PAIR_BINARY_SHA256
pair_checker_runtime_identity=pair_checker_identity.json
pair_checker_contract=streaming_record_count_and_normalized_mate_name_order
samtools_pipeline=coordinate sort; collate; fixmate -m; coordinate sort; markdup; BAI index
duplicate_marking=mark only; template-coordinate selection; optical-distance option unset
read_group_escaped=$RG_ESCAPED
slurm_job_id=${SLURM_JOB_ID:-unknown}
slurm_node=${SLURMD_NODENAME:-unknown}
slurm_cpus=$THREADS
slurm_mem_mb=${SLURM_MEM_PER_NODE:-unknown}
started_utc=$started
scratch_free_bytes_before_run=$available_bytes
EOF

set -o pipefail
"$BWA_BIN" mem -t 6 -R "$RG_ESCAPED" "$INDEX_PREFIX" "$R1" "$R2" \
  2> "$RUN_DIR/bwa_mem.stderr.log" \
  | "$SAMTOOLS_BIN" sort -@ 1 -m 1G -T "$TMP/initial-sort" \
      -O BAM -o "$COORD_BAM" -
(cd "$INPUT_SNAPSHOT_DIR" && sha256sum --check "$SNAPSHOT_SHA256")
"$SAMTOOLS_BIN" quickcheck -v "$COORD_BAM"

"$SAMTOOLS_BIN" collate -@ 1 -u -O -T "$TMP/collate" "$COORD_BAM" \
  | "$SAMTOOLS_BIN" fixmate -@ 1 -m - - \
  | "$SAMTOOLS_BIN" sort -@ 1 -m 1G -T "$TMP/fixmate-sort" \
      -O BAM -o "$FIXMATE_COORD_BAM" -
"$SAMTOOLS_BIN" quickcheck -v "$FIXMATE_COORD_BAM"
rm -- "$COORD_BAM"

"$SAMTOOLS_BIN" markdup -@ 1 -T "$TMP/markdup" \
  -f "$RUN_DIR/markdup_metrics.txt" "$FIXMATE_COORD_BAM" "$FINAL_BAM"
"$SAMTOOLS_BIN" quickcheck -v "$FINAL_BAM"
"$SAMTOOLS_BIN" index -@ 1 "$FINAL_BAM" "$FINAL_BAM.bai"
"$SAMTOOLS_BIN" flagstat -@ 1 "$FINAL_BAM" > "$RUN_DIR/flagstat.txt"
"$SAMTOOLS_BIN" idxstats "$FINAL_BAM" > "$RUN_DIR/idxstats.txt"
"$SAMTOOLS_BIN" view -H "$FINAL_BAM" > "$RUN_DIR/header.sam.txt"

expected_rg_count=$(grep -c '^@RG' "$RUN_DIR/header.sam.txt" || true)
[[ "$expected_rg_count" -eq 1 ]]
grep -F -x -- "$RG" "$RUN_DIR/header.sam.txt"
awk -F '\t' '$1 == "@HD" { for (i=2; i<=NF; i++) if ($i == "SO:coordinate") found=1 } END { exit !found }' \
  "$RUN_DIR/header.sam.txt"
"$SAMTOOLS_BIN" quickcheck -v "$FINAL_BAM"

sha256sum "$FINAL_BAM" "$FINAL_BAM.bai" \
  "$RUN_DIR/markdup_metrics.txt" "$RUN_DIR/input_receipt_validation.json" \
  "$SNAPSHOT_SHA256" \
  "$RUN_DIR/toolchain_runtime_check.json" "$RUN_DIR/pair_checker_identity.json" \
  > "$RUN_DIR/core_outputs.sha256"
rm -- "$FIXMATE_COORD_BAM"
rm -rf -- "$TMP"
printf '%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  "$(stat -c %s "$FINAL_BAM")" "$FINAL_BAM" >> "$RUN_DIR/run_status.tsv"

