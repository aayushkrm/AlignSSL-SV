#!/usr/bin/env python3
"""Record immutable public FASTQ object metadata without downloading reads."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

BASE = 'https://storage.googleapis.com/brain-genomics-public/research/sequencing/fastq/novaseq/wgs_pcr_free/30x/HG002.novaseq.pcr-free.30x.R{}.fastq.gz?generation={}'
OBJECTS = [(1, '1607665347333933', 25664092287), (2, '1607665347352230', 26634286830)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = []
    for mate, generation, size in OBJECTS:
        url = BASE.format(mate, generation)
        with urlopen(Request(url, method='HEAD'), timeout=30) as response:
            h = response.headers
            if h.get('x-goog-generation') != generation or int(h['Content-Length']) != size:
                raise ValueError(f'Object generation or length changed for mate {mate}')
            record = {'mate': mate, 'url': url, 'generation': generation, 'size_bytes': size,
                      'x_goog_hash': h.get('x-goog-hash'), 'etag': h.get('ETag'),
                      'last_modified': h.get('Last-Modified')}
            if not record['x_goog_hash'] or 'crc32c=' not in record['x_goog_hash']:
                raise ValueError(f'Missing publisher CRC32C for mate {mate}')
            records.append(record)
    payload = {'checked_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'method': 'HTTP HEAD only; no FASTQ bytes checked', 'objects': records}
    with args.output.open('x') as out:
        json.dump(payload, out, indent=2)
        out.write('\n')
    print('Recorded two versioned objects; no read content retrieved.')


if __name__ == '__main__':
    main()
