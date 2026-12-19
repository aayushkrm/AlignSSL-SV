#!/bin/bash
#SBATCH --partition=amd_256M
#SBATCH --time=00:05:00
#SBATCH --mem=2G
#SBATCH --cpus-per-task=2
set -euo pipefail
bam=../timing_20261206.1726024/timing.first1000000.markdup.bam
sha256sum "$bam"
~/miniconda3/envs/celllines/bin/samtools view -@ 1 -f 66 -F 3852 -q 30 "$bam" |
  awk '$7=="=" && $9!=0 {n[($9<0?-$9:$9)]++} END{for(i in n) print i,n[i]}' |
  sort -n > lengths.txt
sha256sum lengths.txt
