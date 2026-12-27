"""Physics tests for wave EC1: chance as an end (uet_end_by_chance.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

ec = importlib.import_module("core.03_lanes.persistence.uet_end_by_chance")
fb = importlib.import_module("core.03_lanes.persistence.uet_form_birth")
pytestmark = pytest.mark.physics
FORM = (4.0, 1.0, 0.5, 1.0)  # gain, full, floor, fade


def chain(w, form=FORM):
    top = int(4 * w * ec.sizes(*form)[1])
    up, down = ec.rates(w, top, *form)
    return up, down, round(w * ec.sizes(*form)[1])


def test_the_form_is_that_of_fb1():
    assert ec.sizes(*FORM) == pytest.approx(fb.least_size(*FORM), rel=1e-12)
    up, down, _ = chain(50)
    rate = fb.with_floor(*FORM)
    for n in range(1, len(up) - 1, 7):
        assert (up[n] - down[n]) / 50 == pytest.approx(rate(n / 50), abs=1e-12)
    g = ec.least_gain(*FORM[1:])
    lo, hi = ec.sizes(g * (1 + 1e-10), *FORM[1:])
    assert hi - lo < 1e-3 and fb.least_size(g * 0.999, *FORM[1:]) is None


def test_mean_life_against_chance_itself_and_against_a_linear_solve():
    up, down, start = chain(3)
    rng = np.random.default_rng(11)
    lives = ec.play(up, down, start, rng, 3000)
    assert lives.mean() == pytest.approx(ec.mean_life(up, down, start), rel=0.06)
    n = len(up) - 1
    a = np.diag(up[1:] + down[1:]) - np.diag(up[1:n], 1) - np.diag(down[2:], -1)
    assert np.linalg.solve(a, np.ones(n))[start - 1] == pytest.approx(ec.mean_life(up, down, start), rel=1e-9)
    # nothing coming in: a store that is used up, grain by grain
    assert ec.mean_life(0 * up, np.full(n + 1, 2.0), 5) == pytest.approx(2.5)


def test_a_settled_form_does_not_age_and_a_store_used_up_does():
    up, down, start = chain(12)
    t = ec.mean_life(up, down, start)
    left = ec.time_left(up, down, start, [0.0, 0.5 * t, t, 3 * t])
    assert left[0] == pytest.approx(t)
    assert max(left[1:]) / min(left[1:]) - 1 < 1e-6 and left[3] == pytest.approx(t, rel=0.02)
    n = 40
    burn = np.full(n + 1, 1.0)
    old = ec.time_left(0 * burn, burn, n, [0.0, 10.0, 20.0, 30.0])
    assert old[0] == pytest.approx(40.0) and old[1] == pytest.approx(30.0, rel=0.01) and old[2] == pytest.approx(20.0, rel=0.02)
    assert old[3] < 12.0
    # lives spread as widely as they last in the first, narrowly in the second
    rng = np.random.default_rng(12)
    a = ec.play(*chain(3)[:2], chain(3)[2], rng, 3000)
    b = ec.play(0 * burn, burn, n, rng, 3000)
    assert a.std() / a.mean() == pytest.approx(1.0, abs=0.12) and b.std() / b.mean() == pytest.approx(40**-0.5, rel=0.06)


def test_life_grows_exponentially_with_the_size_in_grains():
    s = ec.barrier(*FORM)
    slope = []
    for w in (20, 40, 80):
        (u1, d1, n1), (u2, d2, n2) = chain(w), chain(w + 10)
        slope.append(np.log(ec.mean_life(u2, d2, n2) / ec.mean_life(u1, d1, n1)) / 10)
    miss = [abs(x - s) for x in slope]
    assert miss[2] < miss[1] < miss[0] and slope[2] == pytest.approx(s, rel=0.02)
    # more difference, longer life, finite always
    lives = [ec.mean_life(*chain(20, (g, 1.0, 0.5, 1.0))) for g in (3.2, 3.6, 4.0, 5.0)]
    assert all(b > 2 * a for a, b in zip(lives, lives[1:])) and np.isfinite(lives[-1])


def test_barrier_opens_with_the_power_three_halves():
    g = ec.least_gain(*FORM[1:])
    p = [np.log(ec.barrier(g + 2 * e, *FORM[1:]) / ec.barrier(g + e, *FORM[1:])) / np.log(2) for e in (1e-2, 1e-3, 1e-4)]
    assert abs(p[2] - 1.5) < abs(p[1] - 1.5) < abs(p[0] - 1.5) and p[2] == pytest.approx(1.5, abs=1e-3)


def test_the_kind_goes_on_if_each_starts_more_than_one():
    assert ec.kind_goes_on(1.0, 1.0) == ec.kind_goes_on(0.5, 1.0) == 0.0
    rng = np.random.default_rng(13)
    for copy, end, m in ((1.5, 1.0, 1), (1.3, 1.0, 3)):
        lost = 0
        for _ in range(3000):
            n = m
            while 0 < n < 60:
                n += 1 if rng.random() * (copy + end) < copy else -1
            lost += n == 0
        assert 1 - lost / 3000 == pytest.approx(ec.kind_goes_on(copy, end, m), abs=0.03)
    # with limited room it ends too, at a time that grows by a steady factor with room
    t = [ec.mean_life(*ec.kind_rates(k, 2.0, 1.0), k // 2) for k in (40, 80, 120, 160)]
    r = np.diff(np.log(t)) / 40
    assert np.isfinite(t[-1]) and r[2] == pytest.approx(np.log(2) - 0.5, rel=0.06) and abs(r[2] - r[1]) < abs(r[1] - r[0])
    # two rooms by hand: from two to one at 2, from one up at 2 * (1 - 1/2) or out at 1
    assert ec.mean_life(*ec.kind_rates(2, 2.0, 1.0), 2) == pytest.approx(1 / 2 + (1 + 1.0 * 1 / 2) / 1.0)
    # below one copy in a life room is no help
    few = [ec.mean_life(*ec.kind_rates(k, 0.5, 1.0), 5) for k in (40, 400)]
    assert few[1] / few[0] < 1.2


def test_places_help_against_blows_and_size_does_not():
    k, r = 0.3, 2.0
    assert ec.places_last(1, k, r) == pytest.approx(1 / k)
    assert ec.places_last(2, k, r) == pytest.approx((3 * k + r) / (2 * k * k))
    for n in (2, 4, 6):
        near = [ec.places_last(n, k, x) / ec.places_last_about(n, k, x) - 1 for x in (30.0, 300.0, 3000.0)]
        assert abs(near[2]) < abs(near[1]) < abs(near[0]) and near[2] == pytest.approx(k / (3000.0 * (n - 1)), rel=2e-3)
    # the two routes agree: struck in common hardly ever
    assert ec.places_last(3, k, r, 1e-9) == pytest.approx(ec.places_last(3, k, r), rel=1e-6)
    # without refilling the last of n goes after the sum 1/k + 1/2k + ...
    assert ec.places_last(4, k, 0.0) == pytest.approx((1 + 1 / 2 + 1 / 3 + 1 / 4) / k)
    # a form of any size struck as a whole
    for w in (6, 12):
        up, down, start = chain(w)
        n = len(up) - 1
        a = np.diag(up[1:] + down[1:] + k) - np.diag(up[1:n], 1) - np.diag(down[2:], -1)
        assert np.linalg.solve(a, np.ones(n))[start - 1] < 1 / k


def test_nothing_helps_against_what_hits_all():
    q = 0.05
    t = [ec.places_last(n, 0.3, 2.0, q) for n in (1, 2, 4, 8, 16)]
    assert t[0] == pytest.approx(1 / 0.35) and all(b > a for a, b in zip(t, t[1:]))
    assert t[-1] < 1 / q and t[-1] == pytest.approx(1 / q, rel=0.01)
    # chance itself, two places
    rng, tot = np.random.default_rng(14), 0.0
    for _ in range(20000):
        n = 2
        while n:
            up, down = 2.0 * (2 - n), 0.3 * n
            a = up + down + q
            tot += rng.exponential(1 / a)
            u = rng.random() * a
            n = 0 if u < q else n - 1 if u < q + down else n + 1
    assert tot / 20000 == pytest.approx(t[1], rel=0.03)
