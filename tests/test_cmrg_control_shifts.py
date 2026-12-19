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


def test_joint_gate_requires_same_placement():
    from analysis.cmrg_control_shifts import placement_flags
    masks = [[(1800, 2250)], [(1700, 2300)]]
    flags = [placement_flags(x, 50, masks, [(0, 4051)], {2051}) for x in (2000, 2001)]
    assert flags == [(True, True, False), (False, True, True)]
    assert not any(map(all, flags))


def test_territory_exact_margin_and_left_boundary():
    from analysis.cmrg_control_shifts import placement_flags
    masks = [[(0, 5000)]] * 2
    assert placement_flags(2000, 50, masks, [(0, 4050)], {2000}) == (True, True, True)
    assert placement_flags(1999, 50, masks, [(0, 4050)], {1999}) == (True, False, True)
