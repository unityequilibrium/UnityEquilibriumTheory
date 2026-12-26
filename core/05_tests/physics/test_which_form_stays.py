"""Physics tests for wave FB3: which form stays when several can live on one difference (uet_which_form_stays.py)."""

from __future__ import annotations

import importlib
from math import inf

import numpy as np
import pytest

wf = importlib.import_module("core.03_lanes.persistence.uet_which_form_stays")
pytestmark = pytest.mark.physics
RNG = np.random.default_rng(20261229)
FIRST, BETTER = (1.0, 0.5, 0.3, 1.0), (1.0, 0.3, 0.3, 1.0)


def test_the_self_starter_that_needs_least_stays_whoever_was_first():
    for _ in range(12):
        n = int(RNG.integers(2, 5))
        g = RNG.uniform(0.5, 3.0, n)
        need = np.sort(RNG.uniform(0.2, 1.0, n)) + 0.25 * np.arange(n)
        order = RNG.permutation(n)
        forms = [(g[i], g[i] * need[i], 0.0, inf) for i in range(n)]
        forms = [forms[i] for i in order]
        best = int(np.argmin(order))
        start = np.full(n, 1.0)
        start[best] = 1e-3
        s, leak = RNG.uniform(3.0, 6.0), RNG.uniform(0.2, 1.0)
        _, y = wf.together(forms, s, leak, start, 0.0, 400.0)
        assert y[0, -1] == pytest.approx(need[0], rel=1e-4)
        assert np.argmax(y[1:, -1]) == best and np.delete(y[1:, -1], best).max() < 1e-4 * y[1 + best, -1]
        # what goes through forms is the supply less the leak, the most among all the forms alone
        through = forms[best][1] * y[1 + best, -1]
        assert through == pytest.approx(s - leak * need[0], rel=1e-4)
        assert all(through > s - leak * x for x in need[1:])


def test_a_slowly_filled_difference_starts_the_same_one_first_and_a_strong_supply_another():
    thrifty, fast = (1.0, 0.5, 0.0, inf), (4.0, 3.0, 0.0, inf)
    assert wf.least_difference(1.0, 0.5) == pytest.approx(0.5) and wf.least_difference(4.0, 3.0) == pytest.approx(0.75)
    # the difference creeps up to 0.667: the thrifty one turns from fading to growing as it passes 0.5, the fast one never turns
    t, y = wf.together([thrifty, fast], 0.2, 0.3, [1e-6, 1e-6], 0.0, 12.0)
    turn = int(np.argmin(y[1]))
    assert 0 < turn < len(t) - 1 and y[0, turn] == pytest.approx(0.5, abs=0.02) and 0.6 < y[0, -1] < 0.667
    assert np.all(np.diff(y[2][y[2] > 1e-12]) < 0.0) and y[2, -1] < 1e-3 * y[1, -1]
    t, y = wf.together([thrifty, fast], 20.0, 1.0, [1e-3, 1e-3], 5.0, 300.0)
    early = np.argmax(t > 0.6)
    assert y[2, early] > 100 * y[1, early] and y[1, -1] > 1e4 * max(y[2, -1], 1e-12)


def test_burn_per_form_does_not_decide():
    # the winner may be the one that burns more or less per unit of store
    for g, b in ((0.2, 0.1), (20.0, 10.0)):
        _, y = wf.together([(g, b, 0.0, inf), (1.0, 0.8, 0.0, inf)], 5.0, 1.0, [0.1, 0.1], 0.0, 600.0)
        assert y[1, -1] > 1e3 * y[2, -1]


def test_least_difference_with_a_floor():
    for _ in range(20):
        g, b, p, k = RNG.uniform(0.3, 3.0, 4)
        least = wf.least_difference(g, b, p, k)
        f = np.geomspace(1e-4, 1e4, 200001)
        assert ((p + b * f) * (1 + f / k) / (g * f)).min() == pytest.approx(least, rel=1e-6)
        assert wf.sizes_at(0.999 * least, g, b, p, k) is None
        small, rest = wf.sizes_at(1.001 * least, g, b, p, k)
        for x in (small, rest):
            assert g * 1.001 * least * x / (1 + x / k) == pytest.approx(p + b * x, rel=1e-9)
        assert small < rest
    assert wf.sizes_at(0.1, 1.0, 2.0, 1e-3, 1.0) is None


def test_the_first_one_can_keep_a_better_one_out():
    s, leak = 3.0, 1.0
    assert wf.least_difference(*BETTER) < wf.least_difference(*FIRST)
    rest = wf.sizes_at(3.0, *FIRST)[1]
    _, y = wf.together([FIRST], s, leak, [rest], 3.0, 200.0)
    held, size = y[0, -1], y[1, -1]
    assert held < s / leak and s - leak * held == pytest.approx(FIRST[2] + FIRST[1] * size, rel=1e-5)
    free, taken = wf.push_to_enter(BETTER, s / leak), wf.push_to_enter(BETTER, held)
    assert taken > 1.5 * free
    push = 0.5 * (free + taken)
    # the same push: enough on the empty field, too little where another is
    _, y = wf.together([BETTER], s, leak, [push], s / leak, 200.0)
    assert y[1, -1] > push
    _, y = wf.together([FIRST, BETTER], s, leak, [size, push], held, 200.0)
    assert y[2, -1] == 0.0 and y[1, -1] == pytest.approx(size, rel=1e-4)


def test_a_large_enough_push_lets_the_better_one_take_the_place():
    s, leak = 1.9, 0.3
    one = (1.0, 0.5, 0.3, 1.0)
    better = (4.0, 0.3, 0.3, 1.0)
    _, y = wf.together([one], s, leak, [2.0], 2.0, 300.0)
    held, size = y[0, -1], y[1, -1]
    need = wf.push_to_enter(better, held)
    _, y = wf.together([one, better], s, leak, [size, 0.8 * need], held, 300.0)
    assert y[2, -1] == 0.0
    _, y = wf.together([one, better], s, leak, [size, 1.5 * need], held, 300.0)
    assert y[1, -1] == 0.0 and y[2, -1] > need
    assert y[0, -1] < wf.least_difference(*one)
