"""Physics tests for wave FN1 (core/03_lanes/persistence/uet_foundation.py): the six statements as one account."""

import importlib
from math import exp, inf, log

import numpy as np
import pytest

fn = importlib.import_module("core.03_lanes.persistence.uet_foundation")
jam = importlib.import_module("core.03_lanes.persistence.uet_jam")
sr = importlib.import_module("core.03_lanes.persistence.uet_store_rounds")

pytestmark = pytest.mark.physics


def random_run(rng, n=5, steps=400, dt=0.01):
    s, p, m, l = rng.uniform(0, 2, n), rng.uniform(0.5, 3, n), rng.uniform(0, 1, n), rng.uniform(0, 0.3, n)
    K, F0 = rng.uniform(0, 1, (n, n)), rng.uniform(1, 6, n)
    r = fn.run(F0, lambda F, t: s * (1 + np.sin(3 * t + np.arange(n))), lambda F, t: p * (1 + m * np.maximum(F, 0) / F0),
               lambda F, t: l * np.maximum(F, 0), lambda F, t: K * (1 + np.cos(5 * t)) / 2, dt, steps)
    return r, F0, p, dt


def test_a_group_keeps_the_same_account_as_a_member():
    rng = np.random.default_rng(1)
    for _ in range(25):
        r, *_ = random_run(rng)
        parts = [fn.account(r, [i]) for i in range(5)]
        for g in ([0, 1], [1, 3, 4], [0, 1, 2, 3, 4]):
            a = fn.account(r, g)
            assert a["end"] == pytest.approx(a["start"] + a["in"] + a["across"] - a["burnt"] - a["lost"], abs=1e-9)
            for k in ("start", "in", "burnt", "lost", "end"):
                assert a[k] == pytest.approx(sum(parts[i][k] for i in g), abs=1e-9)
        assert fn.account(r, range(5))["across"] == 0.0
        assert sum(abs(q["across"]) for q in parts) > 0.01      # transfers did happen inside


def test_what_stands_beyond_its_store_was_fed():
    rng = np.random.default_rng(2)
    beyond = 0
    for _ in range(40):
        r, F0, p, dt = random_run(rng)
        for i in range(5):
            alive = np.nonzero(r["F"][:, i] > 0)[0]
            t, k = alive[-1] * dt, alive[-1]
            fed = r["in"][k, i] + r["moved"][k, :, i].sum() - r["moved"][k, i, :].sum()
            assert fed >= fn.least_fed(t, F0[i], p[i]) - 1e-9
            beyond += fn.least_fed(t, F0[i], p[i]) > 0
    assert beyond > 20


@pytest.mark.parametrize("F0,p,s", [(2.0, 0.5, 0.0), (3.0, 2.0, 1.5), (1.0, 4.0, 3.0)])
def test_the_least_feeding_is_met_exactly_by_constant_burn_at_the_end(F0, p, s):
    end = F0 / (p - s)
    assert s * end == pytest.approx(fn.least_fed(end, F0, p), abs=1e-12)
    assert fn.least_fed(F0 / p, F0, p) == pytest.approx(0, abs=1e-12) and fn.least_fed(0.9 * F0 / p, F0, p) < 0


def test_a_fed_system_passes_for_closed_up_to_a_time():
    rng = np.random.default_rng(3)
    for _ in range(30):
        F0, p, g, m, share = rng.uniform(5, 9), rng.uniform(0.1, 1), rng.uniform(0.05, 0.5), rng.uniform(0, 1), rng.uniform(0.02, 0.2)
        t = min(fn.closed_until(share, F0, g), 3.0)
        burn = lambda F, _: p * (np.maximum(F, 0) / F0) ** m
        zero, none = (lambda F, _: 0 * F), (lambda F, _: np.zeros((1, 1)))
        steps = 500
        fed = fn.run([F0], lambda F, x: g * (0.5 + 0.5 * np.sin(4 * x) + 0 * F), burn, zero, none, t / steps, steps)["F"][:, 0]
        shut = fn.run([F0], zero, burn, zero, none, t / steps, steps)["F"][:, 0]
        assert np.all(np.abs(fed - shut) <= share * F0 + 1e-9)
    # the bound is reached by a burn that ignores the store, and fails if a fuller store burns less
    dt, steps = 0.001, 2000
    F = lambda burn, g: fn.run([5.0], lambda F, _: g + 0 * F, burn, lambda F, _: 0 * F, lambda F, _: np.zeros((1, 1)), dt, steps)["F"][-1, 0]
    flat, falling = (lambda F, _: 1.0 + 0 * F), (lambda F, _: np.maximum(2.0 - 0.3 * F, 0.1))
    assert F(flat, 0.2) - F(flat, 0.0) == pytest.approx(0.2 * dt * steps, rel=1e-9)
    assert F(falling, 0.2) - F(falling, 0.0) > 1.2 * 0.2 * dt * steps
    assert fn.closed_until(0.1, 5.0, 0.0) == inf


def test_enough_on_average_is_not_enough():
    # intake comes in bursts that pay for everything on average; the store has to cover the gap
    gap, burn = 40, 1.0
    net = np.tile(np.r_[np.full(gap, -burn), np.full(gap, burn)], 5)
    assert net.sum() == 0 and fn.largest_deficit(net) == gap * burn
    rng = np.random.default_rng(4)
    for _ in range(200):
        net = rng.normal(0.02, 1, 300)
        need = fn.largest_deficit(net)
        if need == 0:
            continue
        for F0, lives in ((need * 1.001 + 1e-9, True), (need * 0.999 - 1e-9, False)):
            assert bool(np.all(F0 + np.cumsum(net) > 0)) is lives
    assert fn.largest_deficit(np.ones(5)) == 0.0


def test_a_picture_never_misleads_when_it_decides_and_leaves_the_rest_open():
    rng = np.random.default_rng(5)
    met = {"stands": [0, 0], "gone": [0, 0], "open": [0, 0]}
    for _ in range(4000):
        F, a, d = rng.uniform(1, 5), rng.uniform(0, 12), np.sort(rng.uniform(-0.5, 2, 2))
        drain = rng.uniform(d[0], d[1], 20)
        stands = bool(np.all(F - np.cumsum(drain) * a / 20 > 0))
        met[fn.picture(F, a, *d)][stands] += 1
    assert met["stands"][0] == 0 and met["stands"][1] > 100
    assert met["gone"][1] == 0 and met["gone"][0] > 100
    assert min(met["open"]) > 100
    assert fn.picture(1.0, 1e9, 0.0, 2.0) == "open"             # intake unknown: no age proves the end
    assert fn.picture(1.0, 1e9, -1.0, 0.0) == "stands"


def test_the_trace_of_a_life_from_the_entropy_it_makes():
    # a two-level store relaxing in a bath: entropy made (flux times force) against the store it gives up over T
    T, gap, w = 1.7, 0.9, 1.0
    q = 1 / (1 + exp(gap / T))
    up, down = w * q, w * (1 - q)
    store = lambda x: T * (x * log(x / q) + (1 - x) * log((1 - x) / (1 - q)))
    f = lambda x: up * (1 - x) - down * x
    p, dt, made, p0 = 0.95, 1e-3, 0.0, 0.95
    rate = lambda x: f(x) * log(up * (1 - x) / (down * x))
    for _ in range(3000):
        mid = p + 0.5 * dt * f(p)
        made += rate(mid) * dt
        p += dt * f(mid)
    assert rate(0.95) > 0
    rounds = 1 - store(p) / store(p0)
    assert made == pytest.approx(fn.trace(rounds, store(p0), T), rel=1e-5)
    # fed life: the trace grows with the rounds, not with the store alone
    rng = np.random.default_rng(6)
    _, burnt, _, _, _ = sr.live(2.0, lambda F, t: 1.0, lambda F, t: 0.75, 0.0, 0.0, rng, 1e-3, inf)
    assert fn.trace(burnt / 2.0, 2.0, 300.0) == pytest.approx(8.0 / 300.0, rel=1e-6)


def test_the_least_burn_that_holds_a_shape_is_how_fast_it_would_fall_apart():
    rng = np.random.default_rng(7)
    for _ in range(40):
        T, gap, w, x = rng.uniform(0.3, 2), rng.uniform(0.1, 2), rng.uniform(0.2, 3), rng.uniform(0.05, 0.95)
        up, down = w * exp(-gap / T), w
        q = up / (up + down)
        F = lambda y: gap * y + T * (y * log(y) + (1 - y) * log(1 - y))
        flow, d = up * (1 - x) - down * x, 1e-6
        falls = -(F(x + d) - F(x - d)) / (2 * d) * flow             # the shape left to itself
        need = fn.least_burn(x, up, down, T)
        assert need == pytest.approx(falls, rel=1e-5, abs=1e-9) and need >= 0
        assert fn.least_burn(q, up, down, T) == pytest.approx(0, abs=1e-12)      # a rest state needs nothing
        if x > q:
            burns = [fn.burn_with_drive(x, up, down, T, b) for b in (0.1, 1.0, 10.0, 1e6)]
            assert all(a > b for a, b in zip(burns, burns[1:])) and burns[-1] >= need - 1e-9
            assert burns[-1] == pytest.approx(need, rel=1e-3, abs=1e-4)


def test_a_burn_that_fades_with_the_store_never_empties_it():
    k, F0, F_min = 0.8, 5.0, 0.5
    r = fn.run([F0], lambda F, t: 0 * F, lambda F, t: k * F, lambda F, t: 0 * F, lambda F, t: np.zeros((1, 1)), 1e-3, 20000)
    F = r["F"][:, 0]
    assert F[-1] > 0
    at = np.nonzero(F <= F_min)[0][0]
    assert at * 1e-3 == pytest.approx(log(F0 / F_min) / k, rel=2e-3)
    assert r["burnt"][at, 0] / F0 == pytest.approx(1 - F_min / F0, rel=2e-3)


def test_the_worked_case_by_hand_and_by_running_it():
    c = fn.worked_case()
    assert c["hermit ends"] == 5 and c["town ends"] == 10 and c["total at the end"] == 150 and c["seen until"] == 25
    assert c["town took in"] == 20 == c["least fed"] and c["town burnt"] == 40 and c["rounds"] == 2
    assert c["trace"] == pytest.approx(40 / 300) and c["trace"] == pytest.approx(fn.trace(2, 20, 300))
    assert c["kinds present"] == pytest.approx(0.01) and c["kinds seen"] == pytest.approx(10)
    # the same case through the older modules and through the general run
    S, P, K = [10, 0], [3, 4], [[0, 2], [0, 0]]
    t, who, total = jam.first_death([100, 20], S, P, K, lambda F, t: np.array(K, float), 0.01, 50)
    assert (t, who, total) == (pytest.approx(10), 1, pytest.approx(150)) and jam.time_left([100, 20], S, P, K, [1]) == 10
    assert jam.shortfall(S, P, K, [0, 1]) < 0 < jam.shortfall(S, P, K, [1])
    r = fn.run([100, 20], lambda F, t: np.array(S, float), lambda F, t: np.array(P, float), lambda F, t: 0 * F, lambda F, t: np.array(K, float), 0.01, 999)
    assert r["F"][-1].sum() == pytest.approx(120 + 3 * 9.99) and r["F"][-1][1] == pytest.approx(0.02)
    assert fn.worked_case(K=5.0)["town ends"] == inf            # a road that carries the need: nobody ends


def test_all_six_hold_together_and_none_is_idle():
    assert all(fn.worked_case()["says"].values())
    lost = {p: {k for k, v in fn.worked_case(p)["says"].items() if not v} for p in fn.PREMISES}
    assert all(lost.values())
    assert lost["paths"] == {"a part ends while the total grows", "seen after it is gone"}
    assert lost["news"] == {"seen after it is gone"} and lost["trace"] == {"seen is not present"}
    for p in ("account", "need", "end"):
        assert lost[p] == {"alone it ends", "a part ends while the total grows", "seen after it is gone"}
    with pytest.raises(ValueError):
        fn.worked_case("other")
