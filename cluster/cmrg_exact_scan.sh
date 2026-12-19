#!/bin/bash
#SBATCH --partition=amd_256M
#SBATCH --time=00:10:00
#SBATCH --mem=2G
#SBATCH --cpus-per-task=1
set -euo pipefail
ref=../setup_20261205_attempt03/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna
sha256sum "$ref" "$ref.fai" queries cmrg_exact_scan.cpp cmrg_exact_scan.sh
g++ -std=c++17 -O3 -Wall -Wextra cmrg_exact_scan.cpp -o scan
./scan "$ref" "$ref.fai" < queries > "matches.$SLURM_JOB_ID"
sha256sum "matches.$SLURM_JOB_ID"
