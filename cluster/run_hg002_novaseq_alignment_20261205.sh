#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

PILOT=/scratch/igorno-alignssl-del-pilot
SETUP="$PILOT/setup_20261205"
FASTQ_DIR="$PILOT/fastq"
REF="$SETUP/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna"
INDEX_PREFIX="$SETUP/reference/bwa_index/GCA_000001405.15_GRCh38_no_alt_analysis_set"
BWA_BIN="$SETUP/tools/bin/bwa-0.7.18"
VALIDATOR="$SETUP/workflow/validate_hg002_novaseq_fastq_receipts.py"
SAMTOOLS_BIN=/home/igorno/miniconda3/envs/celllines/bin/samtools
RUN_DIR=${RUN_DIR:?set RUN_DIR in the sbatch wrapper}

case "$RUN_DIR" in
  "$SETUP"/alignment/runs/*) ;;
  *) echo "RUN_DIR is outside the dedicated fresh run root: $RUN_DIR" >&2; exit 2 ;;
esac
[[ -d "$RUN_DIR" ]]
if find "$RUN_DIR" -mindepth 1 -maxdepth 1 -print -quit | grep -q .; then
  echo "run directory is not empty; refusing to overwrite: $RUN_DIR" >&2
  exit 3
fi

started=$(date -u +%Y-%m-%dT%H:%M:%SZ)
printf 'RUNNING\t%s\t%s\n' "${SLURM_JOB_ID:-unknown}" "$started" > "$RUN_DIR/run_status.tsv"
finish() {
  rc=$?
  ended=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  if (( rc == 0 )); then state=COMPLETE; else state=FAILED; fi
  printf '%s\t%s\t%s\t%s\n' "${SLURM_JOB_ID:-unknown}" "$state" "$rc" "$ended" >> "$RUN_DIR/run_status.tsv"
}
trap finish EXIT

[[ -f "$SETUP/provenance/setup_manifest.json" ]]
[[ -f "$SETUP/provenance/artifact_sha256sums.txt" ]]
(cd "$SETUP" && sha256sum --check provenance/artifact_sha256sums.txt)
python3 - "$SETUP/provenance/setup_manifest.json" <<'PY'
import json, sys
p = json.load(open(sys.argv[1], encoding="utf-8"))
assert p.get("status") == "COMPLETE", "reference/tool setup is incomplete"
assert p["reference"]["assembly_accession"] == "GCA_000001405.15"
assert p["reference"]["official_compressed_md5"] == "a08035b6a6e31780e96a34008ff21bd6"
assert p["bwa"]["tag"] == "v0.7.18"
assert p["bwa"]["commit"] == "79b230de48c74156f9d3c26795a360fc5a2d5d3b"
assert "0.7.18-r1243" in p["bwa"]["version_line"]
assert p["samtools"]["version_line"] == "samtools 1.24"
PY

[[ -x "$BWA_BIN" && -s "$REF" && -s "$REF.fai" ]]
for ext in amb ann bwt pac sa; do [[ -s "$INDEX_PREFIX.$ext" ]]; done

source /home/igorno/miniconda3/etc/profile.d/conda.sh
conda activate celllines
[[ "$(command -v samtools)" == "$SAMTOOLS_BIN" ]]
export PYTHONPATH="$PILOT/python${PYTHONPATH:+:$PYTHONPATH}"
python_version=$(python3 --version 2>&1)
crc32c_package_version=$(python3 -c 'from importlib.metadata import version; print(version("google-crc32c"))')
"$SAMTOOLS_BIN" --version > "$RUN_DIR/samtools.version.txt"
grep -Fxq 'samtools 1.24' "$RUN_DIR/samtools.version.txt"
set +e
"$BWA_BIN" > "$RUN_DIR/bwa.version.txt" 2>&1
set -e
grep -Fq 'Version: 0.7.18-r1243' "$RUN_DIR/bwa.version.txt"
python3 -c 'import google_crc32c' 

available_bytes=$(df --output=avail -B1 "$PILOT" | tail -n 1 | tr -d ' ')
minimum_bytes=$((250 * 1024 * 1024 * 1024))
if (( available_bytes < minimum_bytes )); then
  echo "need at least 250 GiB free scratch; available=${available_bytes} bytes" >&2
  exit 4
fi

THREADS=${SLURM_CPUS_PER_TASK:-8}
if (( THREADS != 8 )); then
  echo "prepared resource contract is 8 CPUs; allocation has $THREADS" >&2
  exit 5
fi
R1="$FASTQ_DIR/HG002.novaseq.pcr-free.30x.R1.fastq.gz"
R2="$FASTQ_DIR/HG002.novaseq.pcr-free.30x.R2.fastq.gz"
PYTHONPATH="$PILOT/python${PYTHONPATH:+:$PYTHONPATH}" \
  python3 "$VALIDATOR" --fastq-dir "$FASTQ_DIR" \
    --output "$RUN_DIR/input_receipt_validation.json"

TMP="$RUN_DIR/tmp"
mkdir -m 700 "$TMP"
RG=$'@RG\tID:HG002.NovaSeq.PCRfree.30x\tSM:HG002\tLB:HG002.NovaSeq.PCRfree.30x\tPL:ILLUMINA\tPU:HG002.NovaSeq.PCRfree.30x'
RG_ESCAPED=${RG//$'\t'/\\t}
COORD_BAM="$RUN_DIR/alignment.coordinate.bam"
FIXMATE_COORD_BAM="$RUN_DIR/alignment.fixmate.coordinate.bam"
FINAL_BAM="$RUN_DIR/HG002.novaseq.pcr-free.30x.GRCh38_no_alt_analysis_set.bwa0.7.18.markdup.bam"

cat > "$RUN_DIR/run_metadata.tsv" <<EOF
sample=HG002
input=Google Health PCR-free NovaSeq 2x151; generations are in input_receipt_validation.json
reference_accession=GCA_000001405.15
reference_path=$REF
bwa_version=0.7.18-r1243
bwa_index_command=$BWA_BIN index -a bwtsw -p $INDEX_PREFIX $REF
bwa_mem_command=$BWA_BIN mem -t 6 -R '<fixed read group>' $INDEX_PREFIX R1.fastq.gz R2.fastq.gz
samtools_version=1.24
python_version=$python_version
google_crc32c_version=$crc32c_package_version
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
"$BWA_BIN" mem -t 6 -R "$RG" "$INDEX_PREFIX" "$R1" "$R2" \
  2> "$RUN_DIR/bwa_mem.stderr.log" \
  | "$SAMTOOLS_BIN" sort -@ 1 -m 1G -T "$TMP/initial-sort" \
      -O BAM -o "$COORD_BAM" -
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
  > "$RUN_DIR/core_outputs.sha256"
rm -- "$FIXMATE_COORD_BAM"
rm -rf -- "$TMP"
printf '%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  "$(stat -c %s "$FINAL_BAM")" "$FINAL_BAM" >> "$RUN_DIR/run_status.tsv"
