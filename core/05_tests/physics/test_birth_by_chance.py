"""Physics tests for wave FB2: what luck can start (uet_birth_by_chance.py)."""

from __future__ import annotations

import importlib
from math import exp, log

import numpy as np
import pytest

bc = importlib.import_module("core.03_lanes.persistence.uet_birth_by_chance")
pytestmark = pytest.mark.physics


def test_reach_of_luck_in_the_whole_visible_universe():
    n = bc.tries()
    assert n == pytest.approx(4.355e110, rel=1e-3)
    reach = bc.reach_of_luck(n)
    assert reach == pytest.approx(254.8, abs=0.1) and n * exp(-reach) == pytest.approx(1.0)
    assert reach * bc.K_B * 300.0 == pytest.approx(1.06e-18, rel=0.01)
    assert bc.reach_of_luck(1e4 * n) - reach == pytest.approx(9.21, abs=0.01)
    assert 2e-5 / (bc.K_B * 300.0) > 1e13 * reach


def test_stages_that_stay_add_up_and_one_leap_multiplies():
    assert bc.stages_needed(1000.0, bc.reach_of_luck(bc.tries())) == 4
    assert bc.stages_needed(250.0, 254.8) == 1
    for m in (1, 2, 5, 9):
        assert bc.climb(m, 3.0, 0.0) == pytest.approx(3.0 * m) and bc.climb_formula(m, 3.0, 0.0) == 3.0 * m
    height = 30.0
    times = [m * exp(height / m) for m in (1, 2, 5)]
    assert times[0] > 1e6 * times[1] > 1e8 * times[2]


def test_stages_that_do_not_stay_multiply_again():
    for m in (1, 2, 4, 7):
        for fall in (0.01, 0.5, 20.0):
            assert bc.climb(m, 2.0, fall) == pytest.approx(bc.climb_formula(m, 2.0, fall), rel=1e-5)
    assert bc.climb(6, 1.0, 1e-9) == pytest.approx(6.0, rel=1e-6)
    ratio = bc.climb(8, 1.0, 100.0) / bc.climb(7, 1.0, 100.0)
    assert ratio == pytest.approx(101.0, rel=0.02)


def test_the_climb_agrees_with_chance_itself():
    rng, m, t, fall = np.random.default_rng(3), 4, 1.0, 0.7
    total, runs = 0.0, 20000
    for _ in range(runs):
        i = 0
        while i < m:
            rate = 1.0 / t + (fall if i else 0.0)
            total += rng.exponential(1.0 / rate)
            i = i + 1 if rng.random() * rate < 1.0 / t else 0
    assert total / runs == pytest.approx(bc.climb(m, t, fall), rel=0.03)


def test_with_no_seed_nothing_ever_begins():
    assert bc.time_to_size(3, 1.0, 0.0, 0.1, 2.0) == float("inf")
    slow = [bc.time_to_size(5, 1.0, s, 0.1, 3.0) for s in (1e-2, 1e-4, 1e-6)]
    assert slow[1] / slow[0] == pytest.approx(100.0, rel=0.05) and slow[2] / slow[1] == pytest.approx(100.0, rel=0.01)


def test_time_to_a_size_from_its_equations_and_from_chance():
    size, g, s, b, p = 6, 1.0, 0.5, 0.2, 2.0
    a, one = np.zeros((size, size)), np.ones(size)
    for n in range(size):
        up, down = g * n + s, (b * n + p) if n else 0.0
        a[n, n] = up + down
        if n + 1 < size:
            a[n, n + 1] = -up
        if n:
            a[n, n - 1] = -down
    exact = np.linalg.solve(a, one)[0]
    assert bc.time_to_size(size, g, s, b, p) == pytest.approx(exact, rel=1e-10)
    assert bc.play(size, g, s, b, p, np.random.default_rng(4), 4000) == pytest.approx(exact, rel=0.06)


def test_luck_fades_faster_than_any_power_of_the_least_size():
    # the floor is raised so that the least size is n*, the seed and the gain kept
    sizes = np.array([5, 10, 20, 40, 80])
    t = np.array([bc.time_to_size(int(n), 1.0, 0.1, 0.0, float(n)) for n in sizes])
    assert bc.least_grains(1.0, 0.0, 7.0) == 7.0 and bc.least_grains(1.5, 0.5, 7.0) == 7.0
    slope = np.diff(np.log(t)) / np.diff(np.log(sizes))
    assert np.all(np.diff(slope) > 0.0) and slope[-1] > 20.0
    # in proportion to the size in the exponent: about one factor e for each grain
    per_grain = np.diff(np.log(t)) / np.diff(sizes)
    assert np.all(np.diff(per_grain) > 0.0) and per_grain[-1] == pytest.approx(1.0, abs=0.005)
