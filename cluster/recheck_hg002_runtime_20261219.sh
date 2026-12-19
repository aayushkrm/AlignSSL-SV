#!/bin/bash
set -e
cd /scratch/igorno-alignssl-del-pilot/setup_20261205_attempt03
source /home/igorno/miniconda3/etc/profile.d/conda.sh
conda activate celllines
export PYTHONPATH="/scratch/igorno-alignssl-del-pilot/python${PYTHONPATH:+:$PYTHONPATH}"
python3 workflow/hg002_toolchain_identity_20261205.py verify --manifest provenance/toolchain_runtime_identity.json --bwa "$PWD/tools/bin/bwa-0.7.18" --samtools "$(command -v samtools)" --cc "$(command -v cc)" --python3 "$(command -v python3)" --python-module google_crc32c --output "../alignment-workflow-logs/runtime.$SLURM_JOB_ID.json"
echo runtime_verified
