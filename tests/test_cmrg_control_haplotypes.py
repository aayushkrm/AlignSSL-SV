import gzip

import pytest

from analysis.cmrg_control_haplotypes import Record, collect, evaluate, reconstruct


def test_spanning_deletion_and_snp_on_other_column():
    rows = [Record(10, 'ACG', 'A', '0|1'), Record(12, 'G', '*', '0|1'),
            Record(12, 'G', 'T', '1|0')]
    assert reconstruct('ACGT', 10, rows) == ['ACTT', 'AT']


@pytest.mark.parametrize('marker', [
    Record(12, 'G', '*', '1|0'),
    Record(10, 'A', '*', '0|1'),
    Record(13, 'T', '*', '0|1'),
])
def test_unexplained_star(marker):
    with pytest.raises(ValueError, match='unresolved spanning deletion'):
        reconstruct('ACGT', 10, [Record(10, 'ACG', 'A', '0|1'), marker])


def test_orders_and_multiallelic():
    left = [Record(10, 'A', 'T,G', '2|1')]
    right = [Record(10, 'A', 'T,G', '1|2')]
    assert evaluate('A', 10, [left, right])['matching_orders'] == ['swapped']
    assert evaluate('A', 10, [left, left])['matching_orders'] == ['direct']
    assert evaluate('A', 10, [[], []])['matching_orders'] == ['direct', 'swapped']


def test_equal_lengths_different_sequences():
    result = evaluate('ACG', 10, [[Record(10, 'AC', 'A', '1|0')],
                                 [Record(11, 'CG', 'C', '1|0')]])
    assert result['same_diploid'] is False
    assert result['equal_columns'] == [[False, False], [False, True]]


@pytest.mark.parametrize('row,reason', [
    (Record(9, 'TA', 'T', '1|0'), 'boundary'),
    (Record(12, 'GT', 'G', '1|0'), 'boundary'),
    (Record(11, 'T', 'A', '1|0'), 'REF'),
    (Record(11, 'C', '<DEL>', '1|0'), 'ALT'),
    (Record(11, 'C', 'A', '0/1'), 'GT'),
    (Record(11, 'C', 'A', '2|0'), 'GT'),
    (Record(11, 'C', 'A', '1|0', 'LowQual'), 'filtered'),
    (Record(11, 'C', 'A', '1|0'), 'overlapping'),
    (Record(12, 'G', 'A', '1|0', ps='2'), 'phase sets'),
])
def test_uncertain(row, reason):
    result = evaluate('ACG', 10, [[Record(10, 'AC', 'A', '1|0'), row], []])
    assert result['same_diploid'] is None
    assert reason in result['uncertainty']


def test_end_overlap(tmp_path):
    path = tmp_path / 'calls.gz'
    with gzip.open(path, 'wt') as stream:
        stream.write('chr1\t8\t.\tA\t<DEL>\t.\tPASS\tEND=10\tPS:GT\t8:1|0\n')
    rows, = collect(path, [('chr1', 10, 12)])
    assert rows[0].end == 10
    assert rows[0].ps == '8'
    assert 'boundary' in evaluate('ACG', 10, [rows, []])['uncertainty']


def test_shared_deletion_different_dosage():
    groups = [[Record(10, 'ACG', 'A', gt)] for gt in ('1|1', '0|1')]
    result = evaluate('ACGT', 10, groups)
    assert result['net_deletion_bp'] == [[2, 2], [0, 2]]
    assert result['equal_columns'] == [[False, True], [False, True]]
    assert result['same_diploid'] is False


def test_repeated_chromosome_does_not_silently_overwrite_window(tmp_path):
    from analysis.cmrg_control_haplotypes import compare
    with pytest.raises(ValueError, match='one window per chromosome'):
        compare(tmp_path, [('chr16', 201, 201), ('chr16', 900, 900)])
