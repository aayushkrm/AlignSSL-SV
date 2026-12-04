#!/usr/bin/env bash
#SBATCH --job-name=alignssl_fastq
#SBATCH --partition=amd_256M
#SBATCH --array=1-2
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=24:00:00
#SBATCH --output=/scratch/igorno-alignssl-del-pilot/stage-%A_%a.log
#SBATCH --error=/scratch/igorno-alignssl-del-pilot/stage-%A_%a.err
set -euo pipefail

work=/scratch/igorno-alignssl-del-pilot
case "${SLURM_ARRAY_TASK_ID:?}" in
  1) generation=1607665347333933; expected_size=25664092287; expected_crc=3gIEMg== ;;
  2) generation=1607665347352230; expected_size=26634286830; expected_crc=FjVYMA== ;;
  *) echo 'Unexpected array index' >&2; exit 2 ;;
esac
mate="$SLURM_ARRAY_TASK_ID"
name="HG002.novaseq.pcr-free.30x.R${mate}.fastq.gz"
url="https://storage.googleapis.com/brain-genomics-public/research/sequencing/fastq/novaseq/wgs_pcr_free/30x/${name}?generation=${generation}"
mkdir -p "$work/fastq"
if [[ -e "$work/fastq/$name" ]]; then
  echo "Final output exists; refusing to overwrite: $name" >&2
  exit 3
fi
curl --fail --location --retry 5 --retry-delay 10 --connect-timeout 30 \
  --continue-at - --output "$work/fastq/$name.part" "$url"
PYTHONPATH="$work/python" python3 - "$work/fastq/$name.part" "$expected_size" "$expected_crc" "$generation" <<'PY'
import base64, hashlib, json, os, sys
import google_crc32c
path, expected_size, expected_crc, generation = sys.argv[1:]
crc = google_crc32c.Checksum()
sha = hashlib.sha256()
size = 0
with open(path, 'rb') as stream:
    while True:
        data = stream.read(8 * 1024 * 1024)
        if not data:
            break
        size += len(data)
        crc.update(data)
        sha.update(data)
actual_crc = base64.b64encode(crc.digest()).decode()
if size != int(expected_size) or actual_crc != expected_crc:
    raise SystemExit(f'Checksum or size mismatch: size={size}, crc32c={actual_crc}')
final = path.removesuffix('.part')
receipt = {'generation': generation, 'size_bytes': size, 'crc32c_base64': actual_crc,
           'sha256': sha.hexdigest(), 'crc32c_source': 'publisher HEAD receipt'}
with open(final + '.receipt.json', 'x') as out:
    json.dump(receipt, out, indent=2)
    out.write('\n')
os.rename(path, final)
print(json.dumps(receipt))
PY
