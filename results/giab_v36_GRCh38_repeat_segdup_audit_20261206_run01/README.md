# GIAB v3.6 GRCh38 repeat and segmental duplication audit

**PASS for both BED files.** The local rerun reproduced [audit.json](audit/audit.json)
and [contig_join.tsv](audit/contig_join.tsv) byte for byte. All six checks passed.

## Source evidence

The compressed files in `inputs/` match the MD5 values in the local
[GIAB manifest](provenance/GRCh38-genome-stratifications-md5s.txt).
Paths below start at the [GRCh38@all release directory](https://ftp-trace.ncbi.nlm.nih.gov/ReferenceSamples/giab/release/genome-stratifications/v3.6/GRCh38@all/).

| Release path | Compressed MD5 | Valid BED rows | Contigs with rows |
|---|---|---:|---:|
| LowComplexity/GRCh38_AllTandemRepeats.bed.gz | `d27d2b4e43e46a724da4934333cf0367` | 1,403,470 | 24 |
| SegmentalDuplications/GRCh38_segdups.bed.gz | `72ec3f7db18ef9318c64b1df271703fe` | 7,432 | 24 |

All 10 available files match [the acquisition SHA-256 list](provenance/sha256sums.acquired.txt).
Three of its 13 entries are missing from `provenance/http/`. These are the
`.headers` files for the release, LowComplexity and SegmentalDuplications
READMEs. All three README texts passed verification.

The script pins the SHA-256 values below. The FAI also matches the
[reference setup list](provenance/reference_setup/artifact_sha256sums.txt).

- GIAB MD5 manifest — `f317a526a5c0e58dacd39f14a8b6f7f3001f33aa87a2d4a302a0960f1a02950d`
- NCBI GRCh38 no-alt analysis set FAI (GCA_000001405.15) — `502a1b8fb73ccd53285c28a0f12df90c818b4fe3de1e862ef47c593ef1a0a4b4`

## Contig coverage and limits

Each track has records on chr1 through chr22, chrX and chrY. All BED names
match the index exactly. All intervals satisfy `0 <= start < end <= contig length`
with zero-based, half-open coordinates. The script uses no aliases or liftover.

The TSV lists all 195 index contigs per track. Each track has 24
`present_with_records`, 171 `absent_from_release_scope`, zero `proven_empty`
and zero unmatched names. Treat the 171 as unknown. A missing row there
does not establish that a region has no repeats or duplications.

Counts measure records, not unique bases. This local check used the index
only. It did not verify FASTA bases, fetch fresh sources, test annotation
accuracy or score variants.

## Reproduce from Git

Git includes the index, publisher manifest, audit code and reports. Keep
the BED files and HTTP capture outside Git. From this packet directory,
download the two release paths in the table into `inputs/` under their
original filenames. The script checks both compressed MD5 values and the
pinned index and manifest hashes. Run the Python block below to compare
both reports. The preceding shell checksum commands require the original
local acquisition archive.

## Reproduce locally

Run from the directory that contains this README with the local packet files
present. Use Bash or Zsh and Python 3 (tested with 3.9.6). The commands remove
the original scratch prefix in memory and skip the three missing headers.
The script requires new output paths. A temporary directory keeps the stored
reports intact. Expect 11 hash matches, PASS and two identical reports.

```sh
(
set -eu
export LC_ALL=C
sed 's| /scratch/[^ ]*run01/| |' provenance/sha256sums.acquired.txt |
  grep -v 'README.md.headers$' | shasum -a 256 -c -
grep 'fna.fai$' provenance/reference_setup/artifact_sha256sums.txt | shasum -a 256 -c -
python3 - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys

with TemporaryDirectory() as folder:
    root = Path(folder)
    for name in ('inputs', 'reference', 'provenance'):
        (root / name).symlink_to(Path.cwd() / name)
    subprocess.run([sys.executable, 'scripts/audit_giab_v36_tracks.py',
                    '--root', folder], check=True)
    for name in ('audit.json', 'contig_join.tsv'):
        path = Path('audit') / name
        if path.read_bytes() != (root / path).read_bytes():
            raise SystemExit(f'Mismatch in {path}')
        print(path, 'identical')
PY
)
```
