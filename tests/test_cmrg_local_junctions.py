from itertools import product

import pytest

from analysis.cmrg_control_shifts import bounds
from analysis.cmrg_local_junctions import diagnostic


def test_against_every_alternate_start():
    for letters in product('AT', repeat=8):
        seq = ''.join(letters)
        for n in (1, 2):
            for i in range(2, 7-n):
                try:
                    lo, hi = bounds(seq, i, n)
                except ValueError:
                    continue
                if lo < 2 or hi+n+2 > len(seq):
                    continue
                alt = seq[:i]+seq[i+n:]
                reference = {seq[j:j+3] for j in range(len(seq)-2)}
                reference |= {''.join('T' if x == 'A' else 'A' for x in reversed(k))
                              for k in reference}
                expected = sum(alt[j:j+3] not in reference for j in range(len(alt)-2))
                assert diagnostic(seq, lo, hi, n, 3)['absent_starts'] == expected


def test_one_base_each_side():
    assert diagnostic('CAAGT', 1, 2, 1, 2)['crossing_starts'] == 0
    assert diagnostic('CAGT', 1, 1, 1, 2)['best_min_flank'] == 1


def test_ambiguous_or_inconsistent():
    with pytest.raises(ValueError):
        diagnostic('ACNGT', 2, 2, 1, 3)
    with pytest.raises(ValueError):
        diagnostic('ACGTAC', 2, 3, 1, 3)
