#!/usr/bin/env bash
#SBATCH --job-name=alignssl-index-smoke16
#SBATCH --partition=debug
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=00:10:00
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/index-smoke/logs/%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/index-smoke/logs/%j.err
set -Eeuo pipefail
umask 077
base=/scratch/igorno-alignssl-del-pilot
setup="$base/setup_20261205"
run="$base/index-smoke/runs/${SLURM_JOB_ID:?}"
mkdir -m 700 "$run"
bwa="$setup/tools/bin/bwa-0.7.18"
ref="$setup/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna"
index="$setup/reference/bwa_index/GCA_000001405.15_GRCh38_no_alt_analysis_set"
samtools=/home/igorno/miniconda3/envs/celllines/bin/samtools
"$samtools" faidx "$ref" chr22:20000001-20000150 | awk 'NR>1 {printf "%s",$0} END {print ""}' > "$run/sequence.txt"
[[ "$(wc -c < "$run/sequence.txt")" -eq 151 ]]
{ printf '@index_smoke\n'; cat "$run/sequence.txt"; printf '+\n'; printf 'I%.0s' {1..150}; printf '\n'; } > "$run/read.fastq"
"$bwa" mem "$index" "$run/read.fastq" > "$run/alignment.sam" 2> "$run/bwa.stderr"
awk 'BEGIN{OFS="\t"} !/^@/ {print $1,$3,$4,$5,$6,$2; n++} END{if(n!=1)exit 1}' "$run/alignment.sam" > "$run/result.tsv"
awk -F '\t' '$2=="chr22" && $3==20000001 && $5=="150M" {ok=1} END{exit !ok}' "$run/result.tsv"
printf 'PASS\n' > "$run/status.txt"
