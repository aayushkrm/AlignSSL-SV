import pytest
from analysis.cmrg_bwa_probe import anchors

ROW = dict(chrom='chr1', min_start0=1000, max_start0=1010, size=500)


def test_split_hard_clip_and_overlap():
    a = (0,'chr1',926,60,'80M71S')
    b = (2048,'chr1',1501,60,'75H76M')
    assert anchors(ROW,-75,[a,b,b]) == (75,66)
    assert anchors(ROW,-75,[(0,'chr1',926,60,'75M500D76M')]) == (75,66)


def test_wrong_orientation_secondary_and_shift():
    records = [(f,'chr1',926,60,'151M') for f in (16,256,4)]
    records += [(0,'chr1',927,60,'151M'),(2048,'chr2',926,60,'151M')]
    assert anchors(ROW,-75,records) == (0,0)


def test_short_query_raises():
    with pytest.raises(ValueError):
        anchors(ROW,-75,[(0,'chr1',926,60,'150M')])
