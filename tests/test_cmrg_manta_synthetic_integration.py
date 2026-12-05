"""Exercise literal VCF parsing on the retained synthetic Manta fixture."""
import gzip
import json
import random
from pathlib import Path

from analysis.cmrg_vcf_primitives import genotype_deletion_presence, parse_literal_deletions

ROOT = Path(__file__).resolve().parents[1] / 'results/manta_synthetic_deletion_positive_control_20261205_run02/job_1656718'


def records(path):
    with gzip.open(path, 'rt') as stream:
        return [line.rstrip().split('\t') for line in stream if not line.startswith('#')]


def test_retained_manta_literal_deletion_and_control():
    truth = json.loads((ROOT / 'fixture/truth.json').read_text())
    ref = ''.join(random.Random(truth['reference']['seed']).choices('ACGT', k=truth['reference']['length_bp']))
    expected = (truth['deletion']['start0'], truth['deletion']['end0'])
    for stage, name in [('candidate', 'candidateSV.vcf.gz'), ('scored', 'diploidSV.vcf.gz')]:
        rows = records(ROOT / 'outputs/positive' / stage / name)
        assert len(rows) == 1
        row = rows[0]
        alleles = parse_literal_deletions(int(row[1]), row[3], row[4], ref)
        assert len(alleles) == 1 and alleles[0].status == 'deletion'
        assert alleles[0].interval == expected
        if stage == 'scored':
            assert row[6] == 'PASS'
            assert genotype_deletion_presence(row[9].split(':')[0], alleles, target_allele_index=1).presence == 'present'
        assert records(ROOT / 'outputs/reference_control' / stage / name) == []
