"""Physics tests for wave PW2 (core/03_lanes/persistence/uet_intake_paths.py): ways in that are stores themselves."""

import importlib

import numpy as np
import pytest

ip = importlib.import_module("core.03_lanes.persistence.uet_intake_paths")
sel = importlib.import_module("core.03_lanes.persistence.uet_persistence_selection")

pytestmark = pytest.mark.physics


def draw(rng, s_lo=0.2, s_hi=0.8):
    return dict(a=rng.uniform(0.5, 2), s=rng.uniform(s_lo, s_hi), beta=rng.uniform(0.2, 0.8), eta=rng.uniform(0.4, 1), k=rng.uniform(0.3, 1.5))


def test_all_the_food_is_accounted_for():
    rng = np.random.default_rng(1)
    for i in range(16):
        q, n = draw(rng, 0.3, 1.2), 3
        a, k, x0 = rng.uniform(0.5, 2, n), rng.uniform(0.3, 1.5, n), rng.uniform(0.2, 2, n)
        F0, P, R0 = rng.uniform(3, 6), rng.uniform(0, 1), rng.uniform(0.5, 3)
        if i % 2:
            r = ip.run(x0, lambda t: 1 + 0.8 * np.sin(4 * t), a, q["s"], q["beta"], q["eta"], k, 0.004, 500, F0, P)
            pool = np.zeros(501)
        else:
            r = ip.run(x0, R0, a, q["s"], q["beta"], q["eta"], k, 0.004, 500, F0, P, S=rng.uniform(0.5, 3), l=rng.uniform(0.1, 1))
            pool = r["R"] - R0
            assert r["lost"][-1] > 0.01
        got = r["F"] - F0 + r["burnt"]
        assert r["given"] == pytest.approx(r["heat"] + r["lost"] + pool + got + r["x"].sum(1) - x0.sum(), abs=1e-9)
        assert got[-1] > 0.01 and np.all(np.diff(r["heat"]) > 0)


def test_one_way_follows_the_closed_form():
    rng = np.random.default_rng(2)
    for i in range(25):
        q, x0, R = draw(rng), rng.uniform(0.3, 2), rng.uniform(0.5, 3)
        if i > 19:
            q["s"], x0 = 1.5, 0.5 * ip.steady_size(R, q["a"], 1.5, q["beta"], q["eta"], q["k"])
        r = ip.run([x0], R, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], 0.004, 400)
        assert r["x"][:, 0] == pytest.approx(ip.one_way(r["t"], x0, R, **q), rel=1e-7)


def test_the_integrator_is_of_fourth_order():
    q, err = dict(a=1.2, s=0.6, beta=0.5, eta=0.7, k=0.9), []
    for n in (10, 20, 40):
        r = ip.run([0.3], 2.0, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], 2.0 / n, n)
        err.append(abs(r["x"][-1, 0] - ip.one_way(2.0, 0.3, 2.0, **q)))
    assert all(3.6 < np.log2(err[i] / err[i + 1]) < 4.5 for i in range(2))


def test_the_way_in_follows_what_was_eaten():
    rng = np.random.default_rng(3)
    for _ in range(10):
        q, R = draw(rng), rng.uniform(0.5, 2)
        x = ip.steady_size(R, **q)
        r = ip.run([x], 2 * R, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], 0.1 / q["k"], int(150 / (1 - q["s"])))
        got = ip.ease(r["x"][:, 0], q["a"], q["s"]) * 2 * R / (ip.ease(x, q["a"], q["s"]) * R)
        assert got[0] == pytest.approx(2.0, rel=1e-12)                       # at once: twice
        assert got[-1] == pytest.approx(2 ** (1 / (1 - q["s"])), rel=1e-4)   # in the end: more
        assert ip.net_intake(2 * R, **q) / ip.net_intake(R, **q) == pytest.approx(2 ** (1 / (1 - q["s"])), rel=1e-10)
        off = ip.run([x], 0.0, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], 0.02, 200)
        assert off["x"][:, 0] == pytest.approx(x * np.exp(-q["k"] * off["t"]), rel=1e-7)
        near = ip.one_way(np.array([0, 0.5]) / q["k"], 1.0001 * x, R, **q) / x - 1
        assert near[1] / near[0] == pytest.approx(np.exp(-0.5 * (1 - q["s"])), rel=1e-3)


def test_at_one_it_is_the_selection_law_of_layer_three():
    a, k, beta, eta = np.array([1.0, 1.4, 0.8]), np.array([0.5, 0.9, 0.3]), 0.5, 0.8
    need = ip.food_needed(a, beta, eta, k)
    q = eta * beta
    types = [sel.SystemType(q * a_i, 1 / q, k_i / q) for a_i, k_i in zip(a, k)]     # the same three as burners of layer 3
    assert need == pytest.approx([v.r_star() for v in types], rel=1e-12) and sel.predicted_winner(types) == need.argmin()
    N, R = sel.simulate_competition([1, 1, 0.01], 1.0, types, 2.0, 0.05, 20.0, 0.02)
    same = ip.run([1, 1, 0.01], 1.0, a, 1.0, beta, eta, k, 0.02, 1000, S=2.0, l=0.05)
    assert same["x"][-1] == pytest.approx(N, rel=1e-9) and same["R"][-1] == pytest.approx(R, rel=1e-9)
    r = ip.run([1, 1, 0.01], 1.0, a, 1.0, beta, eta, k, 0.05, 4000, S=2.0, l=0.05)
    assert need.argmin() == 2 and r["x"][-1, 2] / r["x"][-1].sum() > 0.999   # starts smallest, still stays alone
    assert r["R"][-1] == pytest.approx(need.min(), rel=1e-3)
    for f in (0.9, 1.1):                                                    # below R* it fades, above it grows, at the known rate
        g = ip.run([1.0], f * need[0], a[:1], 1.0, beta, eta, k[:1], 0.02, 200)["x"][:, 0]
        assert np.log(g[-1]) == pytest.approx(k[0] * (f - 1) * 4.0, rel=1e-6)


def test_below_one_all_ways_in_stay():
    a, k = np.array([1.0, 1.4, 0.8]), np.array([0.5, 0.9, 0.3])
    end = [ip.run(x0, 1.0, a, 0.5, 0.5, 0.8, k, 0.05, 3000, S=2.0, l=0.05)["x"][-1] for x0 in ([1, 1, 0.01], [0.01, 0.1, 2])]
    assert end[0] == pytest.approx(end[1], rel=1e-5)
    w = (a / k) ** 2
    assert end[0] / end[0].sum() == pytest.approx(w / w.sum(), rel=1e-5)


def test_above_one_a_small_start_dies_out():
    q = dict(a=1.0, s=1.6, beta=0.5, eta=0.8, k=0.6)
    xc = ip.steady_size(2.0, **q)
    lo, hi = (ip.run([f * xc], 2.0, [1.0], 1.6, 0.5, 0.8, [0.6], 0.01, 300)["x"][:, 0] for f in (0.98, 1.02))
    assert np.all(np.diff(lo) < 0) and np.all(np.diff(hi) > 0)


def test_the_best_share_is_s_at_a_given_level():
    rng = np.random.default_rng(4)
    b = np.linspace(0.001, 0.999, 99801)
    for _ in range(20):
        q, R = draw(rng), rng.uniform(0.5, 3)
        q.pop("beta")
        assert b[ip.net_intake(R, beta=b, **q).argmax()] == pytest.approx(q["s"], abs=3e-5)


def test_less_is_worth_spending_when_the_pool_runs_low():
    rng = np.random.default_rng(5)
    seen = []
    for _ in range(8):
        q, S, l = draw(rng), rng.uniform(0.5, 3), 10 ** rng.uniform(-2, 1)
        q.pop("beta")
        net = lambda b: ip.pool_end(S, l, beta=b, **q)[2]
        lo, hi = 1e-4, 0.999
        for _ in range(90):                                                 # golden section
            m1, m2 = hi - 0.6180339887 * (hi - lo), lo + 0.6180339887 * (hi - lo)
            lo, hi = (m1, hi) if net(m1) < net(m2) else (lo, m2)
        best = (lo + hi) / 2
        x, R, _ = ip.pool_end(S, l, beta=best, **q)
        escapes = l * R / S
        assert best == pytest.approx(q["s"] * escapes, abs=2e-5)
        assert 0 < best < q["s"]
        seen.append(escapes)
    assert min(seen) < 0.3 and max(seen) > 0.7


def test_the_pool_end_is_where_the_run_goes():
    q = dict(a=1.1, s=0.6, beta=0.4, eta=0.8, k=0.7)
    r = ip.run([0.2], 1.0, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], 0.05, 1200, S=1.5, l=0.4)
    x, R, net = ip.pool_end(1.5, 0.4, **q)
    assert (r["x"][-1, 0], r["R"][-1]) == pytest.approx((x, R), rel=1e-7)
    assert (r["F"][-1] - r["F"][-2]) / 0.05 == pytest.approx(net, rel=1e-6)


def test_food_is_back_and_it_still_dies():
    rng = np.random.default_rng(6)
    for _ in range(15):
        q, R = draw(rng), rng.uniform(1, 3)
        x, P = ip.steady_size(R, **q), rng.uniform(0.5, 0.95) * ip.net_intake(R, **q)
        x0 = rng.uniform(0.02, 0.15) * x * (P / ip.net_intake(R, **q)) ** (1 / q["s"])
        need, T = ip.store_to_come_back(x0, R, P, **q), ip.time_to_cover(x0, R, P, **q)
        assert 0 < need < P * T
        low = [ip.run([x0], R, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], T / 400, 800, f * need, P)["F"].min() for f in (0.98, 1.0, 1.02)]
        assert low[0] < 0 < low[2] and low[1] == pytest.approx(0, abs=2e-4 * need)
        full = ip.run([x], R, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], T / 400, 800, 0.98 * need, P)["F"]
        assert np.all(np.diff(full) > 0)                                    # same store, same food, a kept way in: lives
        assert ip.store_to_come_back(x, R, P, **q) == 0.0
        assert ip.store_to_come_back(x0, R, 1.01 * ip.net_intake(R, **q), **q) == np.inf
