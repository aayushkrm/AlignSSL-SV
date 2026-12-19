#!/bin/bash
#SBATCH --partition=amd_256M
#SBATCH --time=00:10:00
#SBATCH --mem=10G
#SBATCH --cpus-per-task=4
set -euo pipefail
index=../setup_20261205_attempt03/reference/bwa_index/GCA_000001405.15_GRCh38_no_alt_analysis_set
bwa=/home/igorno/miniconda3/envs/celllines/bin/bwa
echo 'ec79f1c5f27f6cd01df1d24e35b50d4de8a89a97244a8d0c86c526cbef6bde05  queries' | sha256sum -c -
sha256sum "$bwa" cmrg_bwa_probe.sh
awk '{print ">" $1 "_" $2 "\n" $3}' queries > probes.fa
"$bwa" mem -t 4 "$index" probes.fa 2> bwa.log |
  awk 'BEGIN{OFS="\t"} !/^@/{print $1,$2,$3,$4,$5,$6}' > "mapping.$SLURM_JOB_ID"
tail -3 bwa.log
sha256sum "mapping.$SLURM_JOB_ID"
