"""Physics tests for wave OS2 (03_lanes/persistence/uet_store_network.py). OS1 and earlier waves serve as references."""

from __future__ import annotations

import importlib.util
import sys
from math import log, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


os1 = load("persistence/uet_one_store.py")
os2 = load("persistence/uet_store_network.py")
tf = load("persistence/uet_layer3_trace_feedback.py")
d1 = load("persistence/uet_entropy_divider.py")


def const(v):
    return lambda e: np.full_like(np.asarray(e, float), v)


def power(a, m):
    return lambda e: a * np.maximum(np.asarray(e, float), 0.0) ** m


LEAN = lambda e: 0.1 + 0.8 * (1 - e)
FAT = lambda e: 0.1 + 0.8 * e
BASE = dict(uptake=power(1.0, 0.3), burn=power(0.5, 1.3), noise=0.5, E=1.0)


# 1, 2 balance -----------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("hit", [LEAN, FAT, lambda e: 0.6 * e * (1 - e) + 0.05, const(0.3)])
@pytest.mark.parametrize("part", [np.inf, 0.1, 0.25, 0.6])
@pytest.mark.parametrize("R", [0.7, 1.2])
def test_growth_obeys_the_balance_for_any_hits(hit, part, R):
    lam, av = os2.shape(R, hit=hit, part=part, **BASE)
    assert lam == pytest.approx(os2.balance(R, av), abs=2.5e-4)
    if part == np.inf:
        assert av["taken"] == pytest.approx(av["hitstore"], rel=1e-12)
    else:
        assert av["taken"] < av["hitstore"]


def test_balance_converges_at_second_order():
    err = []
    for n in (40, 80, 160):
        lam, av = os2.shape(0.9, hit=LEAN, part=0.25, n=n, **BASE)
        err.append(abs(lam - os2.balance(0.9, av)))
    assert np.log2(err[0] / err[1]) == pytest.approx(2, abs=0.2) and np.log2(err[1] / err[2]) == pytest.approx(2, abs=0.2)


@pytest.mark.parametrize("h", [0.0, 0.2, 0.7])
def test_constant_hits_that_kill_are_wave_os1(h):
    lam, av = os2.shape(0.9, hit=const(h), **BASE)
    lam1, av1 = os1.shape(0.9, hit=h, **BASE)
    assert lam == pytest.approx(lam1, abs=1e-10) and av["store"] == pytest.approx(av1["store"], rel=1e-9)
    assert av["taken"] == pytest.approx(h * av["store"], rel=1e-10)


def test_members_followed_one_by_one_with_part_hits():
    rng, n, dt, R = np.random.default_rng(3), 20000, 0.001, 0.9
    lam, _ = os2.shape(R, hit=LEAN, part=0.25, **BASE)
    F, logn = rng.uniform(0.2, 0.9, n), 0.0
    for i in range(6000):
        F = F + os1.flow(F, R, BASE["uptake"], BASE["burn"]) * dt + 0.5 * sqrt(dt) * rng.standard_normal(F.size)
        F = F[F > 0]
        F = F - 0.25 * (rng.random(F.size) < LEAN(F) * dt)
        F = F[F > 0]
        d = F >= 1.0
        F = np.concatenate([np.where(d, F / 2, F), F[d] / 2])
        if i >= 2000:
            logn += log(F.size / n)
        F = F[rng.integers(0, F.size, n)]
    assert logn / (4000 * dt) == pytest.approx(lam, abs=0.06)


def same_rate(shape_of_hit, rate):
    """Hits scaled so that the kill rate at the threshold is `rate`."""
    from scipy.optimize import brentq

    def run(k):
        return os2.threshold(0.05, 5.0, hit=lambda e: k * shape_of_hit(e), **{**BASE, "noise": 0.5}, n=100)

    k = brentq(lambda k: run(k)[1]["hit"] - rate, 0.05, 5.0, xtol=1e-7)
    return run(k)


def test_at_one_kill_rate_lean_takers_cost_less_than_fat_takers():
    (Rl, al), (Rf, af), (Rc, ac) = (same_rate(f, 0.3) for f in (LEAN, FAT, const(1.0)))
    assert Rl < Rc < Rf
    for R, a in ((Rl, al), (Rf, af), (Rc, ac)):
        assert a["hit"] == pytest.approx(0.3, abs=1e-5)
        assert R == pytest.approx(os2.threshold_from(a), rel=2e-3)
    cov = lambda a: a["taken"] - a["hit"] * a["store"]
    assert cov(al) < 0 < cov(af) and abs(cov(ac)) < 1e-12


def test_part_hits_may_take_without_killing():
    free = os2.shape(1.0, hit=const(0.0), **BASE)
    lam, av = os2.shape(1.0, hit=lambda e: 0.4 * (e > 0.5), part=0.25, **BASE)
    assert lam == pytest.approx(os2.balance(1.0, av), abs=2.5e-4) and lam < free[0]
    with pytest.raises(ValueError):
        os2.operator(1.0, hit=const(0.1), part=0.0033, n=200, **BASE)


def test_food_and_sink_stay_one_product():
    a, _ = os2.threshold(0.05, 6.0, hit=LEAN, **BASE)
    b, av = os2.threshold(0.05, 12.0, hit=LEAN, gain=0.4, **BASE)
    assert 0.4 * b == pytest.approx(a, rel=1e-7) and b == pytest.approx(os2.threshold_from(av, 0.4), rel=2e-3)


# 3 takers and taken -----------------------------------------------------------------------------------------------
PAR = dict(S=5.0, delta=0.4, c=0.8, P1=0.3, F1=1.4, P2=0.2, F2=2.5, a=0.15, phi=0.7, y=0.6)


def test_ledger_of_two_levels_closes():
    rng = np.random.default_rng(1)
    for N, M, R in rng.uniform(0.1, 5, (20, 3)):
        dN, dM, dR, heat = os2.two_levels(N, M, R, **PAR)
        gain = PAR["F1"] * dN + PAR["F2"] * dM + dR
        assert gain == pytest.approx(PAR["S"] - PAR["delta"] * R - heat, rel=1e-10)


def test_steady_number_of_members_is_set_by_the_takers_need():
    f = lambda t, v: os2.two_levels(*v, **PAR)[:3]
    s = solve_ivp(f, (0, 4000), [2.0, 0.3, 3.0], method="LSODA", rtol=1e-10, atol=1e-12)
    N, M, R = s.y[:, -1]
    assert N == pytest.approx(os2.taker_needs(PAR["P2"], 0.0, PAR["y"], PAR["a"], PAR["phi"] * PAR["F1"]), rel=1e-6)
    # members pay for the takers: R c = P1 + a phi M F1 (result 1 with E[l] = h F)
    assert PAR["c"] * R == pytest.approx(PAR["P1"] + PAR["a"] * PAR["phi"] * M * PAR["F1"], rel=1e-6)
    assert M > 0


def test_fixed_food_gives_lotka_volterra_and_its_constant_of_motion():
    p = PAR
    al, be, ga, de = (p["c"] * 2.0 - p["P1"]) / p["F1"], p["a"] * p["phi"], p["P2"] / p["F2"], p["y"] * p["a"] * p["phi"] * p["F1"] / p["F2"]
    f = lambda t, v: os2.two_levels(v[0], v[1], 2.0, **p)[:2]
    for N, M in ((1.0, 2.0), (4.0, 0.5)):
        assert f(0, (N, M)) == pytest.approx((al * N - be * N * M, de * N * M - ga * M), rel=1e-12)
    s = solve_ivp(f, (0, 60), [3.0, 4.0], rtol=1e-11, atol=1e-13)
    V = de * s.y[0] - ga * np.log(s.y[0]) + be * s.y[1] - al * np.log(s.y[1])
    assert np.ptp(V) < 1e-7 * abs(V[0])


# 4 one pool, one sink ----------------------------------------------------------------------------------------------
CASES = [(30.0, 1.0, 1.0), (30.0, 0.05, 1.0), (20.0, 3e-9, 4.0)]


@pytest.mark.parametrize("S,G,m", CASES)
@pytest.mark.parametrize("c,need,Th", [((1, 1), (1.0, 1.35), (600, 800)), ((1, 2), (1, 1.7), (600, 600)), ((1, 0.6, 1.5), (1, 0.7, 1.9), (600, 700, 900))])
def test_one_type_stays_the_one_that_meets_the_supply_line_at_the_lowest_pool(S, G, m, c, need, Th):
    n, R, Tc = os2.compete(c, need, Th, S, 1.0, G, 300.0, 2.0, 0.05, 2e5, m)
    Rs = np.array([os2.rest(S, 1.0, t, p / a, G, 300.0, m)[0] for a, p, t in zip(c, need, Th)])
    win = int(np.nanargmin(Rs))
    assert R == pytest.approx(Rs[win], rel=1e-5)
    assert Tc == pytest.approx(os2.rest(S, 1.0, Th[win], need[win] / c[win], G, 300.0, m)[1], rel=1e-5)
    assert S - R == pytest.approx(os2.dump(Tc, 300.0, G, m), rel=1e-6)
    assert n[win] > 0 and all(n[i] < 1e-6 * n[win] for i in range(len(n)) if i != win)


def test_winner_turns_with_the_supply_when_the_source_temperatures_differ():
    types = [(1.0, 1.0, 600.0), (1.0, 1.35, 800.0)]
    lo, hi = ([os2.rest(S, 1.0, t, p / a, 0.05, 300.0)[0] for a, p, t in types] for S in (2.2, 30.0))
    assert lo[0] < lo[1] and hi[1] < hi[0]
    same = [(1.0, 1.0, 600.0), (2.0, 1.7, 600.0)]
    for S in (2.2, 8.0, 30.0):
        r = [os2.rest(S, 1.0, t, p / a, 0.05, 300.0)[0] for a, p, t in same]
        assert r[1] < r[0]


def test_a_type_that_cannot_live_has_no_rest_point():
    assert np.isnan(os2.rest(1.0, 1.0, 600.0, 0.9, 1.0, 300.0)[0])


# 5 sink contacts of any power ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("m,G", [(1.0, 1.0), (4.0, 1e-8), (2.0, 2e-3)])
def test_crowd_from_the_dynamics(m, G):
    q, P, Th, Ts = 4.0, 1.0, 600.0, 300.0

    def rhs(t, y):
        return [0.2 * y[0] * ((1 - y[1] / Th) * q - P), (y[0] * q - os2.dump(y[1], Ts, G, m)) / 5.0]

    n, Tc = os2.crowd(q, P, G, Th, Ts, m)
    y = solve_ivp(rhs, (0, 5000), [n / 5, Ts], method="LSODA", rtol=1e-10).y[:, -1]
    assert y[0] == pytest.approx(n, rel=1e-5) and y[1] == pytest.approx(Tc, rel=1e-6)
    qb, most = os2.crowd_most(P, G, Th, Ts, m)
    assert os2.crowd(qb, P, G, Th, Ts, m)[0] == pytest.approx(most, rel=1e-9)
    for f in (0.98, 1.02):
        assert os2.crowd(f * qb, P, G, Th, Ts, m)[0] < most
    if m == 1.0:
        assert (qb, most) == pytest.approx(os1.crowd_most(P, G, Th, Ts), rel=1e-5)


@pytest.mark.parametrize("m", [1.0, 2.0, 4.0])
def test_sink_temperature_inverts_the_contact(m):
    for Tc in (310.0, 450.0):
        assert os2.sink_temperature(os2.dump(Tc, 300.0, 0.7, m), 300.0, 0.7, m) == pytest.approx(Tc, rel=1e-12)


# 6 a trace that changes the uptake ----------------------------------------------------------------------------------
def test_trace_wave_is_the_case_of_constant_stores():
    a0, beta, d, F, delta, w, kappa = [1.0, 0.6], [0.0, 0.5], [0.5, 0.5], [1.3, 0.8], 0.3, 0.4, 0.2
    Sc = tf.critical_supply(d[0] / a0[0], d[1] / a0[1], beta[1], delta, w, kappa)
    for S, winner in ((0.93 * Sc, 0), (1.07 * Sc, 1)):
        f = lambda t, v: np.concatenate([(o := os2.with_trace(np.maximum(v[:2], 0), v[2], v[3], S, delta, a0, beta, d, F, w, kappa))[0], o[1:]])
        v = solve_ivp(f, (0, 20000), [1.0, 1e-3, 0.5, 0.0], method="LSODA", rtol=1e-9, atol=1e-12).y[:, -1]
        assert v[winner] > 1e3 * max(v[1 - winner], 1e-30)
        ref = tf.simulate(a0, beta, d, F, S, delta, w, kappa, [1.0, 1e-3], 0.5, 0.0, 20000)
        assert v[2] == pytest.approx(ref[1], rel=1e-4) and v[3] == pytest.approx(ref[2], rel=1e-4)


def test_balance_with_a_trace_uses_the_uptake_at_that_trace():
    y = 0.8
    lam, av = os2.shape(0.7, hit=LEAN, uptake=lambda e: np.ones_like(e) * (1 + 0.5 * y), burn=BASE["burn"], noise=0.5, E=1.0)
    assert lam == pytest.approx(os2.balance(0.7, av), abs=2.5e-4) and av["uptake"] == pytest.approx(1.4, rel=1e-12)


# 7 stores that heat as they lose --------------------------------------------------------------------------------------
@pytest.mark.parametrize("C", [2.0, 0.5, -1.0, -3.0])
def test_free_energy_of_a_heat_store_of_either_sign(C):
    Tc, T0, q = 300.0, 450.0, 1.0
    s = solve_ivp(lambda t, y: os2.cool(y[0], q, C, Tc), (0, 40), [T0, 0.0], rtol=1e-11, atol=1e-10)
    T, dF = s.y[0, -1], s.y[1, -1]
    f = lambda T: C * ((T - Tc) - Tc * log(T / Tc))
    assert dF == pytest.approx(f(T) - f(T0), rel=1e-8) and dF < 0
    assert (T < T0) == (C > 0)
    if C > 0:
        assert f(T0) == pytest.approx(d1.exergy_constant_c(C, T0, Tc), rel=1e-12)
    else:  # no floor: the further it goes the lower F lies
        Ts = np.array([450.0, 1e3, 1e4, 1e5])
        assert np.all(np.diff([f(x) for x in Ts]) < 0) and f(1e5) < 100 * f(1e3)
