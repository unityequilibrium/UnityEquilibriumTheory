"""Physics tests for wave CO2: memory and order (uet_memory_and_order.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

mo = importlib.import_module("core.03_lanes.persistence.uet_memory_and_order")
co = importlib.import_module("core.03_lanes.persistence.uet_conflict_and_order")
pytestmark = pytest.mark.physics
RNG = np.random.default_rng(20270101)


def test_the_gains_are_those_of_the_quarrel_of_co1():
    assert mo.QUARREL == co.kept(2) and mo.PEACE == pytest.approx(co.kept(2) + co.effort(2))
    # one that goes on against one that burns nothing needs next to nothing to take all
    x = 1e-9
    assert x / (x + 0.0) - x == pytest.approx(mo.TAKE_ALL)


def test_order_between_two_stands_from_two_thirds_on():
    assert mo.STANDS == pytest.approx(2 / 3)
    for _ in range(300):
        w, q = RNG.uniform(0.01, 0.999), RNG.uniform(0.0, 1.0)
        if abs(w * q - 2 / 3) > 1e-9:
            assert mo.order_stands(w, q) == (w * q > 2 / 3)
    assert not mo.order_stands(0.6, 1.0) and not mo.order_stands(0.999, 0.5)


def test_gains_agree_with_chance_itself():
    rng = np.random.default_rng(5)
    for w, q in ((0.8, 0.7), (0.5, 0.3)):
        a = mo.play(w, q, (False, True), rng, 40000)
        assert a[0] == pytest.approx(mo.rememberer_against_taker(w, q), rel=0.04)
        assert a[1] == pytest.approx(mo.taker_against_rememberer(w, q), rel=0.02)
        assert mo.play(w, q, (False, False), rng, 20000) == pytest.approx(mo.among_rememberers(w), rel=0.02)
        assert mo.play(w, q, (True, True), rng, 20000) == pytest.approx(mo.among_takers(w), rel=0.02)


def test_a_few_can_start_it_when_they_meet_each_other_enough():
    for _ in range(50):
        w, q = RNG.uniform(0.05, 0.99, 2)
        r = mo.least_own_kind(w, q)
        gain = lambda r: r * mo.among_rememberers(w) + (1 - r) * mo.rememberer_against_taker(w, q)
        assert gain(r) == pytest.approx(mo.among_takers(w), rel=1e-10)
        assert gain(r + 0.01) > mo.among_takers(w) > gain(r - 0.01)
    assert mo.least_own_kind(0.9, 1.0) == pytest.approx(1 / 11) and mo.least_own_kind(0.9, 0.0) == 0.5
    assert mo.least_own_kind(0.9, 1.0) < 0.2 * co.least_to_start(10) / 10


def test_memory_does_not_help_against_outsiders_on_a_common_supply():
    # even if nobody in the group ever cheats, three of ten lose by stopping
    assert co.gain_of_joining(3, 10) < 0.0
    # while two that quarrel only with each other gain at once
    assert co.gain_of_joining(2, 2) > 0.0


def test_a_fading_trace_sets_how_often_they_must_meet():
    rng = np.random.default_rng(6)
    f, k = 3.0, 1.5
    wait = rng.exponential(1 / f, 200000)
    assert np.mean(rng.exponential(1 / k, 200000) > wait) == pytest.approx(mo.remembered(f, k), abs=0.005)
    for w in (0.7, 0.8, 0.95):
        least = mo.least_meetings(w, 2.0)
        assert least == pytest.approx(2.0 * 2 / (3 * w - 2))
        assert mo.order_stands(w, mo.remembered(1.001 * least, 2.0)) and not mo.order_stands(w, mo.remembered(0.999 * least, 2.0))
    assert mo.least_meetings(1.0, 1.0) == pytest.approx(2.0) and mo.least_meetings(0.66, 1.0) is None
