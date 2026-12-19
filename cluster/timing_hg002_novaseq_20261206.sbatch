#!/usr/bin/env bash
#SBATCH --job-name=hg002_timing
#SBATCH --partition=amd_256M
#SBATCH --account=stud
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --no-requeue
#SBATCH --chdir=/scratch/igorno-alignssl-del-pilot
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/alignment-workflow-logs/timing.%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/alignment-workflow-logs/timing.%j.err

set -Eeuo pipefail
umask 077
PILOT=/scratch/igorno-alignssl-del-pilot
SETUP="$PILOT/setup_20261205_attempt03"
[[ ${SLURM_JOB_ID:?} =~ ^[0-9]+$ && ${SLURM_CPUS_PER_TASK:?} == 8 ]]
RUN_DIR="$PILOT/timing_20261206.$SLURM_JOB_ID"
mkdir -m 700 "$RUN_DIR"
cd "$RUN_DIR"
trap 'rc=$?; printf "exit_code\t%s\n" "$rc" > exit.tsv' EXIT
pairs=1000000
printf 'stage\telapsed_seconds\n' > timing.tsv
stage() {
  local start=$SECONDS name=$1
  shift
  "$@"
  printf '%s\t%d\n' "$name" "$((SECONDS-start))" >> timing.tsv
}

FASTQ_DIR="$PILOT/fastq"
INPUT_SNAPSHOT_DIR="$RUN_DIR/input_snapshot"
REF="$SETUP/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna"
INDEX_PREFIX="$SETUP/reference/bwa_index/GCA_000001405.15_GRCh38_no_alt_analysis_set"
BWA_BIN="$SETUP/tools/bin/bwa-0.7.18"
SAMTOOLS_BIN=/home/igorno/miniconda3/envs/celllines/bin/samtools
WORKFLOW="$SETUP/workflow"
PROV="$SETUP/provenance"
IDENTITY_TOOL="$WORKFLOW/hg002_toolchain_identity_20261205.py"
ARTIFACT_TOOL="$WORKFLOW/validate_hg002_setup_artifacts_20261205.py"
sampler=sample_hg002_fastq_pairs_20261206.py
cp -- "${SLURM_SUBMIT_DIR:?}/$sampler" .
printf '%s  %s\n' \
  023828e53457e982be3898d0ad38496984e915a1b5d861e952af73261747d307 "$sampler" \
  0d78c4c8e3a8dfa8c19cade9f2a99ff32c52d826db8e3bf826bfd5443ed26c46 "$WORKFLOW/run_hg002_novaseq_alignment_20261205_attempt02.sh" > reviewed.sha256
sha256sum -c reviewed.sha256
unset PYTHONOPTIMIZE
# Capture the cluster interpreter before celllines changes PATH.
sample_python=$(command -v python3.12 || command -v python3)
export PYTHONDONTWRITEBYTECODE=1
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

[[ $(df --output=avail -B1 . | tail -1) -ge $((32 * 1024**3)) ]]
"$sample_python" -c '
import google_crc32c as crc, sys
print(sys.executable, sys.version, crc.implementation)
if crc.implementation != "c" or crc.Checksum(b"123456789").hexdigest() != b"e3069283":
    sys.exit("sampling requires native google_crc32c")
'
mkdir "$INPUT_SNAPSHOT_DIR" receipts
stage verify_and_sample "$sample_python" "$sampler" --fastq-dir "$FASTQ_DIR" \
  --pairs "$pairs" --sample-dir "$INPUT_SNAPSHOT_DIR" \
  --receipt-dir "$RUN_DIR/receipts" --report "$RUN_DIR/sample.json"
R1="$INPUT_SNAPSHOT_DIR/HG002.novaseq.pcr-free.30x.R1.first$pairs.fastq.gz"
R2="$INPUT_SNAPSHOT_DIR/HG002.novaseq.pcr-free.30x.R2.first$pairs.fastq.gz"
SNAPSHOT_SHA256="$RUN_DIR/sample.sha256"
python3 - "$pairs" "$R1" "$R2" > "$SNAPSHOT_SHA256" <<'PY'
import json, sys
report = json.load(open("sample.json"))
stats = report["sampling"]
if report["status"] != "PASS" or stats["observed_pairs"] != int(sys.argv[1]) or stats["pair_name_order"] != "PASS":
    sys.exit("invalid sample")
for mate, path in zip(("R1", "R2"), sys.argv[2:]):
    entry = report["sample_files"][mate]
    if entry["path"] != path:
        sys.exit("unexpected sample path")
    print(entry["sha256"], path, sep="  ")
PY
chmod 500 "$INPUT_SNAPSHOT_DIR"
sha256sum -c "$SNAPSHOT_SHA256"
RG=$'@RG\tID:HG002.NovaSeq.PCRfree.30x\tSM:HG002\tLB:HG002.NovaSeq.PCRfree.30x\tPL:ILLUMINA\tPU:HG002.NovaSeq.PCRfree.30x'
RG_ESCAPED=${RG//$'\t'/\\t}
COORD_BAM="$RUN_DIR/alignment.coordinate.bam"
FIXMATE_COORD_BAM="$RUN_DIR/alignment.fixmate.coordinate.bam"
FINAL_BAM="$RUN_DIR/timing.first$pairs.markdup.bam"
TMP="$RUN_DIR/tmp"
mkdir -m 700 "$TMP"
bwa_sort() {
"$BWA_BIN" mem -t 6 -R "$RG_ESCAPED" "$INDEX_PREFIX" "$R1" "$R2" \
  2> "$RUN_DIR/bwa_mem.stderr.log" \
  | "$SAMTOOLS_BIN" sort -@ 1 -m 1G -T "$TMP/initial-sort" \
      -O BAM -o "$COORD_BAM" -
}
stage bwa_sort bwa_sort
(cd "$INPUT_SNAPSHOT_DIR" && sha256sum --check "$SNAPSHOT_SHA256")
"$SAMTOOLS_BIN" quickcheck -v "$COORD_BAM"
fixmate_sort() {
"$SAMTOOLS_BIN" collate -@ 1 -u -O -T "$TMP/collate" "$COORD_BAM" \
  | "$SAMTOOLS_BIN" fixmate -@ 1 -m - - \
  | "$SAMTOOLS_BIN" sort -@ 1 -m 1G -T "$TMP/fixmate-sort" \
      -O BAM -o "$FIXMATE_COORD_BAM" -
}
stage fixmate_sort fixmate_sort
"$SAMTOOLS_BIN" quickcheck -v "$FIXMATE_COORD_BAM"
rm -- "$COORD_BAM"
markdup() {
"$SAMTOOLS_BIN" markdup -@ 1 -T "$TMP/markdup" \
  -f "$RUN_DIR/markdup_metrics.txt" "$FIXMATE_COORD_BAM" "$FINAL_BAM"
}
stage markdup markdup
"$SAMTOOLS_BIN" quickcheck -v "$FINAL_BAM"
index_qc() {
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
}
stage index_qc index_qc
[[ $("$SAMTOOLS_BIN" view -c -F 0x900 "$FINAL_BAM") == "$((2*pairs))" ]]
rm -- "$FIXMATE_COORD_BAM"
sha256sum "$FINAL_BAM" "$FINAL_BAM.bai" sample.json sample.sha256 receipts/* \
  timing.tsv markdup_metrics.txt flagstat.txt idxstats.txt header.sam.txt \
  toolchain_runtime_check.json reviewed.sha256 > outputs.sha256
sha256sum -c outputs.sha256
