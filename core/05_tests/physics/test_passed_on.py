"""Physics tests for wave PO1: energy passed on to those who come later (uet_passed_on.py)."""

import importlib

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import minimize

pytestmark = pytest.mark.physics

po = importlib.import_module("core.03_lanes.persistence.uet_passed_on")


def test_usable_share_counted_photon_by_photon():
    def d(x, t):                                                            # relative entropy per mode, T against 1
        n = lambda t: np.exp(-x / t) / -np.expm1(-x / t)
        a = n(t)
        lr = -x / t - np.log1p(-np.exp(-x / t)) + x + np.log1p(-np.exp(-x))
        return x * x * (a * lr - (1 + a) * (np.log1p(-np.exp(-x)) - np.log1p(-np.exp(-x / t)))) if a > 0 else 0.0
    for t in (1.3, 3.0, 20.0, 93.6):
        D = quad(d, 0, 60 * t, args=(t,), limit=500, points=[1, t])[0]
        E = np.pi ** 4 / 15 * t ** 4
        assert po.light_share(t, 1.0) == pytest.approx(D / E, rel=1e-6)
    assert po.light_share(255, 255) == pytest.approx(0, abs=1e-15)
    assert po.light_share(255, 2.725) == pytest.approx(0.9858, abs=1e-4)


def row(rng, n):
    T = np.sort(rng.uniform(1.0, 9.0, n))[::-1]
    return dict(T0=10.0, temps=T, Tc=0.9, catch=rng.uniform(0.2, 1, n), skill=rng.uniform(0.2, 1, n),
                tau=rng.uniform(0.5, 4, n), delay=list(rng.integers(1, 90, n)), dt=0.02, steps=1500)


def test_nothing_is_lost_and_room_for_disorder_adds_up():
    rng = np.random.default_rng(1)
    for _ in range(12):
        n = int(rng.integers(1, 5))
        k = row(rng, n)
        end = [int(e) for e in rng.integers(300, 2500, n)]                  # some end on the way, some do not
        o = po.run(source=lambda t: 1 + np.sin(3 * t), end=end, **k)
        assert o["store"].sum() + o["on_way"].sum() + o["sky"] == pytest.approx(o["taken_in"], rel=1e-10)
        assert o["made"] == pytest.approx(o["room"], rel=1e-9)
        used = (o["burnt"].sum(0) * k["dt"] / k["temps"]).sum()
        assert used <= o["made"] * (1 + 1e-12)


def test_steady_row_against_the_running_model():
    T0, temps, Tc = 10.0, np.array([6.0, 3.0, 1.0]), 1.0
    ones = np.ones(3)
    o = po.run(T0, temps, Tc, lambda t: 1.0, ones, ones, 0.5 * ones, [30, 50, 20], 0.01, 4000)
    assert o["burnt"][-1] == pytest.approx(po.uses(T0, temps), rel=1e-6)
    c, k = np.array([0.7, 0.5, 0.9]), np.array([0.4, 0.8, 0.6])                 # part of it caught, part of the ideal gain
    o = po.run(T0, temps, Tc, lambda t: 1.0, c, k, 0.5 * ones, [30, 50, 20], 0.01, 4000)
    assert o["burnt"][-1] == pytest.approx(po.uses(T0, temps) * k * np.cumprod(c), rel=1e-6)
    assert (po.uses(T0, temps) / temps).sum() == pytest.approx(po.room_for_disorder(1.0, T0, Tc), rel=1e-12)   # all room taken by use


def test_all_together_use_more_than_the_energy():
    """One user gets less than the energy; many in a row more, the more the finer the steps, up to the logarithm."""
    T0, Tc = 5772.0, 2.725
    best = [po.best_total(T0, Tc, n) for n in (1, 2, 4, 16, 256, 4096)]
    assert best[0] < 1 < best[1] and np.all(np.diff(best) > 0)
    top = np.log(T0 / Tc)
    assert best[-1] < top == pytest.approx(7.658, abs=1e-3)
    assert (top - best[-2]) / (top - best[-1]) == pytest.approx(16, rel=0.03)      # first order in 1/n
    assert best[1] > po.light_share(T0, Tc)                                    # more than was usable at the start
    for n in (2, 3, 4):                                                        # second route: search for the best row
        f = lambda s: -po.uses(1.0, np.append(np.sort(np.clip(s, 0.05, 1))[::-1], 0.05)).sum()
        r = min((minimize(f, np.random.default_rng(k).uniform(0.05, 1, n - 1), method="Nelder-Mead",
                          options=dict(xatol=1e-9, fatol=1e-13, maxiter=4000)).fun for k in range(3)))
        assert -r == pytest.approx(po.best_total(1.0, 0.05, n), rel=1e-6)


def test_the_case_worked_by_hand_in_paper_1():
    """Result 10: a town burns 40 at 300 K, a latecomer at 200 K takes up its heat; and a joule of sunlight used twice."""
    late = 40 * po.uses(300.0, [200.0])[0]
    assert late == pytest.approx(40 / 3)
    room = po.room_for_disorder(40.0, np.inf, 200.0)                            # the supply is not heat: 1/T0 = 0
    assert 40 / 300 + late / 200 == pytest.approx(room, rel=1e-12) and room == pytest.approx(0.2)
    assert po.uses(5772.0, [255.0, 2.725]) == pytest.approx([0.956, 0.989], abs=5e-4)
    assert po.uses(5772.0, [255.0, 2.725]).sum() == pytest.approx(1.945, abs=5e-4)


def test_no_row_uses_more_room_than_there_is():
    rng = np.random.default_rng(5)
    for _ in range(300):
        t = np.sort(rng.uniform(1, 10, rng.integers(1, 8)))[::-1]
        u = po.uses(10.0, t)
        assert (u / t).sum() <= po.room_for_disorder(1.0, 10.0, 1.0) + 1e-12
        assert u.sum() <= np.log(10.0) + 1e-12


def test_the_later_one_goes_on_after_the_first_has_ended():
    ones, dt, d, e = np.ones(2), 0.01, 700, 1000
    k = dict(T0=10.0, temps=[5.0, 1.0], Tc=1.0, catch=ones, skill=ones, tau=[0.3, 0.3], delay=[d, 5], dt=dt)
    o = po.run(source=lambda t: 1.0 if t < e * dt else 0.0, steps=2400, end=[e, 10 ** 6], **k)
    first, later = o["burnt"].T
    assert o["store"][0] == 0                                                  # what it still held is handed on as heat
    g = 0.5 * 0.3 * (1 - np.exp(-e * dt / 0.3))                                # what it held when it ended
    assert first[e] * dt == pytest.approx(g, rel=0.02)
    assert first[e + 1:].max() == 0
    assert later[e + d - 5] == pytest.approx(1 - 1 / 5, rel=1e-3)               # still full, long after the first has ended
    assert later[: d - 1].max() == 0 and later[-1] < 1e-8
    alone = first.sum() * dt
    assert later.sum() * dt > alone                                            # the later one got more out of it than the first


N, T = 160, 0.3
K = 2 * np.eye(N) - np.eye(N, k=1) - np.eye(N, k=-1)
W2, U = np.linalg.eigh(K)
W = np.sqrt(W2)
C = 0.5 / np.tanh(W / (2 * T))
XX, PP = (U * (C / W)) @ U.T, (U * (C * W)) @ U.T
SITE, MID = np.arange(N), N // 2


def at(x, p, t):
    a, b = U.T @ x, U.T @ p
    return U @ (a * np.cos(W * t) + b * np.sin(W * t) / W), U @ (b * np.cos(W * t) - a * W * np.sin(W * t))


def f(sites, x, p, t):
    return po.usable_in_reach(XX, PP, *at(x, p, t), sites, T) / ((p @ p + x @ K @ x) / 2)


def test_out_of_use_for_one_is_in_use_for_another():
    x, p = np.exp(-((SITE - MID) / 4.0) ** 2 / 2), np.zeros(N)
    ball = lambda c, r: SITE[abs(SITE - c) < r]
    assert f(SITE, x, p, 0) == pytest.approx(1, rel=1e-9) == f(SITE, x, p, 133.0)       # all in reach: all usable, always
    assert f(ball(MID, 20), x, p, 50) < 1e-6 and f(ball(MID + 50, 20), x, p, 50) > 0.49  # sender nothing, the later one half
    assert f(ball(MID, 20), x, p, 2 * MID + 1) > 0.99                                    # sent back by the walls: all of it again
    assert f(ball(MID, 75 - 50), x, p, 50) < 1e-6 and f(ball(MID, 75 - 20), x, p, 20) > 0.99     # an end at 75


def test_a_shrinking_reach_never_makes_more_usable():
    rng = np.random.default_rng(7)
    for _ in range(15):
        k = rng.integers(2, 16)
        x, p = U[:, :k] @ (rng.normal(size=k) / W[:k]), U[:, :k] @ rng.normal(size=k)
        t, lo, hi, last = 0, 0, N, np.inf
        while hi - lo > 12:
            v = f(np.arange(lo, hi), x, p, t)
            assert v <= last + 1e-7
            last, d = v, int(rng.integers(2, 20))
            t, lo, hi = t + d, lo + d + int(rng.integers(0, 5)), hi - d - int(rng.integers(0, 5))
