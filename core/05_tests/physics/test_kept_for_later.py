"""Physics tests for wave KL1: what keeps a difference for later (uet_kept_for_later.py)."""

from __future__ import annotations

import importlib
from math import exp, log

import numpy as np
import pytest

kl = importlib.import_module("core.03_lanes.persistence.uet_kept_for_later")
pytestmark = pytest.mark.physics


def test_two_states_need_a_slope_above_that_of_the_supply():
    # any way of opening: compare the folds found with the slope condition, for random smooth rates
    rng = np.random.default_rng(3)
    x = np.linspace(1e-4, 1 - 1e-4, 100001)
    seen = set()
    for _ in range(40):
        total, mid, wide = rng.uniform(0.5, 9), rng.uniform(0.2, 0.8), rng.uniform(0.05, 0.6)
        rate = lambda y: np.exp(total * np.tanh((y - mid) / wide))
        slope = total / wide / np.cosh((x - mid) / wide) ** 2
        two = bool(np.any(slope > 1 / (x * (1 - x))))
        assert (kl.folds(rate) is not None) == two
        if slope.max() < 4:
            assert not two
        seen.add(two)
    assert seen == {True, False}
    assert np.min(1 / (x * (1 - x))) == pytest.approx(4.0, abs=1e-6)
    # steady growth of the log: just below and just above four
    assert kl.folds(lambda y: np.exp(3.99 * y)) is None and kl.folds(lambda y: np.exp(4.01 * y)) is not None


def test_opened_by_heat_the_limit_is_four():
    rng = np.random.default_rng(4)
    for _ in range(25):
        T0, q = rng.uniform(50, 1000), rng.uniform(20, 5000)
        B = kl.least_bar(q, T0)
        assert kl.apart(B, q, T0) == pytest.approx(4.0)
        assert kl.folds(kl.by_heat(0.999 * B, q, T0)) is None and kl.heat_folds(0.999 * B, q, T0) is None
        B *= rng.uniform(1.01, 5)
        assert kl.folds(kl.by_heat(B, q, T0)) == pytest.approx(kl.heat_folds(B, q, T0), abs=2e-5)
        rate = kl.by_heat(B, q, T0, v=7.0)
        assert log(rate(1.0) / rate(0.0)) == pytest.approx(kl.apart(B, q, T0), rel=1e-10)


def test_followed_in_time_the_same_supply_is_lit_or_unlit():
    # independent route: heat and share as two quantities, started off the line that joins them
    B, q, T0, v = 9000.0, 1500.0, 300.0, 1.0
    rate = kl.by_heat(B, q, T0, v)
    s = (kl.stay(rate, kl.heat_folds(B, q, T0)[0]) * kl.stay(rate, kl.heat_folds(B, q, T0)[1])) ** 0.5
    low, mid, high = kl.states(rate, s)
    assert kl.fed_fire(B, q, T0, v, s, 0.0, T0, 60)[0] == pytest.approx(low, rel=1e-4)
    x, T = kl.fed_fire(B, q, T0, v, s, 0.0, 1500.0, 60)
    assert x == pytest.approx(high, abs=1e-5) and T == pytest.approx(T0 + q * x, abs=1e-3)
    assert kl.fed_fire(B, q, T0, v, s, 0.98 * mid, T0 + q * 0.98 * mid, 60)[0] == pytest.approx(low, rel=1e-3)
    assert kl.fed_fire(B, q, T0, v, s, 1.02 * mid, T0 + q * 1.02 * mid, 60)[0] == pytest.approx(high, abs=1e-4)
    # below the limit the start does not matter
    B = 0.8 * kl.least_bar(q, T0)
    s = kl.stay(kl.by_heat(B, q, T0, v), 0.4)
    assert kl.fed_fire(B, q, T0, v, s, 0.0, T0, 60)[0] == pytest.approx(0.4, abs=1e-4)
    assert kl.fed_fire(B, q, T0, v, s, 1.0, T0 + q, 60)[0] == pytest.approx(0.4, abs=1e-4)


def test_opened_by_copies():
    for k in (1.0, 1e3, 1e8):
        assert kl.folds(kl.by_copies(1.0, k)) is None
        assert len(kl.states(kl.by_copies(1.0, k), 2.0 / k)) == 1
    # no leak at all: a trace is enough past s k = 1 and useless before (states are found to one step of the grid, 5e-6)
    s_k, h = 2.5, 1e-3
    for start, want in ((1e-9, 1 - 1 / s_k), (0.9, 1 - 1 / s_k)):
        x = start
        for _ in range(60000):
            x += h * (s_k * x * (1 - x) - x)
        assert x == pytest.approx(want, abs=1e-6)
    assert kl.states(kl.by_copies(0.0, s_k), 1.0) == pytest.approx([1 - 1 / s_k], abs=5e-6) and kl.states(kl.by_copies(0.0, 0.9), 1.0) == []
    # by twos: 27, and 28 times the wait
    assert kl.folds(kl.by_copies(1.0, 26.9, 2)) is None and kl.folds(kl.by_copies(1.0, 27.1, 2)) is not None
    twos = kl.by_copies(1.0, 27.0, 2)
    assert twos(1.0) / twos(0.0) == 28.0 and kl.folds(kl.by_copies(1.0, 27.001, 2))[0] == pytest.approx(1 / 3, abs=0.01)


def test_the_form_brings_the_end_nearer_and_uses_no_more():
    B, q, T0 = 9000.0, 1500.0, 300.0
    Z, rate = kl.apart(B, q, T0), kl.by_heat(B, q, T0)
    alone = -log(0.01) / rate(0.0)  # held at the outside temperature
    assert kl.time_to_use(lambda x: rate(0.0), 0.99) == pytest.approx(alone, rel=1e-8)
    lit = kl.time_to_use(rate, 0.99, start=0.5)
    assert alone / exp(Z) < lit < alone / 1e3
    # used up in the end either way: follow the store by hand
    for r in (rate, lambda x: rate(0.0)):
        x, t, end = 0.5, 0.0, kl.time_to_use(r, 0.999, start=0.5)
        n = 40000
        for _ in range(n):
            k1 = (1 - x) * r(x)
            x += end / n * (1 - x - 0.5 * end / n * k1) * r(x + 0.5 * end / n * k1)
        assert x == pytest.approx(0.999, abs=1e-5)


def test_the_part_reached_against_drawn_pushes():
    rng = np.random.default_rng(5)
    b, v, w, a, t = 3.0, 40.0, 2.0, 0.3, 1.5
    first = rng.exponential(1 / (w * exp(-a * b)), 400000)
    left = np.where(first < t, np.exp(-v * exp(-b) * first), 0.0)
    assert kl.reached(b, v, w, a, t) == pytest.approx(left.mean(), abs=4 * left.std() / 400000**0.5)


def test_a_bar_neither_too_low_nor_too_high():
    v, w, a, t = 1e13, 1.0, 0.3, 1e16
    low, high = kl.window(v, w, a, t)
    assert low == pytest.approx(42.76, abs=0.01) and high == pytest.approx(122.8, abs=0.1)
    # at the lower edge half is left, at the upper the first push is as likely as not
    assert kl.reached(low, v, w, a, t) == pytest.approx(0.5, abs=1e-3)
    assert kl.reached(high, v, w, a, t) == pytest.approx(1 - exp(-1), abs=1e-3)
    assert kl.reached(low + 10, v, w, a, t) > 0.99 and kl.reached(high - 10, v, w, a, t) > 0.99
    assert kl.reached(low - 20, v, w, a, t) < 1e-5 and kl.reached(high + 20, v, w, a, t) < 0.01
    # the window opens at a definite age
    age = (v**a / w) ** (1 / (1 - a))
    assert kl.window(v, w, a, 0.99 * age) is None and kl.window(v, w, a, 1.01 * age) is not None
    assert a * log(v * age) == pytest.approx(log(w * age))
    # pushes hindered as much as the leak: gone before, whatever the bar
    assert kl.window(v, w, 1.0, t) is None and max(kl.reached(b, v, w, 1.0, 1e30) for b in range(80)) < 1.1e-13


def test_sizes():
    assert kl.apart(24400, 1930, 300) == pytest.approx(70.4, abs=0.1)
    bar = kl.least_bar(1930, 300)
    assert bar == pytest.approx(1387, abs=1)
    assert exp(bar / 300) / 1e13 == pytest.approx(1.0e-11, rel=0.05)
    # Pascal 2012, half-lives at room temperature: 74 kJ/mol for a second, 129 for a hundred years
    assert kl.bar_to_wait(1.0 / log(2), 300) == pytest.approx(74, abs=2)
    assert kl.bar_to_wait(3.156e9 / log(2), 300) == pytest.approx(129, abs=2)
