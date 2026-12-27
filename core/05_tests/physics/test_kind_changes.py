"""Physics tests for wave KC1: one kind of form becoming another (uet_kind_changes.py)."""

from __future__ import annotations

import importlib
from math import exp, log, sqrt

import numpy as np
import pytest

kc = importlib.import_module("core.03_lanes.persistence.uet_kind_changes")
mc = importlib.import_module("core.03_lanes.persistence.uet_making_another")
tp = importlib.import_module("core.03_lanes.persistence.uet_trace_passed_on")
pytestmark = pytest.mark.physics
REST, BLOW = (1.0, 0.5, 1.0), 0.2


def lines(rng, chances, true, helped, start=1, runs=20000, rounds=150):
    """Part of runs whose line is still there after many rounds, by chance itself; large lines count as lasting."""
    n = np.zeros((len(chances) + 1, runs), dtype=int)
    n[0] = start
    for _ in range(rounds):
        after = np.zeros_like(n)
        for i, p in enumerate(chances):
            copies = 2 * rng.binomial(n[i], p)
            same = rng.binomial(copies, true)
            after[i] += same
            after[i + 1] += rng.binomial(copies - same, helped / (1 - true))
        after[-1] = 0
        n = np.minimum(after, 2000)
    return (n.sum(axis=0) > 0).mean()


def test_the_chance_satisfies_the_balance_of_one_round():
    rng = np.random.default_rng(1)
    for _ in range(60):
        p = rng.uniform(0.05, 0.99, 3)
        q = rng.uniform(0.3, 0.99)
        u = rng.uniform(0, 1 - q)
        y = kc.lasting(list(p), q, u)
        for i in range(3):
            onward = y[i + 1] if i < 2 else 0.0
            assert y[i] == pytest.approx(p[i] * (1 - (1 - q * y[i] - u * onward) ** 2), abs=1e-12)
            assert 0.0 <= y[i] <= 1.0


def test_chance_itself_gives_the_same():
    rng = np.random.default_rng(2)
    for chances, q, u in (((0.7,), 0.9, 0.0), ((0.5, 0.9), 0.85, 0.1), ((0.4, 0.5, 0.95), 0.8, 0.15)):
        assert lines(rng, chances, q, u) == pytest.approx(kc.lasting(chances, q, u)[0], abs=0.012)
    y = kc.lasting((0.4, 0.9), 0.85, 0.03)[0]
    assert lines(rng, (0.4, 0.9), 0.85, 0.03, start=20, runs=8000) == pytest.approx(kc.kind_lasts(20, y), abs=0.02)


def test_alone_the_kind_lasts_only_above_one_true_copy_each():
    for q in (0.6, 0.9, 1.0):
        for p in (0.55, 0.7, 0.99):
            expect = max((2 * p * q - 1) / (p * q * q), 0.0)
            assert kc.lasting((p,), q, 0.0)[0] == pytest.approx(expect, abs=1e-12)
    # with rare help the dwindling kind lasts by the members still to come, better the rarer the help
    p, q, better = 0.45, 0.95, 0.8
    onward = kc.lasting((better,), q, 0.0)[0]
    miss = [abs(kc.lasting((p, better), q, u)[0] / (2 * p * u * onward / (1 - 2 * p * q)) - 1) for u in (1e-2, 1e-3, 1e-4)]
    assert miss[0] > 5 * miss[1] > 25 * miss[2] and miss[2] < 0.01


def test_the_chance_of_living_to_divide_comes_from_the_balance_of_store():
    bare = mc.least_gain_of_kind(BLOW, *REST)
    assert kc.lives_to_divide(bare, REST, BLOW) == pytest.approx(0.5, abs=1e-9)
    p = [kc.lives_to_divide(g, REST, BLOW) for g in (3.05, 3.2, 3.5, 6.0)]
    assert all(a < b for a, b in zip(p, p[1:]))
    t = mc.quickest((3.5, *REST))[1]
    assert p[2] == pytest.approx(exp(-BLOW * t)) and kc.lives_to_divide(3.5, REST, 0.0) == 1.0


def test_help_that_is_too_small_or_a_trace_too_long_saves_nothing():
    g, e = 3.2, 1e-3
    c = [kc.lives_to_divide(g, r, BLOW) for r in (REST, kc.thriftier(REST, 0.1))]
    seen = [kc.lasting(c, tp.true_copy(n, e), kc.helping(n, e))[0] for n in (20, 60, 90, 92, 200)]
    longest = log(2 * c[1]) / -np.log1p(-e)
    assert 90 < longest < 92 and min(seen[:3]) > 0 and seen[3:] == [0.0, 0.0]
    small = [c[0], kc.lives_to_divide(g, kc.thriftier(REST, 0.02), BLOW)]
    assert small[1] > small[0] and kc.lasting(small, tp.true_copy(20, e), kc.helping(20, e))[0] == 0.0


def test_members_that_live_but_cannot_make_another_cannot_change():
    changed = kc.thriftier(REST, 0.3)
    q, u = tp.true_copy(50, 1e-3), kc.helping(50, 1e-3)
    out = {}
    for g in (2.95, 3.01, 3.2):
        c = [kc.lives_to_divide(g, r, BLOW) for r in (REST, changed)]
        out[g] = kc.lasting(c, q, u)
        lo, hi = mc.sizes(g, *REST)
        assert 0 < lo < hi and out[g][1] > 0.1
    assert out[2.95][0] == 0.0 == kc.kind_lasts(10**9, out[2.95][0])
    assert 0 < out[3.01][0] < 0.05 * out[3.2][0]
    # a hundred changed ones already there are enough on the same gain
    assert kc.kind_lasts(100, out[2.95][1]) > 0.99


def test_flaws_that_help_are_counted_mark_by_mark():
    rng = np.random.default_rng(3)
    n, e = 12, 0.05
    wrong = rng.random((200000, n)) < e
    only = (wrong[:, :3].sum(axis=1) == 1) & (wrong.sum(axis=1) == 1)
    assert only.mean() == pytest.approx(kc.helping(n, e, 3), abs=0.002)


def test_the_best_error_lies_between():
    c = [kc.lives_to_divide(3.2, r, BLOW) for r in (REST, kc.thriftier(REST, 0.1))]
    n = 100
    at = lambda e: kc.lasting(c, tp.true_copy(n, e), kc.helping(n, e))[0]
    best = kc.best_error(c, n)
    grid = np.geomspace(1e-7, 1e-2, 4000)
    assert best == pytest.approx(grid[np.argmax([at(e) for e in grid])], rel=0.01)
    assert at(best / 100) < 0.05 * at(best) and at(3 * best) == 0.0
    # closed form near both edges, better the nearer
    miss = []
    for x in (0.04, 0.01, 0.0025):
        d, s, m = 2 * x, x, 10**6
        seen = kc.best_error([(1 - d) / 2, exp(s) / 2], m) * m
        miss.append(abs(seen / (sqrt(d * d + d * s) - d) - 1))
    assert miss[0] > 2 * miss[1] > 4 * miss[2] and miss[2] < 0.01


def test_in_two_steps_far_more_often_than_at_once():
    kinds = [REST, kc.thriftier(REST, 0.1), kc.thriftier(kc.thriftier(REST, 0.1), 0.1)]
    q, u, many = tp.true_copy(60, 1e-3), kc.helping(60, 1e-3), 10**4
    passes = lambda g, row: kc.kind_lasts(many, kc.lasting([kc.lives_to_divide(g, r, BLOW) for r in row], q, u)[0])
    assert kinds[1][1] == pytest.approx(0.45) and kinds[2][1] == pytest.approx(0.405)
    once = passes(3.1, kinds)
    steps = passes(3.22, kinds[:2]) * passes(3.1, kinds[1:])
    print(once, steps)
    assert passes(3.1, kinds[:2]) == 0.0 < once < 0.02 and steps > 0.9


def test_the_changed_kind_shuts_the_way_back():
    n, e = 100, 1e-3
    changed = kc.thriftier(REST, 0.1)
    q = tp.true_copy(n, e)
    old, new = (tp.least_gain_for_trace(n, r, e, BLOW) for r in (REST, changed))
    assert new < old
    # at the old kind's level the changed one grows; at its own the old one cannot hold its number
    assert kc.lasting([kc.lives_to_divide(old, changed, BLOW)], q, 0.0)[0] > 0.2
    assert 2 * q * kc.lives_to_divide(old, REST, BLOW) == pytest.approx(1.0, abs=1e-8)
    assert 2 * q * kc.lives_to_divide(new, REST, BLOW) < 0.8
