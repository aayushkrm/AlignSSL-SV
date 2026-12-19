#!/bin/bash
#SBATCH --partition=amd_256M
#SBATCH --time=00:10:00
#SBATCH --mem=10G
#SBATCH --cpus-per-task=4
set -euo pipefail
index=../setup_20261205_attempt03/reference/bwa_index/GCA_000001405.15_GRCh38_no_alt_analysis_set
bwa=/home/igorno/miniconda3/envs/celllines/bin/bwa
python3 cmrg_pair_probe.py
cat insert; echo
sha256sum "$bwa" placements.json cmrg_pair_probe.* R1.fa R2.fa
"$bwa" mem -t 4 -I "$(cat insert)" "$index" R1.fa R2.fa 2> bwa.log |
  awk 'BEGIN{OFS="\t"} !/^@/{print $1,$2,$3,$4,$5,$6}' > "pairs.$SLURM_JOB_ID"
tail -3 bwa.log
sha256sum "pairs.$SLURM_JOB_ID"
