"""Physics tests for wave PW3 (core/03_lanes/persistence/uet_kept_paths.py): paths kept from the main store while idle."""

import importlib

import numpy as np
import pytest

kp = importlib.import_module("core.03_lanes.persistence.uet_kept_paths")
pw = importlib.import_module("core.03_lanes.persistence.uet_path_stores")
ip = importlib.import_module("core.03_lanes.persistence.uet_intake_paths")

pytestmark = pytest.mark.physics


def test_without_upkeep_both_earlier_laws_come_back():
    rng = np.random.default_rng(1)
    t = np.linspace(0, 2, 401)
    for _ in range(20):
        a, s, beta, eta, k = rng.uniform(0.5, 2), rng.uniform(0.2, 0.8), rng.uniform(0.2, 0.8), rng.uniform(0.4, 1), rng.uniform(0.3, 1.5)
        x0, J = rng.uniform(0.4, 2), rng.uniform(0.5, 2)
        into = kp.run(x0, eta * beta * a * J, s, k, 0.0, 0.005, 400)
        carry = kp.run(x0, eta * beta * J**2 / a, -s, k, 0.0, 0.005, 400)
        assert into == pytest.approx(ip.one_way(t, x0, J, a, s, beta, eta, k), rel=1e-8)
        assert carry == pytest.approx(pw.one_path(t, x0, J, a, s, beta, eta, k), rel=1e-7)


def test_the_integrator_is_of_fourth_order():
    ref = kp.run(0.3, 1.0, 0.5, 0.8, 0.2, 2 / 1280, 1280)[-1]
    err = [abs(kp.run(0.3, 1.0, 0.5, 0.8, 0.2, 2 / n, n)[-1] - ref) for n in (10, 20, 40)]
    assert all(3.6 < np.log2(err[i] / err[i + 1]) < 4.5 for i in range(2))


def test_an_idle_path_shrinks_at_the_true_clock_and_stops():
    rng = np.random.default_rng(2)
    for _ in range(20):
        k, m, x0, p = rng.uniform(0.3, 2), rng.uniform(0.1, 1), rng.uniform(1.2, 3), rng.uniform(-1, 1)
        r = kp.run(x0, 0.0, p, k, m, 0.01, 1000)
        t = 0.01 * np.arange(1001)
        assert r == pytest.approx(kp.idle(t, x0, k, m), rel=1e-7)
        assert -(r[1] - r[0]) / 0.01 / (x0 - m) == pytest.approx(k, rel=0.011)
        assert np.all(r > m) and kp.idle(100 / k, x0, k, m) == pytest.approx(m, rel=1e-12)


def test_the_energy_account_closes_with_the_upkeep():
    rng = np.random.default_rng(3)
    for _ in range(20):
        a, s, beta, eta, k, m, P, F0, x0 = rng.uniform([0.5, 0.2, 0.2, 0.4, 0.3, 0.1, 0.1, 3, 0.3], [2, 1, 0.8, 1, 1.5, 1, 1, 6, 2])
        r = kp.account(x0, lambda t: max(0.0, 2 * np.sin(3 * t)), a, s, beta, eta, k, m, P, F0, 0.002, 1000)
        assert r["food"] == pytest.approx(r["heat"] + r["F"] - F0 + r["x"] - x0, abs=1e-9)
        assert r["food"][-1] > 0.1 and np.all(np.diff(r["heat"]) > 0)
        off = kp.account(x0, lambda t: 0.0, a, s, beta, eta, k, m, P, F0, 0.01, 300)     # nothing comes in: the store pays
        assert F0 - off["F"][-1] == pytest.approx(3 * (P + k * m / eta), rel=1e-9)
        assert off["x"] == pytest.approx(kp.idle(0.01 * np.arange(301), x0, k, m), rel=1e-7)


def test_the_return_tells_a_way_in_from_a_carrying_path():
    rng = np.random.default_rng(4)
    for i in range(30):
        p, k, m, B = (rng.uniform(0.1, 0.95) if i % 2 else rng.uniform(-2, -0.1)), rng.uniform(0.3, 2), rng.uniform(0.1, 1), rng.uniform(0.3, 2)
        xe = kp.end_size(B, p, k, m)
        assert kp.dxdt(xe, B, p, k, m) == pytest.approx(0, abs=1e-10 * k * xe)
        c = kp.return_clock(B, p, k, m)
        g = 1 - kp.run(xe * (1 - 1e-5), B, p, k, m, 0.01 / k, 100) / xe
        assert np.log(g[0] / g[-1]) * k == pytest.approx(c, rel=1e-3)
        assert c < k if p > 0 else c > k


def test_the_gap_after_the_fast_has_bounds_without_free_numbers():
    rng = np.random.default_rng(5)
    for i in range(40):
        way_in = i % 4 != 0
        p, k, m, B = (rng.uniform(0, 1) ** 0.5 if way_in else rng.uniform(-2, -0.1)), rng.uniform(0.3, 2), rng.uniform(0.1, 1), rng.uniform(0.3, 2)
        B = min(B, 0.8 * k) if way_in else B
        xe = kp.end_size(B, p, k, m)
        start = kp.idle(rng.uniform(0.3, 8) / k, xe, k, m)
        t = 0.01 / k * np.arange(1, 501)
        gap = 1 - kp.run(start, B, p, k, m, 0.01 / k, 500)[1:] / xe
        low, high = kp.gap_bounds(t, start / xe, m / xe, k)
        if way_in:
            assert np.all(gap > low * (1 - 1e-6)) and np.all(gap < high * (1 + 1e-6))
        else:
            assert np.all(gap < low)
    k, m, f = 0.9, 0.4, 0.6                                                 # the upper bound is reached at p = 1
    B = k * (1 - m)
    gap = 1 - kp.run(f, B, 1.0, k, m, 0.01, 300)
    assert gap == pytest.approx(kp.gap_bounds(0.01 * np.arange(301), f, m, k)[1], rel=1e-8)


def test_what_would_vanish_stays_as_long_as_it_is_paid():
    k, need, m = 0.6, 2.0, 0.3                                               # need: R* of PW2
    for R in (0.0, 1.0, 1.8):
        B = k * R / need
        assert kp.run(1.0, B, 1.0, k, m, 0.1, 4000)[-1] == pytest.approx(m / (1 - R / need), rel=1e-6)
        assert kp.run(1.0, B, 1.0, k, 0.0, 0.1, 2000)[-1] < 1e-4
    q_a, k = np.array([0.4, 0.5]), np.array([0.5, 0.5])                      # two ways, one pool; the second needs less food
    S, l, need = 1.0, 0.1, k / q_a
    for m0 in (0.0, 0.05, 0.4):
        x, R = np.array([1.0, 1.0]), 1.0
        for _ in range(20000):
            x, R = x + 0.01 * (q_a * R * x + k * (np.array([m0, 0.0]) - x)), R + 0.01 * (S - R * x.sum() - l * R)
        if m0 < 0.4:                                                        # the kept loser stays beside the winner
            assert R == pytest.approx(need[1], rel=1e-3) and x[1] > 0.1
            assert x[0] == pytest.approx(m0 / (1 - R / need[0]), rel=1e-2, abs=1e-4)
        else:                                                               # paid enough it drives the better one out
            assert R < need[1] and x[1] < 1e-3
            assert x[0] == pytest.approx(m0 / (1 - R / need[0]), rel=1e-3) and R == pytest.approx(S / (x[0] + l), rel=1e-3)


def test_a_kept_seed_above_the_fold_always_grows():
    for p, B, k in ((1.5, 1.0, 0.8), (2.0, 0.7, 1.1), (3.0, 1.3, 0.6)):
        mc = kp.fold(B, p, k)
        settled = (k / B) ** (1 / (p - 1))
        x = kp.run(0.0, B, p, k, 0.97 * mc, 0.05, 4000)
        assert x[-1] < settled and x[-1] - x[-2] == pytest.approx(0, abs=1e-9)
        y = 0.0
        for _ in range(20000):
            y = kp.run(y, B, p, k, 1.03 * mc, 0.01, 1)[-1]
            if y > 1.5 * settled:
                break
        assert y > 1.5 * settled


def test_most_is_kept_for_a_famine_of_middle_length():
    m = np.concatenate([[0.0], np.geomspace(1e-3, 0.95, 120)])
    for s, load, beta in ((0.5, 0.8, 0.1), (0.7, 0.5, 0.1), (0.5, 0.8, 0.5)):
        R = 1 / (0.8 * beta)
        best = [m[kp.store_for_famine(m, T, R, load * (1 - beta) * R, 1.0, s, beta, 0.8, 1.0, dt=0.02).argmin()] for T in (0.25, 4, 32)]
        assert best[0] == 0 and best[1] > 0.01 and best[1] > 3 * best[2]


def test_for_long_famines_the_kept_size_falls_as_a_power():
    q = dict(a=1.0, s=0.5, beta=0.5, eta=0.8, k=0.7)
    R, full = 2.0, kp.end_size(0.8, 0.5, 0.7, 0.0)
    P = 0.8 * 0.5 * full**0.5 * R
    best = []
    for T in (10, 80, 160, 320):
        lo, hi = 1e-9 * full, 0.9 * full
        for _ in range(4):                                                  # zoom in the logarithm
            m = np.geomspace(lo, hi, 60)
            W = kp.store_for_famine(m, T, R, P, dt=0.02, **q)
            i = W.argmin()
            assert 0 < i < 59
            lo, hi = m[i - 1], m[i + 1]
        assert W.min() < kp.store_for_famine(np.array([1e-12 * full]), T, R, P, dt=0.02, **q)[0]
        best.append(m[i])
    assert best[0] > best[1] > best[2] > best[3]
    assert np.log2(best[2] / best[3]) == pytest.approx(1 / q["s"], rel=0.06)


def test_the_famine_store_is_what_a_run_needs():
    q = dict(a=1.0, s=0.5, beta=0.5, eta=0.8, k=0.7)
    m, T, R, P = 0.3, 4.0, 2.0, 0.7
    W = kp.store_for_famine(np.array([m]), T, R, P, **q)[0]
    xe = kp.end_size(0.8, 0.5, 0.7, m)
    first = kp.account(xe, lambda t: 0.0, m=m, P=P, F0=W, dt=0.01, steps=400, **q)
    then = kp.account(first["x"][-1], lambda t: R, m=m, P=P, F0=first["F"][-1], dt=0.01, steps=1500, **q)
    assert then["F"].min() == pytest.approx(0, abs=1e-4 * W) and then["F"][-1] > 0.1 * W and first["F"][-1] > 0
