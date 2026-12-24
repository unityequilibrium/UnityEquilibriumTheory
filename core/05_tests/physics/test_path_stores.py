"""Physics tests for wave PW1 (core/03_lanes/persistence/uet_path_stores.py): paths that are stores themselves."""

import importlib

import numpy as np
import pytest

pw = importlib.import_module("core.03_lanes.persistence.uet_path_stores")

pytestmark = pytest.mark.physics


def draw(rng, s_lo=0.3, s_hi=2.5):
    return dict(a=rng.uniform(0.5, 3), s=rng.uniform(s_lo, s_hi), beta=rng.uniform(0.2, 3), eta=rng.uniform(0.3, 1), k=rng.uniform(0.3, 2))


def test_what_is_drawn_is_heat_plus_growth():
    rng = np.random.default_rng(1)
    for _ in range(20):
        n, q = 4, draw(rng, 0.3, 1.5)
        a, k = rng.uniform(0.5, 3, n), rng.uniform(0.3, 2, n)
        x0, S, P0, F0 = rng.uniform(0.5, 2, n), rng.uniform(0, 2), rng.uniform(0, 1), rng.uniform(5, 9)
        r = pw.run(x0, lambda t: 1 + 0.5 * np.sin(3 * t), a, q["s"], q["beta"], q["eta"], k, 0.002, 800, F0, S, P0)
        grown = r["x"].sum(1) - x0.sum()
        assert r["drawn"] == pytest.approx(r["heat"] + grown, abs=1e-9)
        assert r["F"] == pytest.approx(F0 + S * r["t"] - r["drawn"], abs=1e-9)
        assert np.all(np.diff(r["heat"]) > 0) and abs(grown[-1]) > 1e-3


def test_one_path_follows_the_closed_form():
    rng = np.random.default_rng(2)
    for _ in range(25):
        q, x0, J = draw(rng), rng.uniform(0.5, 2), rng.uniform(0.5, 2)
        r = pw.run([x0], J, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], 0.001, 1500)
        assert r["x"][:, 0] == pytest.approx(pw.one_path(r["t"], x0, J, **q), rel=1e-8)
    t = np.linspace(0, 3, 7)
    assert pw.one_path(t, 1.7, 0.0, 1.0, 1.3, 1.0, 0.5, 0.8) == pytest.approx(1.7 * np.exp(-0.8 * t), rel=1e-12)


def test_the_integrator_is_of_fourth_order():
    q = dict(a=1.2, s=0.8, beta=1.5, eta=0.7, k=0.9)
    err = []
    for n in (20, 40, 80):
        r = pw.run([0.4], 1.3, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], 2.0 / n, n)
        err.append(abs(r["x"][-1, 0] - pw.one_path(2.0, 0.4, 1.3, **q)))
    assert all(3.6 < np.log2(err[i] / err[i + 1]) < 4.6 for i in range(2))


def test_a_new_task_costs_less_with_practice():
    rng = np.random.default_rng(3)
    for _ in range(20):
        q, J, f = draw(rng, 0.3, 2), rng.uniform(0.5, 2), rng.uniform(1.2, 4)
        x = pw.one_path(1e6, 1.0, J, **q)
        before = pw.burn(J, np.array([x]), q["a"], q["s"], q["beta"])
        r = pw.run([x], f * J, [q["a"]], q["s"], q["beta"], q["eta"], [q["k"]], 0.01 / q["k"], 1500)
        P = np.array([pw.burn(f * J, y, q["a"], q["s"], q["beta"]) for y in r["x"][::50]])
        assert np.all(np.diff(P) < 1e-12)
        assert P[0] / before == pytest.approx(f**2, rel=1e-9)
        assert P[-1] / before == pytest.approx(f ** (2 / (1 + q["s"])), rel=1e-6)
        assert P[0] / P[-1] == pytest.approx(pw.practice_gain(f, q["s"]), rel=1e-6)
        assert P[-1] == pytest.approx(pw.steady_burn(f * J, **q), rel=1e-6)


def test_less_need_lowers_the_burn_and_the_path_fades():
    q = dict(a=1.0, s=1.0, beta=1.0, eta=0.6, k=0.5)
    x = pw.one_path(1e6, 1.0, 2.0, **q)
    r = pw.run([x], 0.5, [1.0], 1.0, 1.0, 0.6, [0.5], 0.01, 3000)
    P = [pw.burn(0.5, y, 1.0, 1.0, 1.0) for y in (r["x"][0], r["x"][-1])]
    assert np.all(np.diff(r["x"][:, 0]) < 0)
    assert P[0] < P[1] < pw.steady_burn(2.0, **q)                      # too large a path carries cheaply, then settles
    assert P[1] / pw.steady_burn(2.0, **q) == pytest.approx(0.25, rel=1e-6)


def test_the_best_spending_on_building_is_s_times_the_loss():
    rng = np.random.default_rng(4)
    for _ in range(20):
        q, J = draw(rng), rng.uniform(0.5, 2)
        q.pop("beta")
        b = np.exp(np.linspace(np.log(q["s"]) - 1, np.log(q["s"]) + 1, 20001))
        P = pw.steady_burn(J, beta=b, **q)
        assert b[P.argmin()] == pytest.approx(q["s"], rel=2e-4)
        assert P / P.min() == pytest.approx(pw.over_least(b, q["s"]), rel=1e-7)
        # the same least from choosing the size by hand: carrying loss plus upkeep k x/eta
        x = np.exp(np.linspace(-6, 6, 200001))
        assert (J**2 / (q["a"] * x ** q["s"]) + q["k"] * x / q["eta"]).min() == pytest.approx(P.min(), rel=1e-6)
    assert pw.over_least(2, 1) == pytest.approx(1.5 / np.sqrt(2)) and pw.over_least(2, 1) < 1.07


def test_nobody_orders_it_and_the_cost_still_falls():
    rng = np.random.default_rng(5)
    for _ in range(25):
        n, q = 5, draw(rng, 0.3, 2)
        a, k, x, J = rng.uniform(0.5, 3, n), rng.uniform(0.3, 2, n), rng.uniform(0.3, 2, n), rng.uniform(0.5, 2)
        g = np.empty(n)
        for i in range(n):
            h = np.zeros(n)
            h[i] = 1e-6
            g[i] = (pw.falling(J, x + h, a, q["s"], q["beta"], q["eta"], k) - pw.falling(J, x - h, a, q["s"], q["beta"], q["eta"], k)) / 2e-6
        v = pw.dxdt(J, x, a, q["s"], q["beta"], q["eta"], k)
        b = q["eta"] * q["beta"]
        assert v == pytest.approx(-b * x / q["s"] * g, rel=1e-5, abs=1e-7)
        r = pw.run(x, J, a, q["s"], q["beta"], q["eta"], k, 0.01, 1000)
        E = [pw.falling(J, y, a, q["s"], q["beta"], q["eta"], k) for y in r["x"]]
        assert np.all(np.diff(E) < 1e-12) and E[-1] < E[0]
        best = pw.falling(J, x, a, q["s"], q["s"], q["eta"], k)          # beta = s: it is loss plus upkeep
        assert best == pytest.approx(pw.loss(J, x, a, q["s"]).sum() + (k * x).sum() / q["eta"], rel=1e-12)


def test_many_paths_stay_below_one():
    rng = np.random.default_rng(6)
    for _ in range(15):
        s = rng.uniform(0.2, 0.7)
        a, k = rng.uniform(0.7, 1.5, 4), rng.uniform(0.7, 1.5, 4)
        ends = [pw.run(rng.uniform(0.1, 3, 4), 1.0, a, s, 1.0, 0.8, k, 0.05, 3000)["x"][-1] for _ in range(2)]
        assert ends[0] == pytest.approx(ends[1], rel=1e-6)              # the start is forgotten
        assert ends[0] / ends[0].sum() == pytest.approx(pw.shares(a, k, s), rel=1e-6)


def test_one_path_stays_above_one_and_history_binds():
    s, a, k = 2.0, np.array([1.0, 1.5]), np.array([1.0, 1.0])
    need = pw.newcomer_needs(a[0], k[0], a[1], k[1], s)
    x1 = pw.one_path(1e6, 1.0, 1.0, 1.0, s, 1.0, 0.8, 1.0)
    assert need == pytest.approx(1 / 1.5)
    small = pw.dxdt(1.0, np.array([x1, 1e-6]), a, s, 1.0, 0.8, k)
    assert small[0] == pytest.approx(0, abs=1e-5) and small[1] < 0
    for f, winner in ((0.9, 0), (1.1, 1)):
        r = pw.run([x1, f * need * x1], 1.0, a, s, 1.0, 0.8, k, 0.02, 3000)
        end = r["x"][-1] / r["x"][-1].sum()
        assert end[winner] > 0.999                                      # the easier path loses if it starts too small


def test_at_one_the_easier_path_wins_from_any_start():
    a, k = np.array([1.0, 1.3, 1.2]), np.array([1.0, 1.0, 0.8])          # a/k = 1, 1.3, 1.5
    for x0 in ([5, 0.1, 0.01], [0.01, 5, 0.01]):
        x = pw.run(x0, 1.0, a, 1.0, 1.0, 0.8, k, 0.05, 4000)["x"][-1]
        assert x[2] / x.sum() > 0.999
    r = pw.run([3, 1], 1.0, [1, 1], 1.0, 1.0, 0.8, [1, 1], 0.02, 500)["x"]
    assert r[:, 0] / r[:, 1] == pytest.approx(3.0, rel=1e-9)


def test_a_change_of_setting_moves_the_use():
    x = pw.run([1, 1], 1.0, [2.0, 1.0], 0.5, 1.0, 0.8, [1, 1], 0.05, 1000)["x"][-1]
    y = pw.run(x, 1.0, [1.0, 2.0], 0.5, 1.0, 0.8, [1, 1], 0.05, 1000)["x"][-1]
    assert x[0] > x[1] and y == pytest.approx(x[::-1], rel=1e-6)


def test_readiness_is_never_paid_back_in_energy():
    rng = np.random.default_rng(7)
    for _ in range(25):
        x, eta, k, t = rng.uniform(0.5, 3), rng.uniform(0.3, 1), rng.uniform(0.2, 2), rng.uniform(0.01, 6)
        keep = k * x * t / eta                                          # replace what fades, all the time
        rebuild = (x - pw.one_path(t, x, 0.0, 1.0, 1.0, 1.0, eta, k)) / eta
        assert pw.extra_for_readiness(x, eta, k, t) == pytest.approx(keep - rebuild, rel=1e-9)
        assert keep > rebuild


def test_a_starved_living_path_is_paid_by_the_system():
    phi, p = 0.2, 0.5
    assert pw.living_path_draw(p / phi, phi, p) == 0.0 and pw.living_path_draw(3.0, phi, p) == 0.0
    J = np.array([0.0, 1.0, 2.0, 2.4])
    d = np.array([pw.living_path_draw(j, phi, p) for j in J])
    assert d + phi * J == pytest.approx(np.full(4, p)) and np.all(np.diff(d) < 0)


def test_the_need_is_split_the_way_that_loses_least():
    rng = np.random.default_rng(8)
    for _ in range(25):
        a, x, s, J = rng.uniform(0.5, 3, 4), rng.uniform(0.3, 2, 4), rng.uniform(0.3, 2), rng.uniform(0.5, 2)
        C = pw.conductance(x, a, s)
        j = pw.carried(J, C)
        assert j.sum() == pytest.approx(J, rel=1e-12)
        assert j**2 / C == pytest.approx(pw.loss(J, x, a, s), rel=1e-12)
        for _ in range(5):
            d = rng.normal(0, 0.05, 4)
            assert ((j + d - d.mean()) ** 2 / C).sum() > (j**2 / C).sum()
