#!/usr/bin/env bash
#SBATCH --job-name=hg002_ref_tools
#SBATCH --partition=amd_256M
#SBATCH --account=stud
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=08:00:00
#SBATCH --no-requeue
#SBATCH --chdir=/scratch/igorno-alignssl-del-pilot
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/setup_20261205/logs/prereq.%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/setup_20261205/logs/prereq.%j.err

set -Eeuo pipefail
umask 077

WORK=/scratch/igorno-alignssl-del-pilot
SETUP="$WORK/setup_20261205"
REF_DIR="$SETUP/reference"
TOOLS_DIR="$SETUP/tools"
PROV="$SETUP/provenance"
NCBI_BASE=https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38
FASTA_REL=seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz
FASTA_URL="$NCBI_BASE/$FASTA_REL"
MANIFEST_URL="$NCBI_BASE/md5checksums.txt"
EXPECTED_MD5=a08035b6a6e31780e96a34008ff21bd6
EXPECTED_COMPRESSED_BYTES=872949833
EXPECTED_BWA_COMMIT=79b230de48c74156f9d3c26795a360fc5a2d5d3b
FASTA_GZ="$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz"
FASTA="$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna"
INDEX_DIR="$REF_DIR/bwa_index"
INDEX_PREFIX="$INDEX_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set"
BWA_SOURCE="$TOOLS_DIR/bwa-0.7.18-source"
BWA_BIN="$TOOLS_DIR/bin/bwa-0.7.18"
SAMTOOLS_BIN=/home/igorno/miniconda3/envs/celllines/bin/samtools

[[ -d "$SETUP" && -d "$REF_DIR" && -d "$TOOLS_DIR" && -d "$PROV" ]]
exec 9>"$SETUP/setup.lock"
flock -n 9 || { echo "another setup process holds $SETUP/setup.lock" >&2; exit 73; }

if [[ -f "$PROV/setup_manifest.json" && -f "$PROV/artifact_sha256sums.txt" ]]; then
  (cd "$SETUP" && sha256sum -c provenance/artifact_sha256sums.txt)
  echo "Pinned reference and toolchain already pass their retained checksums."
  exit 0
fi
if [[ -e "$PROV/setup_manifest.json" || -e "$PROV/artifact_sha256sums.txt" ]]; then
  echo "Incomplete setup manifest/checksum pair; preserving files and refusing replay." >&2
  exit 74
fi

STARTED_UTC=$(date -u +%Y-%m-%dT%H:%M:%SZ)
STARTED_EPOCH=$(date +%s)
printf 'RUNNING\t%s\t%s\n' "${SLURM_JOB_ID:-unknown}" "$STARTED_UTC" > "$SETUP/setup_status.tsv"
finish() {
  rc=$?
  ended=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  if (( rc == 0 )); then state=COMPLETE; else state=FAILED; fi
  printf '%s\t%s\t%s\t%s\n' "${SLURM_JOB_ID:-unknown}" "$state" "$rc" "$ended" >> "$SETUP/setup_attempts.tsv"
  printf '%s\t%s\t%s\t%s\n' "$state" "$rc" "${SLURM_JOB_ID:-unknown}" "$ended" > "$SETUP/setup_status.tsv"
}
trap finish EXIT

[[ -w "$SETUP" ]]
df -h "$SETUP" > "$PROV/scratch_df_before.txt"
hostname > "$PROV/setup_hostname.txt"
uname -a > "$PROV/setup_uname.txt"
gcc --version > "$PROV/gcc.version.txt"
make --version > "$PROV/make.version.txt"
git --version > "$PROV/git.version.txt"
curl --version > "$PROV/curl.version.txt"
pigz --version > "$PROV/pigz.version.txt" 2>&1

source /home/igorno/miniconda3/etc/profile.d/conda.sh
conda activate celllines
[[ "$CONDA_PREFIX" == /home/igorno/miniconda3/envs/celllines ]]
[[ "$(command -v samtools)" == "$SAMTOOLS_BIN" ]]
"$SAMTOOLS_BIN" --version > "$PROV/samtools.version.txt"
grep -Fxq 'samtools 1.24' "$PROV/samtools.version.txt"
/home/igorno/miniconda3/bin/conda list --explicit -n celllines > "$PROV/celllines-conda-explicit.txt"

if [[ ! -s "$PROV/ncbi-md5checksums.txt" ]]; then
  curl --fail --location --silent --show-error --connect-timeout 30 --max-time 120 \
    "$MANIFEST_URL" --output "$PROV/ncbi-md5checksums.txt.part"
  mv -- "$PROV/ncbi-md5checksums.txt.part" "$PROV/ncbi-md5checksums.txt"
fi
manifest_md5=$(awk -v path="./$FASTA_REL" '$2 == path { n++; value=$1 } END { if (n != 1) exit 1; print value }' \
  "$PROV/ncbi-md5checksums.txt")
[[ "$manifest_md5" == "$EXPECTED_MD5" ]]
printf '%s\n' "$FASTA_URL" > "$PROV/ncbi_fasta_url.txt"
printf '%s\n' "$MANIFEST_URL" > "$PROV/ncbi_md5_manifest_url.txt"
curl --fail --location --silent --show-error --head --connect-timeout 30 --max-time 60 \
  "$FASTA_URL" > "$PROV/ncbi_fasta_http_headers.txt"

if [[ ! -e "$FASTA_GZ" ]]; then
  part="$FASTA_GZ.part"
  if [[ -e "$part" && $(stat -c %s "$part") -gt $EXPECTED_COMPRESSED_BYTES ]]; then
    echo "partial FASTA exceeds pinned byte count; preserving it: $part" >&2
    exit 75
  fi
  curl --fail --location --retry 5 --retry-delay 10 --connect-timeout 30 --max-time 14400 \
    --continue-at - --output "$part" "$FASTA_URL"
  [[ "$(stat -c %s "$part")" -eq "$EXPECTED_COMPRESSED_BYTES" ]]
  printf '%s  %s\n' "$EXPECTED_MD5" "$part" | md5sum --check --status
  mv -- "$part" "$FASTA_GZ"
fi
[[ "$(stat -c %s "$FASTA_GZ")" -eq "$EXPECTED_COMPRESSED_BYTES" ]]
printf '%s  %s\n' "$EXPECTED_MD5" "$FASTA_GZ" | md5sum --check
gzip --test "$FASTA_GZ"
COMPRESSED_SHA256=$(sha256sum "$FASTA_GZ" | awk '{print $1}')

if [[ ! -s "$FASTA" ]]; then
  pigz --decompress --stdout --processes 1 "$FASTA_GZ" > "$FASTA.part"
  mv -- "$FASTA.part" "$FASTA"
fi
FASTA_BYTES=$(stat -c %s "$FASTA")
FASTA_SHA256=$(sha256sum "$FASTA" | awk '{print $1}')
"$SAMTOOLS_BIN" faidx "$FASTA"
if [[ ! -s "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict" ]]; then
  "$SAMTOOLS_BIN" dict -a GCA_000001405.15 "$FASTA" \
    > "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict.part"
  mv -- "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict.part" \
    "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict"
fi
[[ -s "$FASTA.fai" && -s "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict" ]]

if [[ ! -d "$BWA_SOURCE/.git" ]]; then
  [[ ! -e "$BWA_SOURCE" ]] || { echo "partial BWA source path exists; preserving it" >&2; exit 76; }
  git clone --depth 1 --branch v0.7.18 https://github.com/lh3/bwa.git "$BWA_SOURCE"
fi
BWA_COMMIT=$(git -C "$BWA_SOURCE" rev-parse HEAD)
[[ "$BWA_COMMIT" == "$EXPECTED_BWA_COMMIT" ]]
[[ -z "$(git -C "$BWA_SOURCE" status --porcelain --untracked-files=all)" ]]
git -C "$BWA_SOURCE" remote -v > "$PROV/bwa.git-remotes.txt"
git -C "$BWA_SOURCE" show -s --format=fuller HEAD > "$PROV/bwa.git-commit.txt"
mkdir -p "$TOOLS_DIR/bin"
make --directory="$BWA_SOURCE" --jobs="${SLURM_CPUS_PER_TASK:-2}" \
  2>&1 | tee "$PROV/bwa-build.log"
[[ -x "$BWA_SOURCE/bwa" ]]
if [[ ! -e "$BWA_BIN" ]]; then
  install -m 0755 "$BWA_SOURCE/bwa" "$BWA_BIN"
fi
set +e
"$BWA_BIN" > "$PROV/bwa.version.txt" 2>&1
set -e
grep -Fq 'Version: 0.7.18-r1243' "$PROV/bwa.version.txt"
sha256sum "$BWA_BIN" > "$PROV/bwa.binary.sha256"
ldd "$BWA_BIN" > "$PROV/bwa.ldd.txt"

if [[ ! -d "$INDEX_DIR" ]]; then
  mkdir -m 700 "$INDEX_DIR"
fi
index_files=("$INDEX_PREFIX.amb" "$INDEX_PREFIX.ann" "$INDEX_PREFIX.bwt" "$INDEX_PREFIX.pac" "$INDEX_PREFIX.sa")
for path in "${index_files[@]}"; do
  [[ ! -e "$path" ]] || { echo "partial BWA index exists; preserving it: $path" >&2; exit 77; }
done
/usr/bin/time -v -o "$PROV/bwa-index.time.txt" \
  "$BWA_BIN" index -a bwtsw -p "$INDEX_PREFIX" "$FASTA"
for path in "${index_files[@]}"; do [[ -s "$path" ]]; done

export SETUP WORK REF_DIR TOOLS_DIR PROV NCBI_BASE FASTA_REL FASTA_URL MANIFEST_URL
export EXPECTED_MD5 EXPECTED_COMPRESSED_BYTES COMPRESSED_SHA256 FASTA FASTA_BYTES FASTA_SHA256
export BWA_SOURCE BWA_BIN BWA_COMMIT SAMTOOLS_BIN STARTED_UTC STARTED_EPOCH INDEX_PREFIX
python3 - "$PROV/setup_manifest.json" <<'PY'
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
from datetime import datetime, timezone

out = pathlib.Path(sys.argv[1])
setup = pathlib.Path(os.environ["SETUP"])
ref = pathlib.Path(os.environ["REF_DIR"])
tools = pathlib.Path(os.environ["TOOLS_DIR"])
prov = pathlib.Path(os.environ["PROV"])

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as source:
        for chunk in iter(lambda: source.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def first_line(path):
    return pathlib.Path(path).read_text().splitlines()[0]

bwa_bin = pathlib.Path(os.environ["BWA_BIN"])
samtools_bin = pathlib.Path(os.environ["SAMTOOLS_BIN"])
source = pathlib.Path(os.environ["BWA_SOURCE"])
index_prefix = pathlib.Path(os.environ["INDEX_PREFIX"])
index_files = sorted(index_prefix.parent.glob(index_prefix.name + ".*"))
manifest = {
    "schema_version": 1,
    "status": "COMPLETE",
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "setup_started_utc": os.environ["STARTED_UTC"],
    "setup_elapsed_seconds": int(__import__("time").time()) - int(os.environ["STARTED_EPOCH"]),
    "workspace": str(setup),
    "reference": {
        "assembly_accession": "GCA_000001405.15",
        "name": "GRCh38 no-alt analysis set",
        "fasta_url": os.environ["FASTA_URL"],
        "md5_manifest_url": os.environ["MANIFEST_URL"],
        "official_compressed_md5": os.environ["EXPECTED_MD5"],
        "compressed_bytes": int(os.environ["EXPECTED_COMPRESSED_BYTES"]),
        "compressed_sha256": os.environ["COMPRESSED_SHA256"],
        "fasta_path": str(pathlib.Path(os.environ["FASTA"])),
        "fasta_bytes": int(os.environ["FASTA_BYTES"]),
        "fasta_sha256": os.environ["FASTA_SHA256"],
        "fai_path": str(pathlib.Path(os.environ["FASTA"] + ".fai")),
        "dict_path": str(ref / "GCA_000001405.15_GRCh38_no_alt_analysis_set.dict"),
        "bwa_index_prefix": str(index_prefix),
        "bwa_index_files": {str(p.relative_to(setup)): sha(p) for p in index_files},
    },
    "bwa": {
        "repository": "https://github.com/lh3/bwa.git",
        "tag": "v0.7.18",
        "commit": os.environ["BWA_COMMIT"],
        "version_line": next((x.strip() for x in pathlib.Path(prov / "bwa.version.txt").read_text().splitlines() if "Version:" in x), ""),
        "source_path": str(source),
        "binary_path": str(bwa_bin),
        "binary_sha256": sha(bwa_bin),
        "index_command": f"{bwa_bin} index -a bwtsw -p {index_prefix} {os.environ['FASTA']}",
    },
    "samtools": {
        "binary_path": str(samtools_bin),
        "version_line": first_line(prov / "samtools.version.txt"),
        "binary_sha256": sha(samtools_bin),
        "conda_explicit_lock": str(prov / "celllines-conda-explicit.txt"),
        "conda_explicit_lock_sha256": sha(prov / "celllines-conda-explicit.txt"),
        "htslib_version_line": next((x for x in pathlib.Path(prov / "samtools.version.txt").read_text().splitlines() if x.startswith("Using htslib ")), ""),
    },
    "slurm": {
        "job_id": os.environ.get("SLURM_JOB_ID", "unknown"),
        "node": os.environ.get("SLURMD_NODENAME", "unknown"),
        "cpus_per_task": os.environ.get("SLURM_CPUS_PER_TASK", "unknown"),
        "mem_per_node": os.environ.get("SLURM_MEM_PER_NODE", "unknown"),
    },
}
out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
PY

cd "$SETUP"
find reference tools provenance workflow -type f ! -path 'provenance/artifact_sha256sums.txt' -print0 \
  | sort -z | xargs -0 sha256sum > "$PROV/artifact_sha256sums.txt"
sha256sum --check "$PROV/artifact_sha256sums.txt"
echo "Reference, BWA 0.7.18, samtools 1.24, and indexes are prepared. No reads were aligned."
