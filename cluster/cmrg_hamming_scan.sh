#!/bin/bash
#SBATCH --partition=amd_256M
#SBATCH --time=00:10:00
#SBATCH --mem=2G
#SBATCH --cpus-per-task=1
set -euo pipefail
ref=../setup_20261205_attempt03/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna
echo 'ec79f1c5f27f6cd01df1d24e35b50d4de8a89a97244a8d0c86c526cbef6bde05  queries' | sha256sum -c -
sha256sum "$ref" "$ref.fai" queries cmrg_hamming_scan.cpp cmrg_hamming_scan.sh
g++ -std=c++17 -O3 -Wall -Wextra cmrg_hamming_scan.cpp -o scan
./scan "$ref" "$ref.fai" < queries > "matches.$SLURM_JOB_ID"
sha256sum "matches.$SLURM_JOB_ID"
