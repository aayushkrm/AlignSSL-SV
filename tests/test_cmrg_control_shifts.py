import gzip
from itertools import product

import pytest

from analysis.cmrg_control_shifts import bounds, track_hits


def test_all_binary_seven_base_sequences():
    for seq in map(''.join, product('AC', repeat=7)):
        for n in range(1, 7):
            alts = [seq[:i]+seq[i+n:] for i in range(8-n)]
            for start, alt in enumerate(alts):
                expected = [i for i, val in enumerate(alts) if val == alt]
                if 0 in expected or 7-n in expected:
                    with pytest.raises(ValueError):
                        bounds(seq, start, n)
                else:
                    lo, hi = bounds(seq, start, n)
                    assert list(range(lo,hi+1)) == expected


def test_ambiguous_boundary():
    with pytest.raises(ValueError):
        bounds('NAAAG', 2, 1)


def test_half_open_cuts(tmp_path):
    path = tmp_path / 'track.gz'
    with gzip.open(path, 'wt') as stream:
        stream.write('chr1\t3\t6\nchr1\t5\t7\nchr2\t1\t9\n')
    assert track_hits(path, {'chr1':[2,3,5,6,7]}) == {'chr1':{3,5,6}}
