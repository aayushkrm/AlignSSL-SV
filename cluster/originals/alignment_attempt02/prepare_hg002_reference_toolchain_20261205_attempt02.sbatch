#!/usr/bin/env bash
#SBATCH --job-name=hg002_ref_tools_a2
#SBATCH --partition=amd_256M
#SBATCH --account=stud
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=08:00:00
#SBATCH --no-requeue
#SBATCH --chdir=/scratch/igorno-alignssl-del-pilot
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/setup_20261205_attempt02/logs/prereq.%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/setup_20261205_attempt02/logs/prereq.%j.err

# Fallback attempt. Recheck the staged compressed source against NCBI. Write only
# into an empty attempt02 tree. Never retry in this same tree.
set -Eeuo pipefail
umask 077

PILOT=/scratch/igorno-alignssl-del-pilot
SETUP="$PILOT/setup_20261205_attempt02"
SOURCE_ROOT=${HG002_REFERENCE_SOURCE_ROOT:-"$PILOT/setup_20261205"}
SOURCE_FASTA_GZ="$SOURCE_ROOT/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz"
REF_DIR="$SETUP/reference"
TOOLS_DIR="$SETUP/tools"
PROV="$SETUP/provenance"
WORKFLOW="$SETUP/workflow"
NCBI_BASE=https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38
FASTA_REL=seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz
MANIFEST_URL="$NCBI_BASE/md5checksums.txt"
EXPECTED_MD5=a08035b6a6e31780e96a34008ff21bd6
EXPECTED_COMPRESSED_BYTES=872949833
EXPECTED_BWA_COMMIT=79b230de48c74156f9d3c26795a360fc5a2d5d3b
FASTA="$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna"
FASTA_GZ="$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz"
INDEX_DIR="$REF_DIR/bwa_index"
INDEX_PREFIX="$INDEX_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set"
BWA_SOURCE="$TOOLS_DIR/bwa-0.7.18-source"
BWA_BIN="$TOOLS_DIR/bin/bwa-0.7.18"
SAMTOOLS_BIN=/home/igorno/miniconda3/envs/celllines/bin/samtools

for dir in "$SETUP" "$REF_DIR" "$TOOLS_DIR" "$PROV" "$WORKFLOW" "$SETUP/logs"; do
  [[ -d "$dir" ]] || { echo "required directory was not pre-created: $dir" >&2; exit 70; }
done
[[ -r "$SOURCE_FASTA_GZ" ]] || { echo "pinned source FASTA unavailable: $SOURCE_FASTA_GZ" >&2; exit 71; }
for dir in "$REF_DIR" "$TOOLS_DIR" "$PROV"; do
  if find "$dir" -mindepth 1 -print -quit | grep -q .; then
    echo "setup output directory is not empty; preserving it: $dir; use a new attempt directory" >&2
    exit 72
  fi
done
for path in "$SETUP/setup_status.tsv" "$SETUP/setup_attempts.tsv" "$SETUP/.setup_claim"; do
  [[ ! -e "$path" ]] || { echo "setup state already exists; preserving it: $path" >&2; exit 72; }
done

# mkdir is an atomic cross-node claim on the shared BeeGFS scratch filesystem.
mkdir -m 700 "$SETUP/.setup_claim"
printf '%s\t%s\n' "${SLURM_JOB_ID:?Slurm job id is required}" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$SETUP/.setup_claim/owner.tsv"
STARTED_UTC=$(date -u +%Y-%m-%dT%H:%M:%SZ)
STARTED_EPOCH=$(date +%s)
printf 'RUNNING\t%s\t%s\n' "$SLURM_JOB_ID" "$STARTED_UTC" > "$SETUP/setup_status.tsv"
finish() {
  rc=$?
  ended=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  if (( rc == 0 )); then state=COMPLETE; else state=FAILED; fi
  printf '%s\t%s\t%s\t%s\n' "$SLURM_JOB_ID" "$state" "$rc" "$ended" >> "$SETUP/setup_attempts.tsv"
  printf '%s\t%s\t%s\t%s\n' "$state" "$rc" "$SLURM_JOB_ID" "$ended" > "$SETUP/setup_status.tsv.part.$SLURM_JOB_ID"
  mv -T "$SETUP/setup_status.tsv.part.$SLURM_JOB_ID" "$SETUP/setup_status.tsv"
  printf '%s\t%s\n' "$state" "$ended" > "$SETUP/.setup_claim/finished.tsv"
}
trap finish EXIT

hostname > "$PROV/setup_hostname.txt"
uname -a > "$PROV/setup_uname.txt"
gcc --version > "$PROV/gcc.version.txt"
make --version > "$PROV/make.version.txt"
git --version > "$PROV/git.version.txt"
curl --version > "$PROV/curl.version.txt"
pigz --version > "$PROV/pigz.version.txt" 2>&1
df -h "$SETUP" > "$PROV/scratch_df_before.txt"

source /home/igorno/miniconda3/etc/profile.d/conda.sh
conda activate celllines
[[ "$CONDA_PREFIX" == /home/igorno/miniconda3/envs/celllines ]]
[[ "$(command -v samtools)" == "$SAMTOOLS_BIN" ]]
"$SAMTOOLS_BIN" --version > "$PROV/samtools.version.txt"
grep -Fxq 'samtools 1.24' "$PROV/samtools.version.txt"
/home/igorno/miniconda3/bin/conda list --explicit -n celllines > "$PROV/celllines-conda-explicit.txt"

cd "$PILOT"
workflow_files=(
  setup_20261205_attempt02/workflow/README_hg002_novaseq_alignment_20261205_attempt02.md
  setup_20261205_attempt02/workflow/prepare_hg002_reference_toolchain_20261205_attempt02.sbatch
  setup_20261205_attempt02/workflow/align_hg002_novaseq_20261205_attempt02.sbatch
  setup_20261205_attempt02/workflow/run_hg002_novaseq_alignment_20261205_attempt02.sh
  setup_20261205_attempt02/workflow/validate_hg002_novaseq_fastq_receipts_attempt02.py
  setup_20261205_attempt02/workflow/check_hg002_fastq_pairs_20261205.c
)
for file in "${workflow_files[@]}"; do [[ -s "$PILOT/$file" ]]; done
sha256sum "${workflow_files[@]}" > "$PROV/workflow_sha256sums.txt"

# Fetch the small current official manifest. Use the staged compressed source
# only after checking exact publisher MD5, byte count, and gzip integrity.
curl --fail --location --silent --show-error --connect-timeout 30 --max-time 120 \
  "$MANIFEST_URL" --output "$PROV/ncbi-md5checksums.txt.part"
mv -T "$PROV/ncbi-md5checksums.txt.part" "$PROV/ncbi-md5checksums.txt"
manifest_md5=$(awk -v path="./$FASTA_REL" '$2 == path { n++; value=$1 } END { if (n != 1) exit 1; print value }' \
  "$PROV/ncbi-md5checksums.txt")
[[ "$manifest_md5" == "$EXPECTED_MD5" ]]
[[ "$(stat -c %s "$SOURCE_FASTA_GZ")" -eq "$EXPECTED_COMPRESSED_BYTES" ]]
printf '%s  %s\n' "$EXPECTED_MD5" "$SOURCE_FASTA_GZ" | md5sum --check
gzip --test "$SOURCE_FASTA_GZ"
SOURCE_COMPRESSED_SHA256=$(sha256sum "$SOURCE_FASTA_GZ" | awk '{print $1}')
printf '%s\n' "$SOURCE_FASTA_GZ" > "$PROV/ncbi_fasta_source_path.txt"
printf '%s\n' "$MANIFEST_URL" > "$PROV/ncbi_md5_manifest_url.txt"

# Build a fresh local decompressed FASTA. Keep the existing compressed source
# in place so the setup attempt does not duplicate this large download.
pigz --decompress --stdout --processes 1 "$SOURCE_FASTA_GZ" > "$FASTA.part"
mv -T "$FASTA.part" "$FASTA"
FASTA_BYTES=$(stat -c %s "$FASTA")
FASTA_SHA256=$(sha256sum "$FASTA" | awk '{print $1}')
LOCAL_COMPRESSED_SHA256=$SOURCE_COMPRESSED_SHA256
"$SAMTOOLS_BIN" faidx "$FASTA"
"$SAMTOOLS_BIN" dict -a GCA_000001405.15 "$FASTA" \
  > "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict.part"
mv -T "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict.part" \
  "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict"
[[ -s "$FASTA.fai" && -s "$REF_DIR/GCA_000001405.15_GRCh38_no_alt_analysis_set.dict" ]]

# Clone a fresh source tree, require the pinned tag commit and clean pre-build
# state, build it here, then require the installed bytes to match the build.
git clone --depth 1 --branch v0.7.18 https://github.com/lh3/bwa.git "$BWA_SOURCE"
BWA_COMMIT=$(git -C "$BWA_SOURCE" rev-parse HEAD)
[[ "$BWA_COMMIT" == "$EXPECTED_BWA_COMMIT" ]]
[[ -z "$(git -C "$BWA_SOURCE" status --porcelain --untracked-files=all)" ]]
git -C "$BWA_SOURCE" remote -v > "$PROV/bwa.git-remotes.txt"
git -C "$BWA_SOURCE" show -s --format=fuller HEAD > "$PROV/bwa.git-commit.txt"
mkdir -m 700 "$TOOLS_DIR/bin"
make --directory="$BWA_SOURCE" --jobs=2 2>&1 | tee "$PROV/bwa-build.log"
[[ -x "$BWA_SOURCE/bwa" ]]
install -m 0755 "$BWA_SOURCE/bwa" "$BWA_BIN"
cmp -s "$BWA_SOURCE/bwa" "$BWA_BIN"
set +e
"$BWA_BIN" > "$PROV/bwa.version.txt" 2>&1
set -e
grep -Fxq 'Version: 0.7.18-r1243-dirty' "$PROV/bwa.version.txt"
sha256sum "$BWA_BIN" > "$PROV/bwa.binary.sha256"
ldd "$BWA_BIN" > "$PROV/bwa.ldd.txt"

mkdir -m 700 "$INDEX_DIR"
index_files=("$INDEX_PREFIX.amb" "$INDEX_PREFIX.ann" "$INDEX_PREFIX.bwt" "$INDEX_PREFIX.pac" "$INDEX_PREFIX.sa")
for path in "${index_files[@]}"; do [[ ! -e "$path" ]]; done
/usr/bin/time -v -o "$PROV/bwa-index.time.txt" \
  "$BWA_BIN" index -a bwtsw -p "$INDEX_PREFIX" "$FASTA"
for path in "${index_files[@]}"; do [[ -s "$path" ]]; done

export SETUP REF_DIR PROV FASTA FASTA_GZ FASTA_BYTES FASTA_SHA256
export SOURCE_COMPRESSED_SHA256 LOCAL_COMPRESSED_SHA256 EXPECTED_MD5 EXPECTED_COMPRESSED_BYTES
export SOURCE_FASTA_GZ SOURCE_ROOT BWA_SOURCE BWA_BIN BWA_COMMIT SAMTOOLS_BIN INDEX_PREFIX
export STARTED_UTC STARTED_EPOCH SLURM_JOB_ID SLURMD_NODENAME SLURM_CPUS_PER_TASK SLURM_MEM_PER_NODE
python3 - "$PROV/setup_manifest.json" <<'PY'
import hashlib, json, os, pathlib, sys, time
from datetime import datetime, timezone

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def line(path, prefix=None):
    rows = pathlib.Path(path).read_text().splitlines()
    return next((row.strip() for row in rows if prefix is None or row.startswith(prefix)), "")

setup = pathlib.Path(os.environ["SETUP"])
ref = pathlib.Path(os.environ["REF_DIR"])
prov = pathlib.Path(os.environ["PROV"])
fasta = pathlib.Path(os.environ["FASTA"])
bwa = pathlib.Path(os.environ["BWA_BIN"])
samtools = pathlib.Path(os.environ["SAMTOOLS_BIN"])
prefix = pathlib.Path(os.environ["INDEX_PREFIX"])
indices = sorted(prefix.parent.glob(prefix.name + ".*"))
obj = {
  "schema_version": 2,
  "status": "COMPLETE",
  "created_utc": datetime.now(timezone.utc).isoformat(),
  "setup_started_utc": os.environ["STARTED_UTC"],
  "setup_elapsed_seconds": int(time.time()) - int(os.environ["STARTED_EPOCH"]),
  "workspace": str(setup),
  "source_reference": {
    "assembly_accession": "GCA_000001405.15",
    "fasta_url": "https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz",
    "md5_manifest_url": "https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/md5checksums.txt",
    "official_compressed_md5": os.environ["EXPECTED_MD5"],
    "compressed_bytes": int(os.environ["EXPECTED_COMPRESSED_BYTES"]),
    "source_path": os.environ["SOURCE_FASTA_GZ"],
    "source_root": os.environ["SOURCE_ROOT"],
    "source_compressed_sha256": os.environ["SOURCE_COMPRESSED_SHA256"],
    "local_compressed_sha256": os.environ["LOCAL_COMPRESSED_SHA256"],
  },
  "reference": {
    "name": "GRCh38 no-alt analysis set",
    "fasta_path": str(fasta),
    "fasta_bytes": int(os.environ["FASTA_BYTES"]),
    "fasta_sha256": os.environ["FASTA_SHA256"],
    "fai_path": str(fasta) + ".fai",
    "dict_path": str(ref / "GCA_000001405.15_GRCh38_no_alt_analysis_set.dict"),
    "bwa_index_prefix": str(prefix),
    "bwa_index_files": {str(p.relative_to(setup)): sha(p) for p in indices},
  },
  "bwa": {
    "repository": "https://github.com/lh3/bwa.git",
    "tag": "v0.7.18",
    "commit": os.environ["BWA_COMMIT"],
    "version_line": line(prov / "bwa.version.txt", "Version:"),
    "source_path": os.environ["BWA_SOURCE"],
    "binary_path": str(bwa),
    "binary_sha256": sha(bwa),
    "source_binary_identical": True,
  },
  "samtools": {
    "binary_path": str(samtools),
    "version_line": line(prov / "samtools.version.txt"),
    "htslib_version_line": line(prov / "samtools.version.txt", "Using htslib "),
    "binary_sha256": sha(samtools),
    "conda_explicit_lock": str(prov / "celllines-conda-explicit.txt"),
    "conda_explicit_lock_sha256": sha(prov / "celllines-conda-explicit.txt"),
  },
  "slurm": {
    "job_id": os.environ.get("SLURM_JOB_ID", "unknown"),
    "node": os.environ.get("SLURMD_NODENAME", "unknown"),
    "cpus_per_task": os.environ.get("SLURM_CPUS_PER_TASK", "unknown"),
    "mem_per_node": os.environ.get("SLURM_MEM_PER_NODE", "unknown"),
  },
}
if obj["bwa"]["version_line"] != "Version: 0.7.18-r1243-dirty":
    raise SystemExit("BWA version string did not match the pinned build")
if obj["samtools"]["version_line"] != "samtools 1.24":
    raise SystemExit("samtools version did not match the pinned environment")
pathlib.Path(sys.argv[1]).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")
PY

cd "$PILOT"
find setup_20261205_attempt02/reference setup_20261205_attempt02/tools setup_20261205_attempt02/provenance \
  -type f ! -path 'setup_20261205_attempt02/provenance/artifact_sha256sums.txt' -print0 \
  | sort -z | xargs -0 sha256sum > "$PROV/artifact_sha256sums.txt"
sha256sum --check "$PROV/artifact_sha256sums.txt"
echo "Fallback reference/toolchain prepared. No FASTQ was read or aligned."

