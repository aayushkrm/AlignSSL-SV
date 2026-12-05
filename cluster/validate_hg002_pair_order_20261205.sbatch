#!/usr/bin/env bash
#SBATCH --job-name=alignssl-pair-check
#SBATCH --partition=amd_256M
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=06:00:00
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/paircheck/logs/%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/paircheck/logs/%j.err
set -Eeuo pipefail
umask 077
root=/scratch/igorno-alignssl-del-pilot
run="$root/paircheck/runs/${SLURM_JOB_ID:?}"
mkdir -m 700 "$run"
cp "$root/paircheck/source/check_hg002_fastq_pairs_20261205.c" "$run/checker.c"
sha256sum "$run/checker.c" > "$run/source.sha256"
cc --version > "$run/compiler.version.txt"
cc -std=c11 -O2 -Wall -Wextra -Werror "$run/checker.c" -lz -o "$run/checker"
sha256sum "$run/checker" > "$run/binary.sha256"
/usr/bin/time -v -o "$run/time.txt" "$run/checker" \
  "$root/fastq/HG002.novaseq.pcr-free.30x.R1.fastq.gz" \
  "$root/fastq/HG002.novaseq.pcr-free.30x.R2.fastq.gz" \
  > "$run/result.tsv" 2> "$run/checker.stderr"
printf 'PASS\n' > "$run/status.txt"
