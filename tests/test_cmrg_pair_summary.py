import pytest
from analysis.cmrg_pair_summary import score
from cluster.cmrg_pair_probe import offsets


def test_geometry():
    assert not offsets(0,220)
    assert list(offsets(68,370)) == [-151]
    assert not offsets(69,370)


def test_exact_mates_require_both():
    row = dict(chrom='chr1', min_start0=1000, size=500)
    a = (65,'chr1',801,60,'151M')
    b = (145,'chr1',1520,30,'151M')
    assert score(row,370,-200,[b,a]) == (1,1)
    for index,value,expected in [(0,129,(0,0)),(2,1521,(0,0)),(3,255,(1,0)),(4,'150M1S',(0,0))]:
        other = list(b)
        other[index] = value
        assert score(row,370,-200,[a,other]) == expected
    with pytest.raises(ValueError):
        score(row,370,-200,[a])
