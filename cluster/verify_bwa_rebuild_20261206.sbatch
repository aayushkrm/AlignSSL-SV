#!/usr/bin/env bash
#SBATCH --job-name=alignssl-bwa-rebuild
#SBATCH --partition=amd_256M
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:20:00
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/bwa-rebuild/logs/%j.out
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/bwa-rebuild/logs/%j.err
set -Eeuo pipefail
umask 077
base=/scratch/igorno-alignssl-del-pilot
setup="$base/setup_20261205"
run="$base/bwa-rebuild/runs/${SLURM_JOB_ID:?}"
mkdir -m 700 "$run"
source /home/igorno/miniconda3/etc/profile.d/conda.sh
conda activate celllines
src="$setup/tools/bwa-0.7.18-source"
expected=79b230de48c74156f9d3c26795a360fc5a2d5d3b
[[ "$(git -C "$src" rev-parse HEAD)" == "$expected" ]]
mkdir "$run/source"
git -C "$src" archive "$expected" | tar -C "$run/source" -xf -
make -C "$run/source" -j 2 > "$run/build.log" 2>&1
[[ -x "$run/source/bwa" ]]
gcc --version > "$run/gcc.version.txt"
sha256sum "$setup/tools/bin/bwa-0.7.18" "$run/source/bwa" > "$run/full.sha256"
strip --remove-section=.note.gnu.build-id -o "$run/original.stripped" "$setup/tools/bin/bwa-0.7.18"
strip --remove-section=.note.gnu.build-id -o "$run/rebuilt.stripped" "$run/source/bwa"
sha256sum "$run/original.stripped" "$run/rebuilt.stripped" > "$run/stripped.sha256"
if cmp -s "$run/original.stripped" "$run/rebuilt.stripped"; then
  printf 'MATCH\n' > "$run/comparison.txt"
else
  printf 'DIFFERENT\n' > "$run/comparison.txt"
fi
ldd "$run/source/bwa" > "$run/rebuilt.ldd.txt"
printf 'COMPLETE\n' > "$run/status.txt"
