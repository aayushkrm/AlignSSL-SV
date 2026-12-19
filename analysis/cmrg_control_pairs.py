"""Post hoc comparison of four nearby record pairs, without caller output."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PAIRS = [('chr14', 105149868, 105149961), ('chr17', 1128725, 1128860),
         ('chr2', 241765455, 241765486), ('chr22', 42634572, 42634685)]
FASTA = '/scratch/igorno-alignssl-del-pilot/setup_20261205_attempt03/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna'
SAMTOOLS = '/home/igorno/miniconda3/envs/celllines/bin/samtools'


def load(path, column, sha, targets=PAIRS):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(path)
    wanted = {(row[0], str(row[column])) for row in targets}
    calls = {}
    with gzip.open(path, 'rt') as stream:
        for line in stream:
            if line.startswith('#'):
                continue
            chrom, pos, _, ref, alt, _, filt, _, fmt, data = line.split()
            key = chrom, pos
            if key in wanted:
                if key in calls or set(ref + alt) - set('ACGT'):
                    raise ValueError(key)
                calls[key] = ref, alt, data.split(':')[fmt.split(':').index('GT')], filt
    return [calls[row[0], str(row[column])] for row in targets]


def compare(cache):
    left = load(cache / 'HG002_GRCh38_CMRG_SV_v1.00.vcf.gz', 1,
                '06a8740ad93dd0ede325fcf04c85f687a835699da715c72bdcfade5d588fd19e')
    right = load(cache / 'HG002_GRCh38_v5.0q_stvar.vcf.gz', 2,
                 'd66b2d2496ff5418763813d3195599007dbff950514d10e5bc27b6c8b76e34b8')
    regions = [f'{c}:{p-200}-{max(p+len(a[0]), q+len(b[0]))+199}'
               for (c, p, q), a, b in zip(PAIRS, left, right)]
    helper = Path(__file__).resolve().parents[2] / 'tools/cluster.sh'
    command = ([helper, f'{SAMTOOLS} faidx {FASTA} ' + ' '.join(regions)]
               if len(sys.argv) == 2 else ['samtools', 'faidx', sys.argv[2], *regions])
    output = subprocess.check_output(command, text=True)
    sequences = {}
    for record in output.split('>')[1:]:
        name, *lines = record.splitlines()
        sequences[name] = ''.join(lines).upper()
    results = []
    for region, (c, p, q), a, b in zip(regions, PAIRS, left, right):
        seq = sequences[region]
        if len(seq) != max(len(a[0]), q-p+len(b[0])) + 400 or set(seq) - set('ACGT'):
            raise ValueError(region)
        alleles = []
        for offset, (ref, alt, gt, filt) in zip((200, 200+q-p), (a, b)):
            if seq[offset:offset+len(ref)] != ref:
                raise ValueError('REF mismatch ' + region)
            alleles.append(seq[:offset] + alt + seq[offset+len(ref):])
        results.append(dict(region=region, positions=[p,q], gt=[a[2],b[2]], filters=[a[3],b[3]],
                            net_deletion_bp=[len(seq)-len(x) for x in alleles],
                            reference_sha256=hashlib.sha256(seq.encode()).hexdigest(),
                            same_single_record_alt=alleles[0] == alleles[1]))
    return results


if __name__ == '__main__':
    print(json.dumps(compare(Path(sys.argv[1])), indent=2))
