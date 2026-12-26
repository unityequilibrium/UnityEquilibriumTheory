"""Physics tests for wave LC1: sinking through layers is free, telling before from after is not (uet_layer_cost.py)."""

from __future__ import annotations

import importlib
from math import exp, log

import numpy as np
import pytest

lc = importlib.import_module("core.03_lanes.persistence.uet_layer_cost")
pytestmark = pytest.mark.physics
RNG = np.random.default_rng(20261226)


def random_chain(n=3):
    w = RNG.uniform(0.05, 1.0, (n, n))
    return w / w.sum(axis=1, keepdims=True)


def test_a_stone_without_friction_looks_right_backward_and_uses_nothing():
    for _ in range(20):
        v0, g, span = RNG.uniform(1, 20), RNG.uniform(1, 10), RNG.uniform(0.5, 3)
        x = lc.stone(v0, g, 0.0, span, 400)
        assert np.abs(lc.breaks_the_law(x, span, g, 0.0)).max() < 1e-6 * g
        assert np.abs(lc.breaks_the_law(x[::-1], span, g, 0.0)).max() < 1e-6 * g


def test_with_air_the_backward_film_breaks_the_law_by_twice_the_drag():
    v0, g, drag, span = 12.0, 9.81, 0.7, 2.0
    off = []
    for n in (100, 200, 400, 800):
        x = lc.stone(v0, g, drag, span, n)
        t = np.linspace(0, span, n + 1)[1:-1]
        v = (v0 + g / drag) * np.exp(-drag * t) - g / drag
        assert np.abs(lc.breaks_the_law(x, span, g, drag)).max() < 1e-3 * (400 / n) ** 2
        # backward the stone has the speed -v and the same acceleration, which is -g - drag v: the miss is -2 drag v
        off.append(np.abs(lc.breaks_the_law(x[::-1], span, g, drag)[::-1] + 2 * drag * v).max())
    order = np.log2(np.array(off[:-1]) / np.array(off[1:]))
    assert np.all(np.abs(order - 2.0) < 0.1)


def test_evidence_in_a_film_is_the_energy_used_over_temperature():
    for _ in range(20):
        w = random_chain()
        steps = int(RNG.integers(1, 6))
        assert lc.evidence(lc.films(w, steps)) == pytest.approx(steps * lc.used_per_step(w), rel=1e-9)


def test_a_known_start_adds_evidence_that_is_not_burnt_in_the_film():
    for _ in range(20):
        w, start = random_chain(), RNG.dirichlet([1.0, 1.0, 1.0]) * 0.97 + 0.01
        steps = int(RNG.integers(1, 6))
        used, end = lc.used_from(w, steps, start)
        f = lc.films(w, steps, start)
        assert used >= -1e-12 and lc.told_by_the_start(start, end) >= -1e-12
        assert lc.evidence(f) == pytest.approx(used + lc.told_by_the_start(start, end), rel=1e-9)
        assert lc.evidence(f) >= lc.least_sigma(lc.best_error(f)) - 1e-12
    # steady: nothing is told by the start, and the two ways of counting what is used agree
    w = random_chain()
    used, end = lc.used_from(w, 4, lc.stationary(w))
    assert used == pytest.approx(4 * lc.used_per_step(w), rel=1e-9)
    assert lc.told_by_the_start(lc.stationary(w), end) == pytest.approx(0.0, abs=1e-12)


def test_a_swing_known_to_start_on_the_left_tells_the_direction_for_nothing():
    swing = np.array([[0.0, 1.0], [1.0, 0.0]])  # left goes to right and right to left, with no friction
    used, _ = lc.used_from(swing, 1, [0.99, 0.01])
    f = lc.films(swing, 1, [0.99, 0.01])
    assert abs(used) < 1e-12
    assert lc.best_error(f) == pytest.approx(0.01, rel=1e-12)
    assert lc.evidence(f) == pytest.approx(lc.least_sigma(0.01), rel=1e-12)
    # not knowing the start, a coin is as good; and after a full swing the known start tells nothing either
    assert lc.best_error(lc.films(swing, 1, [0.5, 0.5])) == pytest.approx(0.5, rel=1e-12)
    assert lc.best_error(lc.films(swing, 2, [0.99, 0.01])) == pytest.approx(0.5, rel=1e-12)


def test_no_guess_on_any_film_beats_the_floor():
    gaps = []
    for _ in range(30):
        f = lc.films(random_chain(), int(RNG.integers(1, 7)))
        assert sum(f.values()) == pytest.approx(1.0, rel=1e-12)
        gaps.append(lc.evidence(f) - lc.least_sigma(lc.best_error(f)))
    assert min(gaps) >= -1e-12 and max(gaps) > 1e-3


def test_nothing_used_no_direction():
    f = lc.films(lc.ring(0.0), 6)
    assert abs(lc.evidence(f)) < 1e-12 and lc.best_error(f) == pytest.approx(0.5, rel=1e-12)
    assert lc.used_per_step(lc.ring(0.0)) == pytest.approx(0.0, abs=1e-12)
    # a chain with uneven shares but no round trip also uses nothing: levels at rest
    e = RNG.uniform(0, 2, 3)
    w = np.array([[0.3 * min(1.0, exp(e[i] - e[j])) if i != j else 0.0 for j in range(3)] for i in range(3)])
    w += np.diag(1 - w.sum(axis=1))
    assert np.ptp(lc.stationary(w)) > 0.05
    assert lc.best_error(lc.films(w, 5)) == pytest.approx(0.5, rel=1e-12)


def test_one_step_and_watching_until_sure_pay_exactly_the_floor():
    for a in RNG.uniform(0.05, 6.0, 20):
        s, err = lc.one_step(a)
        assert s == pytest.approx(lc.least_sigma(err), rel=1e-10)
        assert lc.affinity_for(err) == pytest.approx(a, rel=1e-9)
        lead = int(RNG.integers(1, 7))
        a2 = a / lead
        s, err = lc.watch_until_sure(a2, lead)
        assert err == pytest.approx(1 / (1 + exp(a2 * lead)), rel=1e-9)
        assert s == pytest.approx(lc.least_sigma(err), rel=1e-9)


def test_a_second_step_alone_does_not_help_a_guess_but_costs_as_much():
    # after two steps the walk is ahead, behind or level; level is a coin toss, so the error is that of one step
    for a in RNG.uniform(0.1, 5.0, 20):
        (s1, e1), (s2, e2) = lc.one_step(a), lc.fixed_watch(a, 2)
        assert e2 == pytest.approx(e1, rel=1e-10) and s2 == pytest.approx(2 * s1, rel=1e-10)
        w = lc.ring(a, stay=0.25)
        assert w[0, 1] / w[1, 0] == pytest.approx(exp(a), rel=1e-10) and w[2, 0] > w[0, 2]
        assert lc.used_per_step(w) == pytest.approx(0.75 * s1, rel=1e-9)


def test_a_fixed_watch_costs_more_than_twice_the_floor():
    # find the entropy that leaves 1 % error for many weak steps, by the walk itself and by the normal law
    target = 10.8238  # 2 z^2 with z = 2.32635, the one-sided 1 % point of the normal law
    assert lc.fixed_watch_many(target) == pytest.approx(0.01, rel=1e-4)
    miss = []
    for steps in (401, 1601, 6401):
        lo, hi = 1e-6, 2.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if lc.fixed_watch(mid, steps)[0] < target else (lo, mid)
        s, err = lc.fixed_watch(lo, steps)
        assert s > lc.least_sigma(err)
        miss.append(abs(err - 0.01))
    assert miss[0] > miss[1] > miss[2] and miss[2] < 5e-5
    assert target / lc.least_sigma(0.01) == pytest.approx(2.40, abs=0.01)


def test_a_stone_borrows_its_direction_from_a_neighbour_in_the_same_film():
    idle, busy = lc.ring(0.0, stay=0.3), lc.ring(1.5, stay=0.1)
    both = lc.films(lc.side_by_side(idle, busy), 3)
    alone_idle, alone_busy = lc.films(idle, 3), lc.films(busy, 3)
    assert lc.best_error(alone_idle) == pytest.approx(0.5, rel=1e-12)
    assert lc.best_error(both) == pytest.approx(lc.best_error(alone_busy), rel=1e-10)
    assert lc.best_error(both) < 0.25
    assert lc.evidence(both) == pytest.approx(lc.evidence(alone_busy), rel=1e-10)
    # looking at the idle one only, the evidence is gone
    assert lc.best_error(lc.seen_as(both, lambda s: s // 3)) == pytest.approx(0.5, rel=1e-10)
    # two that pay add up
    w1, w2 = random_chain(), random_chain()
    assert lc.used_per_step(lc.side_by_side(w1, w2)) == pytest.approx(lc.used_per_step(w1) + lc.used_per_step(w2), rel=1e-9)


def test_what_is_not_seen_is_lost_never_gained():
    lost = []
    for _ in range(20):
        full = lc.films(random_chain(4), 4)
        part = lc.seen_as(full, lambda s: min(s, 2))
        assert lc.evidence(part) <= lc.evidence(full) + 1e-12
        assert lc.best_error(part) >= lc.best_error(full) - 1e-12
        assert lc.evidence(part) >= lc.least_sigma(lc.best_error(part)) - 1e-12
        lost.append(1 - lc.evidence(part) / lc.evidence(full))
    assert max(lost) > 0.2


def test_the_payment_does_not_grow_with_the_layers_but_the_count_does():
    # the same entropy spread over more steps, watched until sure, leaves the same error
    a = lc.affinity_for(0.01)
    for lead in (1, 5, 25, 125):
        s, err = lc.watch_until_sure(a / lead, lead)
        assert (s, err) == pytest.approx((lc.least_sigma(0.01), 0.01), rel=1e-7)
    # each pair by itself: the floor once for each pair
    assert 1000 * lc.one_step(a)[0] == pytest.approx(1000 * lc.least_sigma(0.01), rel=1e-10)
    # the count: entropy times variance is never under 2 N^2, and comes to it for weak steps
    for _ in range(20):
        n, aff, parts = RNG.uniform(5, 500), RNG.uniform(0.01, 8), RNG.uniform(1, 50)
        s, var = lc.count_cost(n, aff, parts)
        assert s * var >= 2 * n**2 * (1 - 1e-12)
    s, var = lc.count_cost(100.0, 1e-3, 1e5)
    assert s * var == pytest.approx(2e4, rel=1e-6)


def test_the_count_formula_is_that_of_steps_on_and_back_at_random_times():
    # chances of net steps from the rates themselves: master equation of the walk, integrated in time
    aff, parts, n = 1.2, 3, 4.0
    kp, km = 1.0, exp(-aff)
    t = n * parts / (kp - km)
    size, dt = 201, 1e-3
    p = np.zeros(size)
    p[size // 2] = 1.0
    for _ in range(round(t / dt)):
        def rate(q):
            return kp * np.roll(q, 1) + km * np.roll(q, -1) - (kp + km) * q
        k1 = rate(p)
        k2 = rate(p + 0.5 * dt * k1)
        p = p + dt * k2
    x = (np.arange(size) - size // 2) / parts
    mean = (p * x).sum()
    s, var = lc.count_cost(n, aff, parts)
    assert mean == pytest.approx(n, rel=1e-3)
    assert (p * (x - mean) ** 2).sum() == pytest.approx(var, rel=1e-3)
    assert s == pytest.approx((kp - km) * t * log(kp / km), rel=1e-12)


def test_what_falls_in_opens_area_and_the_colder_hole_opens_more():
    for _ in range(20):
        m = 10 ** RNG.uniform(30, 40)
        dm = 1e-6 * m
        grown = lc.hole_area(m * (1 + 1e-6)) - lc.hole_area(m)
        assert lc.sigma_into_hole(dm * lc.C**2, m) * lc.area_per_k() == pytest.approx(grown, rel=2e-6)
        assert lc.area_per_joule(m) * dm * lc.C**2 == pytest.approx(grown, rel=2e-6)
    assert lc.area_per_joule(2e36) / lc.area_per_joule(2e30) == pytest.approx(1e6, rel=1e-12)
    # two equal holes that join without loss open twice as much area as they had
    assert lc.hole_area(2e30) / (2 * lc.hole_area(1e30)) == pytest.approx(2.0, rel=1e-12)


def test_sizes():
    assert lc.least_sigma(0.01) == pytest.approx(4.503, abs=1e-3)
    assert lc.least_energy(0.01, 300.0) == pytest.approx(1.87e-20, rel=5e-3)
    grain = 1e-6 * 9.81 * 1e-3  # J: a grain of one milligram that falls one millimetre and lands
    assert 4e11 < grain / lc.least_energy(0.01, 300.0) < 6e11
    # the hole in the middle of the galaxy, lowest published inflow (5.2e-9 suns a year), against 1e11 suns all ended at the sky
    hole = lc.sigma_into_hole(5.2e-9 * lc.M_SUN / lc.YEAR * lc.C**2, 4.3e6 * lc.M_SUN)
    stars = 1e11 * lc.sigma_by_shining(lc.L_SUN, lc.T_SUN, lc.T_SKY)
    assert 1e7 < hole / stars < 1e9
    # per kilogram: into the hole, against hydrogen burned in a star (0.7 % of the mass)
    ratio = lc.sigma_into_hole(lc.C**2, 4.3e6 * lc.M_SUN) / lc.sigma_by_shining(0.007 * lc.C**2, lc.T_SUN, lc.T_SKY)
    assert 1e15 < ratio < 1e17
    assert lc.area_per_k() * lc.least_sigma(0.01) == pytest.approx(18.0 * lc.HBAR * lc.G / lc.C**3, rel=2e-3)
    assert lc.hole_temperature(lc.M_SUN) == pytest.approx(6.17e-8, rel=1e-3)
