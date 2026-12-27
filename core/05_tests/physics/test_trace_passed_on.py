"""Physics tests for wave TP1: the trace handed from maker to copy (uet_trace_passed_on.py)."""

from __future__ import annotations

import importlib
from math import exp, inf, log

import numpy as np
import pytest

tp = importlib.import_module("core.03_lanes.persistence.uet_trace_passed_on")
mc = importlib.import_module("core.03_lanes.persistence.uet_making_another")
pytestmark = pytest.mark.physics
REST = (1.0, 0.5, 1.0)


def test_chance_of_a_true_copy_by_copying_marks():
    rng = np.random.default_rng(1)
    for length, error in ((5, 0.1), (40, 0.02)):
        whole = (rng.random((40000, length)) > error).all(axis=1).mean()
        assert whole == pytest.approx(tp.true_copy(length, error), abs=0.01)


def test_the_length_is_where_the_kind_only_just_holds():
    rng = np.random.default_rng(2)
    for _ in range(60):
        e, t = 10 ** rng.uniform(-5, -1), rng.uniform(0.5, 5.0)
        h, k = rng.uniform(0.02, 0.9) * log(2) / t, 10 ** rng.uniform(-5, -1)
        for keeps in (False, True):
            n = tp.longest(e, t, h, k, keeps)
            assert tp.round_gain(n, e, t, h, k, keeps) == pytest.approx(1.0, abs=1e-9)
            assert tp.round_gain(0.9 * n, e, t, h, k, keeps) > 1.0 > tp.round_gain(1.1 * n, e, t, h, k, keeps)
        assert tp.longest(e, t, h, k, True) > tp.longest(e, t, h, k)
        assert tp.longest(e, t, 1.01 * log(2) / t, k) == tp.longest(e, t, 1.01 * log(2) / t, k, True) == 0.0


def test_known_limits():
    # nothing strikes, nothing fades: ln 2 over the error; nearer the smaller the error
    miss = [abs(tp.longest(e, 3.0) * e / log(2) - 1) for e in (1e-2, 1e-3, 1e-4)]
    assert miss[0] > 5 * miss[1] > 25 * miss[2] and tp.longest(0.01, 3.0) == pytest.approx(69, abs=0.5)
    assert tp.longest(1e-9, 1.0) == pytest.approx(6.93e8, rel=1e-3)
    assert tp.longest(0.0, 1.0) == inf == tp.longest(0.1, 1.0, keeps=True)
    # perfect copies that fade: L k T = ln 2, whichever way they are dealt out
    assert tp.longest(0.0, 2.0, fading=0.01) == pytest.approx(log(2) / 0.02) == tp.longest(0.0, 2.0, fading=0.01, keeps=True)
    # copies nearly always wrong: the old one is alone and any blow ends it
    assert tp.longest(0.999, 1.0, blow=0.1, keeps=True) < 0.5


def rounds(rng, length, error, t, blow, fading, keeps, start=3000, n=12):
    """Members with a true trace, round after round, by chance itself."""
    count = start
    for _ in range(n):
        live = rng.binomial(count, exp(-blow * t))
        # a trace is true at the end of the round if no mark has faded
        live = (rng.exponential(1 / (fading * length), live) > t).sum()
        fresh = live if keeps else 2 * live
        count = (live if keeps else 0) + rng.binomial(fresh, (1 - error) ** length)
    return count / start


def test_chance_itself_keeps_or_loses_the_trace_on_the_two_sides():
    rng = np.random.default_rng(3)
    for keeps in (False, True):
        e, t, h, k = 0.02, 1.5, 0.1, 0.004
        n = tp.longest(e, t, h, k, keeps)
        for length, sign in ((int(0.8 * n), 1), (int(1.25 * n), -1)):
            seen = log(rounds(rng, length, e, t, h, k, keeps)) / 12
            assert np.sign(seen) == sign and seen == pytest.approx(log(tp.round_gain(length, e, t, h, k, keeps)), abs=0.02)


def test_what_is_above_the_bare_need_is_what_the_kind_can_remember_with():
    h, e = 0.2, 1e-3
    bare = mc.least_gain_of_kind(h, *REST)
    assert tp.longest_at_gain(bare * (1 + 1e-9), REST, e, h) < 1e-3
    lengths = [tp.longest_at_gain(bare * x, REST, e, h) for x in (0.99, 1.05, 1.2, 1.5, 3.0)]
    assert lengths[0] == 0.0 and all(a < b for a, b in zip(lengths, lengths[1:])) and lengths[-1] < log(2) / e
    assert tp.longest_at_gain(2.95, REST, e, 1e-6) == 0.0
    t = mc.quickest((bare * 1.2, *REST))[1]
    assert lengths[2] * e == pytest.approx(log(2) - h * t, rel=1e-3)
    assert tp.longest_at_gain(bare * 1.2, REST, e, h, 0.001) < 0.5 * lengths[2]


def test_a_longer_trace_leaves_a_stronger_difference_standing():
    h, e = 0.2, 1e-3
    g = [tp.least_gain_for_trace(n, REST, e, h, 1e-4) for n in (10, 100, 300, 500)]
    assert all(a < b for a, b in zip(g, g[1:])) and g[0] > mc.least_gain_of_kind(h, *REST)
    for n, x in zip((10, 100, 300, 500), g):
        t = mc.quickest((x, *REST))[1]
        assert tp.round_gain(n, e, t, h, 1e-4) == pytest.approx(1.0, abs=1e-8)
    # beyond ln 2 over the error no difference is enough
    assert tp.least_gain_for_trace(700, REST, e, h) is None


def test_a_trace_stays_beside_a_rival_only_if_it_earns_more_than_flaws_take():
    for s, length, e in ((1.5, 10, 0.02), (3.0, 60, 0.01), (1.2, 30, 0.02), (1.001, 5, 0.01)):
        x, q = 0.5, tp.true_copy(length, e)
        for _ in range(20000):
            right, wrong = s * q * x, s * (1 - q) * x + (1 - x)
            x = right / (right + wrong)
        assert x == pytest.approx(tp.part_of_carriers(s, length, e), abs=1e-6)
        assert (tp.part_of_carriers(s, length, e) > 0) == (length < log(s) / -np.log1p(-e))


def test_a_better_fit_of_the_marks_lengthens_the_trace():
    # weights at rest
    for d in (0.0, 1.0, 5.0):
        w = np.exp([d, 0.0])
        assert tp.least_error(d) == pytest.approx(w[1] / w.sum())
    r = [tp.longest(tp.least_error(d + 1), 1.0) / tp.longest(tp.least_error(d), 1.0) for d in (2.0, 6.0, 12.0)]
    assert abs(r[2] - np.e) < abs(r[1] - np.e) < abs(r[0] - np.e) and r[2] == pytest.approx(np.e, rel=1e-4)
    for n in (1e4, 1e9):
        assert tp.longest(tp.least_error(log(n / log(2))), 1.0) == pytest.approx(n, rel=1e-3)
