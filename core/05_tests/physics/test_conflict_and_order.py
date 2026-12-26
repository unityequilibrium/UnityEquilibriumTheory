"""Physics tests for wave CO1: conflict and order (uet_conflict_and_order.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

co = importlib.import_module("core.03_lanes.persistence.uet_conflict_and_order")
pytestmark = pytest.mark.physics
RNG = np.random.default_rng(20261231)


def test_efforts_settle_at_the_known_rest_from_any_start():
    for m in (2, 3, 6, 10):
        for _ in range(5):
            v = RNG.uniform(0.5, 5.0)
            x = co.settle(m, v, RNG.uniform(0.01, 0.5, m) * v)
            assert np.allclose(x, co.effort(m, v), rtol=1e-6)
            assert v * x[0] / x.sum() - x[0] == pytest.approx(co.kept(m, v), rel=1e-5)
            assert x.sum() / v == pytest.approx(co.burnt_share(m), rel=1e-6)
    assert co.burnt_share(10) == pytest.approx(0.9)


def test_nobody_gains_by_changing_alone():
    for m in (2, 5, 9):
        x = co.effort(m)
        tries = np.linspace(0.0, 1.0, 20001)
        left = tries / (tries + (m - 1) * x) - tries
        assert left.max() <= co.kept(m) + 1e-12 and tries[left.argmax()] == pytest.approx(x, abs=1e-4)


def test_the_supply_is_all_counted():
    for m in (1, 2, 7, 50):
        assert m * (co.effort(m, 3.0) + co.kept(m, 3.0)) == pytest.approx(3.0)
    assert co.effort(1) == 0.0 and co.kept(1) == 1.0


def test_order_within_moves_the_quarrel_up_and_only_one_group_ends_it():
    members = 60
    burnt = [co.burnt_share(members // n) for n in (1, 2, 6, 20, 30, 60)]
    assert np.all(np.diff(burnt) < 0.0) and burnt[-1] == 0.0 and burnt[-2] == 0.5
    # pairs save almost nothing
    assert burnt[0] - burnt[1] < 0.02


def test_a_few_cannot_start_it():
    assert co.least_to_start(10) == 8 and co.least_to_start(100) == 91
    for m in range(3, 300, 7):
        k = co.least_to_start(m)
        assert k > co.least_to_start_formula(m) >= k - 1 - 1e-9 and k > 0.6 * m
        assert co.gain_of_joining(m, m) > 0.0
    for m, k in ((10, 3), (100, 50)):
        assert co.gain_of_joining(k, m) < 0.0 < co.gain_of_the_rest(k, m)
    assert co.gain_of_the_rest(4, 10) == pytest.approx(1 / 49 - 1 / 100)
    # two alone have nobody left to fight
    assert co.least_to_start(2) == 2


def test_joining_seen_in_the_settled_quarrel_itself():
    m, k, v = 10, 4, 1.0
    before = co.settle(m, v)
    after = co.settle(m - k + 1, v)
    own = lambda x: v * x[0] / x.sum() - x[0]
    assert own(after) - k * own(before) == pytest.approx(co.gain_of_joining(k, m, v), rel=1e-5)


def test_another_saving_can_start_small_groups():
    m = 10
    need = co.kept(m) - co.kept(m - 1) / 2
    assert co.least_to_start(m, saving=1.01 * need) == 2 and co.least_to_start(m, saving=0.99 * need) > 2


def test_a_rule_can_be_too_dear():
    for m in (2, 5, 40):
        c = co.dearest_rule(m, 2.0)
        assert c == pytest.approx(co.effort(m, 2.0))
        assert 2.0 / m - 0.99 * c > co.kept(m, 2.0) > 2.0 / m - 1.01 * c
