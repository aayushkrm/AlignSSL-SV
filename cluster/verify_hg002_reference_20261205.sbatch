#!/usr/bin/env bash
#SBATCH --job-name=alignssl-ref-verify
#SBATCH --partition=amd_256M
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/refverify/logs/%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/refverify/logs/%j.err
set -Eeuo pipefail
umask 077
base=/scratch/igorno-alignssl-del-pilot
setup="$base/setup_20261205"
run="$base/refverify/runs/${SLURM_JOB_ID:?}"
mkdir -m 700 "$run"
ref="$setup/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna"
gz="$ref.gz"
expected_md5=a08035b6a6e31780e96a34008ff21bd6
printf '%s  %s\n' "$expected_md5" "$gz" | md5sum --check > "$run/publisher-md5.txt"
gzip -t "$gz"
gzip -dc "$gz" | sha256sum | awk '{print $1}' > "$run/decompressed.sha256"
sha256sum "$ref" | awk '{print $1}' > "$run/fasta.sha256"
cmp "$run/decompressed.sha256" "$run/fasta.sha256"
(cd "$setup" && sha256sum --check provenance/artifact_sha256sums.txt) > "$run/artifacts-check.txt"
git -C "$setup/tools/bwa-0.7.18-source" rev-parse HEAD > "$run/bwa-commit.txt"
git -C "$setup/tools/bwa-0.7.18-source" status --porcelain --untracked-files=all > "$run/bwa-git-status.txt"
git -C "$setup/tools/bwa-0.7.18-source" show HEAD:main.c | grep 'define PACKAGE_VERSION' > "$run/bwa-source-version.txt"
sha256sum /home/igorno/miniconda3/envs/celllines/bin/samtools > "$run/samtools.sha256"
printf 'PASS\n' > "$run/status.txt"
