"""Physics tests for wave HS1 (03_lanes/persistence/uet_house_store.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import minimize_scalar

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


hs = load("persistence/uet_house_store.py")
RNG = np.random.default_rng(41)


# 1 no surplus -------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("F,P,c,b", [tuple(x) for x in np.exp(RNG.uniform(-1.5, 1.5, size=(20, 4)))])
def test_no_surplus_total_is_the_drain_integral_and_never_turns_down(F, P, c, b):
    life = F / (P + c)
    direct = quad(lambda t: c * np.exp(-b * t), 0, life, epsabs=0, epsrel=1e-12)[0]
    assert hs.take_no_surplus(F, P, c, b) == pytest.approx(direct, rel=1e-10)
    assert hs.take_no_surplus(F, P, c) == pytest.approx(F * c / (P + c), rel=1e-12)
    assert hs.take_no_surplus(F, P, 1.01 * c, b) > hs.take_no_surplus(F, P, c, b)
    assert hs.take_no_surplus(F, P, c, b) < hs.take_no_surplus(F, P, c) < F


@pytest.mark.parametrize("P,a", [(0.3, 0.2), (1.0, 0.5), (2.5, 0.8), (7.0, 0.35)])
def test_concave_use_has_a_best_draw_set_by_the_burn_of_the_house(P, a):
    r = minimize_scalar(lambda l: -np.exp(a * l) / (P + np.exp(l)), bounds=(-9, 9), method="bounded", options={"xatol": 1e-11})
    assert np.exp(r.x) == pytest.approx(hs.best_draw_concave(P, a), rel=1e-5)


# 2 any house life: the half comes from the risk at birth -----------------------------------------------------
def lives():
    exp1 = lambda T: -np.expm1(-T)                                                     # hazard 1
    gam2 = lambda T: 1 - (1 + T) * np.exp(-2 * T)                                      # gamma, shape 2: hazard 0 at birth
    hyper = lambda T: 0.3 * -np.expm1(-4 * T) / 4 + 0.7 * -np.expm1(-0.5 * T) / 0.5    # mixture: hazard 0.3*4 + 0.7*0.5 at birth
    unif = lambda T: T - T**2 / 4 if T < 2 else 1.0                                    # uniform on (0, 2): hazard 1/2 at birth
    return [(exp1, 1.0), (gam2, 0.0), (hyper, 1.55), (unif, 0.5)]


@pytest.mark.parametrize("mean_min,h0", lives())
@pytest.mark.parametrize("F,g", [(1.0, 0.1), (1.0, 0.45), (2.0, 1.3), (0.7, 3.0)])
def test_first_order_in_the_emptying_time(mean_min, h0, F, g):
    T = 1e-5
    slope = (hs.take_fixed(F, g, T, mean_min) - F) / T
    assert slope == pytest.approx(g - h0 * F / 2, abs=2e-4)


@pytest.mark.parametrize("mean_min,h0", [x for x in lives() if x[1] > 0])
@pytest.mark.parametrize("ratio,beaten", [(0.45, False), (0.55, True)])
def test_half_of_the_risk_at_birth_decides(mean_min, h0, ratio, beaten):
    F, g = 1.0, ratio * h0
    assert bool(hs.take_fixed(F, g, 1e-3, mean_min) > F) is beaten


def test_no_risk_at_birth_means_a_slower_draw_always_wins():
    gam2 = lives()[1][0]
    for g in (1e-3, 1e-2, 0.1):
        assert max(hs.take_fixed(1.0, g, T, gam2) for T in np.geomspace(1e-4, 5, 400)) > 1.0


# 3 constant hazard --------------------------------------------------------------------------------------------
@pytest.mark.parametrize("F,g,b,T", [tuple(x) for x in np.exp(RNG.uniform(-1.2, 1.2, size=(20, 4)))])
def test_scaled_form(F, g, b, T):
    y = hs.take_fixed(F, g, T, lambda t: -np.expm1(-b * t) / b)
    assert y / F == pytest.approx(hs.take_scaled(b * T, g / (b * F)), rel=1e-12)


@pytest.mark.parametrize("gam", [0.51, 0.55, 0.7, 1.0, 2.0, 5.0, 20.0, 300.0])
def test_best_draw_against_direct_maximisation(gam):
    r = minimize_scalar(lambda l: -hs.take_scaled(np.exp(l), gam), bounds=(-8, 4), method="bounded", options={"xatol": 1e-12})
    u = hs.rest_point(1, gam)
    assert u == pytest.approx(np.exp(r.x), rel=1e-3)
    assert np.exp(u) == pytest.approx(1 + u + gam * u**2, rel=1e-9)
    assert hs.take_scaled(u, gam) > 1.0


@pytest.mark.parametrize("gam", [0.05, 0.3, 0.5])
def test_below_half_everything_at_once(gam):
    assert hs.rest_point(1, gam) == 0.0
    assert max(hs.take_scaled(u, gam) for u in np.geomspace(1e-4, 40, 2000)) < 1.0


def test_limits_of_the_best_draw():
    eps = 1e-4
    assert hs.rest_point(1, 0.5 + eps) == pytest.approx(6 * eps, rel=1e-3)      # (e^u - 1 - u)/u^2 = 1/2 + u/6 + ...
    assert hs.rest_point(1, 0.5 + 1e-5) == pytest.approx(6e-5, rel=1e-3)
    u = hs.rest_point(1, 1e6)
    assert u == pytest.approx(np.log(1e6 * u**2 + u + 1), rel=1e-12) and (1 + 1 / (1e6 * u)) == pytest.approx(1, abs=1e-6)
    us = [hs.rest_point(1, g) for g in (0.6, 1, 3, 10)]
    assert all(x < y for x, y in zip(us, us[1:]))                                # riskier or poorer house (smaller gam): eat faster


def test_simulated_houses_agree():
    F, g, b = 1.3, 2.1, 0.8
    rng = np.random.default_rng(5)
    for u in (0.4, hs.rest_point(1, g / (b * F)), 5.0):
        c, D = g + b * F / u, rng.exponential(1 / b, 400000)
        got = c * np.minimum(D, F / (c - g))
        assert got.mean() / F == pytest.approx(hs.take_scaled(u, g / (b * F)), abs=5 * got.std() / F / np.sqrt(D.size))


# 4 rivals -----------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("n,value", [(1, 0.5), (2, 2.388), (3, 3.962), (5, 7.069)])
def test_thresholds(n, value):
    g0, u0 = hs.threshold(n)
    assert g0 == pytest.approx(value, abs=2e-3)
    grid = np.geomspace(1e-3, 30, 200001)
    assert g0 == pytest.approx(((n * np.expm1(grid) - grid) / grid**2).min(), abs=2e-4)
    assert hs.rest_point(n, 0.99 * g0) == 0.0 and hs.rest_point(n, 1.01 * g0) > u0


def test_threshold_per_rival_tends_to_a_constant():
    u = np.linspace(0.5, 4, 2000001)
    limit = (np.expm1(u) / u**2).min()
    per = [hs.threshold(n)[0] / n for n in (2, 5, 20, 200, 20000)]
    assert all(x < y < limit for x, y in zip(per, per[1:])) and per[-1] == pytest.approx(limit, rel=1e-4)


@pytest.mark.parametrize("n,gam", [(2, 2.6), (2, 10.0), (3, 4.3), (3, 20.0), (5, 8.0), (5, 60.0)])
def test_nobody_gains_by_changing_alone(n, gam):
    """Payoff of one deviant draw (F = b = 1) against n - 1 residents, all draws up to the whole store at once."""
    u = hs.rest_point(n, gam)
    c0 = (gam + 1 / u) / n
    c = np.concatenate([np.linspace(1e-4 * c0, 3 * c0, 300001), np.geomspace(3 * c0, 1e6 * c0, 100001)])
    d = c + (n - 1) * c0 - gam
    with np.errstate(all="ignore"):
        y = np.where(d > 0, c * -np.expm1(-1 / d), c)
    assert c[y.argmax()] == pytest.approx(c0, rel=2e-3)
    assert y.max() == pytest.approx(hs.take_scaled(u, gam) / n, rel=1e-6)
    assert hs.take_scaled(u, gam) < hs.take_scaled(hs.rest_point(1, gam), gam)           # rivals together take less than one owner


@pytest.mark.parametrize("n,gam", [(2, 2.6), (3, 6.0), (5, 30.0)])
def test_two_points_and_only_the_slow_one_holds(n, gam):
    slow, fast = hs.rest_point(n, gam), hs.fast_point(n, gam)
    assert fast < hs.threshold(n)[1] < slow
    gain = lambda c, all_c: c * -np.expm1(-1 / (c + (n - 1) * all_c - gam))
    for u in (slow, fast):
        c0 = (gam + 1 / u) / n
        assert gain(c0, c0) >= max(gain(0.97 * c0, c0) if n * c0 * 0.97 > gam else 0.0, gain(1.03 * c0, c0))  # nobody gains alone
    for u, holds in ((slow, True), (fast, False)):
        for shift in (0.97, 1.03):                                                       # all move a little: which way is one pulled?
            c = (gam + 1 / (u * shift)) / n
            d = (gain(c * (1 + 1e-6), c) - gain(c * (1 - 1e-6), c)) / (2e-6 * c)
            assert np.sign(d) == np.sign(hs.pull(u * shift, n, gam))
            assert bool((d > 0) == (shift > 1)) is holds                                 # larger u is a slower draw
    assert hs.take_scaled(slow, gam) > hs.take_scaled(fast, gam) > 1.0


# 5 ceiling ----------------------------------------------------------------------------------------------------
def test_no_rule_passes_the_ceiling_on_any_path():
    rng = np.random.default_rng(9)
    for _ in range(60):
        F, g, life, k1, k2, k3 = np.exp(rng.uniform(-1, 1, 6))
        rule = lambda t, e: k1 * (1 + np.sin(5 * k2 * t)) + k3 * e
        assert hs.take_path(rule, F, g, life, 1e-3) <= F + g * life + 1e-9


def test_grabbing_takes_the_store_and_no_more():
    assert hs.take_path(lambda t, e: 1e9, 1.3, 0.7, 5.0, 1e-4) == pytest.approx(1.3 + 0.7e-4, rel=1e-12)


def test_watching_occupant_reaches_the_ceiling():
    F, g, b = 1.0, 1.4, 0.7
    for cut, gap in ((0.1, 0.1), (0.01, 0.01)):
        rule = lambda t, e: g + (200.0 if e > cut * F else 0.0)
        got = hs.take_path(rule, F, g, 6.0, 1e-5 if cut < 0.05 else 1e-4)
        assert got == pytest.approx(F * (1 - cut) + g * 6.0, abs=0.005)
    assert hs.ceiling(F, g, b) == pytest.approx(F * (1 + g / (b * F)), rel=1e-12)
    for gam in (0.2, 0.6, 2.0, 9.0):
        u = hs.rest_point(1, gam)
        assert (hs.take_scaled(u, gam) if u else 1.0) < 1 + gam


# 6 old information --------------------------------------------------------------------------------------------
@pytest.mark.parametrize("tau", [0.01, 0.05, 0.2])
def test_book_keeping_removes_the_delay_when_nothing_is_random(tau):
    args = dict(store=1.0, surplus=0.6137, top=4.0191, barrier=0.403711, t_end=2.0, dt=1e-3)
    now = hs.delayed_run(tau=0.0, correct=True, **args)
    late = hs.delayed_run(tau=tau, correct=True, **args)
    assert np.allclose(late[1], late[0], atol=1e-10) and np.allclose(late[0], now[0], atol=1e-10)


@pytest.mark.parametrize("F,g,M,a,tau", [(2.0, 0.5, 4.0, 1.0, 0.1), (1.5, 1.0, 3.0, 0.6, 0.2), (3.0, 0.2, 9.0, 1.2, 0.05), (2.0, 0.0, 2.0, 0.9, 0.3)])
def test_naive_overshoot_is_rate_times_age_of_the_information(F, g, M, a, tau):
    low = {}
    for dt in (2e-3, 1e-3, 5e-4):
        e = hs.delayed_run(F, g, M, a, tau, 2.5 * (F - a) / (M - g) + 3 * tau, dt, False)[0]
        i = int(np.argmin(e[: int((1.02 * (F - a) / (M - g) + 1.2 * tau) / dt)]))
        low[dt] = e[i]
    expect = hs.naive_lowest(F, g, M, a, tau)
    for dt, e_low in low.items():
        assert abs(e_low - expect) <= 1.01 * (M - g) * dt + 1e-12                         # within one step, at every step size


@pytest.mark.parametrize("a,dies", [(0.30, True), (0.40, False)])
def test_naive_occupant_kills_the_house_when_the_overshoot_exceeds_what_it_keeps(a, dies):
    e = hs.delayed_run(1.0, 0.5, 4.0, a, 0.1, 1.5, 5e-4, False)[0]             # overshoot (4 - 0.5) * 0.1 = 0.35
    assert bool(e.min() == 0.0) is dies
    assert hs.delayed_run(1.0, 0.5, 4.0, a, 0.1, 1.5, 5e-4, True)[0].min() > 0.9 * a


@pytest.mark.parametrize("s,tau", [(0.1, 0.1), (0.3, 0.05), (0.2, 0.3)])
def test_variance_of_the_estimate_is_what_book_keeping_cannot_remove(s, tau):
    rng, dt, miss = np.random.default_rng(3), 2e-3, []
    for _ in range(1500):
        kick = s * np.sqrt(dt) * rng.standard_normal(int(round(0.5 / dt)))
        e, used, _ = hs.delayed_run(50.0, 1.0, 3.0, 49.9, tau, 0.5, dt, True, kick)
        miss.append(e[-1] - used[-1])
    miss = np.array(miss)
    assert abs(miss.mean()) < 4 * s * np.sqrt(tau / len(miss))
    assert miss.var() == pytest.approx(s**2 * tau, rel=5 * np.sqrt(2 / len(miss)))


# 7 noise without delay: de Finetti ----------------------------------------------------------------------------
@pytest.mark.parametrize("g,s,b", [tuple(x) for x in np.exp(RNG.uniform([-0.7, -1.5, -0.7], [0.7, 0.3, 0.7], size=(20, 3)))])
def test_barrier_value_solves_the_equation_and_the_barrier_is_best(g, s, b):
    a = hs.best_barrier(g, s, b)
    v = lambda x: hs.barrier_value(x, a, g, s, b)
    x, h = 0.6 * a, 1e-3 * a
    assert 0.5 * s**2 * (v(x + h) - 2 * v(x) + v(x - h)) / h**2 + g * (v(x + h) - v(x - h)) / (2 * h) == pytest.approx(b * v(x), rel=1e-3)
    assert v(0.0) == pytest.approx(0.0, abs=1e-12)
    assert (v(a) - v(a - h)) / h == pytest.approx(1.0, rel=2e-3)
    assert hs.barrier_value(x, a, g, s, b) > max(hs.barrier_value(x, k * a, g, s, b) for k in (0.8, 0.9, 1.1, 1.3))


def test_noise_to_zero_gives_the_ceiling_and_fixed_draw_the_no_noise_form():
    F, g, b = 0.5, 1.0, 1.0
    vals = [hs.barrier_value(F, hs.best_barrier(g, s, b), g, s, b) for s in (0.4, 0.2, 0.1, 0.05, 0.02)]
    assert all(x < y < hs.ceiling(F, g, b) for x, y in zip(vals, vals[1:])) and vals[-1] > 0.99 * hs.ceiling(F, g, b)
    u = 1.7
    assert hs.fixed_draw_noise(F, g + b * F / u, g, 1e-2, b) == pytest.approx(F * hs.take_scaled(u, g / (b * F)), rel=1e-3)


@pytest.mark.parametrize("s", [0.2, 0.4, 0.8])
def test_watching_beats_every_fixed_draw_under_noise(s):
    best = max(hs.fixed_draw_noise(0.5, c, 1.0, s, 1.0) for c in np.geomspace(0.05, 500, 4000))
    assert hs.barrier_value(0.5, hs.best_barrier(1.0, s, 1.0), 1.0, s, 1.0) > max(best, 0.5)


def test_barrier_value_by_simulation():
    g, s, b, F = 1.0, 0.4, 1.0, 0.5
    a, dt, n, N = hs.best_barrier(g, s, b), 1e-3, 6000, 4000
    rng = np.random.default_rng(12)
    e, pay, alive, shift = np.full(N, min(F, a)), np.full(N, max(F - a, 0.0)), np.ones(N, bool), 0.5826 * s * np.sqrt(dt)
    for i in range(n):
        e = e + (g * dt + s * np.sqrt(dt) * rng.standard_normal(N)) * alive
        over = np.maximum(e - (a - shift), 0.0) * alive
        pay += over * np.exp(-b * i * dt)
        e -= over
        alive &= e > shift
    assert pay.mean() == pytest.approx(hs.barrier_value(F, a, g, s, b), abs=5 * pay.std() / np.sqrt(N) + 0.01)
