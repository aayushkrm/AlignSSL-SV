from itertools import product

from analysis.cmrg_control_capacity import capacity


def test_against_exhaustive_assignment():
    pool = {'a': {1: [0, 0, 1], 2: [1], 3: [0, 2]}, 'b': {4: [1, 2], 5: [0]}}
    options = [[None, *set(v)] for intervals in pool.values() for v in intervals.values()]
    for quota in product(range(3), repeat=3):
        expected = sum(
            None in assignment[:3] and tuple(assignment.count(i) for i in range(3)) == quota
            for assignment in product(*options)
        )
        assert capacity(pool, quota) == expected


def test_one_territory_cannot_supply_two_bins():
    assert capacity({'a': {1: [0, 1]}}, (1, 1)) == 0


def test_chromosome_cap_and_rare_bin():
    pool = {'a': {1: [0], 2: [0], 3: [1]}}
    assert capacity(pool, (2, 1)) == 0
    pool['b'] = {4: [0]}
    assert capacity(pool, (2, 1)) == 2
