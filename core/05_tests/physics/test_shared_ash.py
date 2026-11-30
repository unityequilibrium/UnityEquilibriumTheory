"""Physics tests for wave LT1 (03_lanes/persistence/uet_shared_ash.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics
PATH = Path(__file__).resolve().parents[2] / "03_lanes/persistence/uet_shared_ash.py"
SPEC = importlib.util.spec_from_file_location("uet_shared_ash", PATH)
lt = sys.modules.setdefault("uet_shared_ash", importlib.util.module_from_spec(SPEC))
SPEC.loader.exec_module(lt)
RNG = np.random.default_rng(220)
ONE = [tuple(p) for p in RNG.uniform([0.3, 0.6, 0.5], [1.5, 2.0, 2.0], size=(20, 3))]  # burn, ash, capacity
TWO = [tuple(p) for p in RNG.uniform([0.3, 0.6, 0.7, 0.7, 0.5, 1.1], [0.8, 1.2, 1.5, 1.5, 2.0, 3.0], size=(20, 6))]


def run_single(burn, ash, capacity, r_extra=0.0, t_end=6.0, n0=1.0, leak=0.0):
    rate = lt.population_rate(burn, ash)
    ceiling, scale = 20 * rate, 0.02 * burn
    c = 200 * capacity  # fast pool
    y0 = [n0, lt.store_at(rate, ceiling, scale), burn / c]
    y0[2] += r_extra
    return solve_ivp(lt.single_store_rhs, (0, t_end / rate), y0, method="LSODA", rtol=1e-10, atol=1e-13, dense_output=True,
                     args=(burn, ash, c, ceiling, scale, leak)), rate


# 1 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("burn,ash,capacity", ONE)
def test_one_type_decays_at_burn_over_ash(burn, ash, capacity):
    sol, rate = run_single(burn, ash, capacity)
    t = np.linspace(0, 4 / rate, 50)
    n = sol.sol(t)[0]
    assert np.polyfit(t, np.log(n), 1)[0] == pytest.approx(-rate, rel=2e-3)


@pytest.mark.parametrize("burn,ash,capacity", ONE)
def test_stock_is_lost_only_by_burning(burn, ash, capacity):
    sol, rate = run_single(burn, ash, capacity, r_extra=0.3 * ash)
    t = np.linspace(0, 3 / rate, 20001)
    n, e, r = sol.sol(t)
    stock = ash * n + r + e * n  # ash in the living, pool, and stores held by the living
    # a dying structure takes its store with it: count that loss too
    g = lt.death_rate(e, 20 * rate, 0.02 * burn)
    loss = np.concatenate([[0], np.cumsum(0.5 * ((burn + e * g) * n)[1:] * np.diff(t) + 0.5 * ((burn + e * g) * n)[:-1] * np.diff(t))])
    assert np.max(np.abs(stock[0] - stock - loss)) < 2e-4 * stock[0]


def test_sharing_turns_a_step_into_an_exponential_with_the_same_time():
    burn, ash = 0.7, 1.4
    assert lt.isolated_lifetime(ash, burn) == pytest.approx(1 / lt.population_rate(burn, ash))


def test_recycling_is_lost_when_the_population_is_too_sparse():
    burn, ash, capacity = 0.5, 1.0, 1.0
    dense, rate = run_single(burn, ash, capacity, leak=0.2, n0=10.0, t_end=1.0)
    sparse, _ = run_single(burn, ash, capacity, leak=200.0, n0=1e-3, t_end=1.0)
    slope = lambda s: -np.log(s.sol(0.9 / rate)[0] / s.sol(0.5 / rate)[0]) / (0.4 / rate)  # noqa: E731
    assert slope(dense) == pytest.approx(rate, rel=0.02)
    assert slope(sparse) > 3 * rate


# 2 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("x", [0.2, 0.43, 1.0])
def test_added_ash_halts_death_for_the_published_lag(x):
    burn, ash, capacity = 0.5, 1.1, 1.0
    sol, rate = run_single(burn, ash, capacity, r_extra=x * ash)
    late = np.linspace(3 / rate + x / rate, 4 / rate + x / rate, 20)
    n = sol.sol(late)[0]
    shift = np.mean(late + np.log(n) / rate)  # N = exp(-rate (t - T)) at late times
    # cells at their steady store first fill a little more store, so the shift is the lag up to the stored amount
    assert shift == pytest.approx(lt.lag_from_ash(x, 1.0, burn, ash), rel=0.05)
    mid = 0.5 * lt.lag_from_ash(x, 1.0, burn, ash)
    assert sol.sol(mid)[0] > 0.97  # death is halted


def test_birth_closure_has_the_same_decay_but_grows_on_added_ash():
    a, store, tau, y = 400.0, 1.0, 1.0, 0.6
    r0 = y / (a * tau)
    base = solve_ivp(lt.birth_rhs, (0, 5), [1.0, r0], args=(a, store, tau, y, 0.0), method="LSODA", rtol=1e-10, atol=1e-14,
                     dense_output=True)
    slope = -np.log(base.sol(4.0)[0] / base.sol(2.0)[0]) / 2.0
    assert slope == pytest.approx((1 - y) / tau, rel=2e-3)
    fed = solve_ivp(lt.birth_rhs, (0, 5), [1.0, r0 + 0.5 * store], args=(a, store, tau, y, 0.0), method="LSODA", rtol=1e-10,
                    atol=1e-14, dense_output=True)
    peak = np.max(fed.sol(np.linspace(0, 0.5, 400))[0])
    assert peak > 1.4  # numbers rise by almost the added half store: no halt


def test_birth_closure_obeys_the_same_stock_law():
    a, store, tau, y = 300.0, 1.3, 0.8, 0.4
    burn = (1 - y) * store / tau
    assert (1 - y) / tau == pytest.approx(lt.population_rate(burn, store))


# 3 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("p1,p2,f1,f2,c1,x", TWO)
def test_two_types_follow_the_loser_formula(p1, p2, f1, f2, c1, x):
    burn, ash, cap = (p1, p2), (f1, f2), (c1, 1.0)
    if p1 / c1 >= 0.95 * p2:  # keep type 1 the lower R*
        c1 = p1 / (0.7 * p2)
        cap = (c1, 1.0)
    g0 = np.array(burn) / np.array(ash)
    ceiling, scale = 1e4 * g0.max(), 1e-3
    t, n, e, g = lt.simulate_store([x, 1.0], burn, ash, cap, ceiling, scale, 0.08 / g0.max())
    for j in (len(t) // 2, -1):
        predicted = lt.loser_rate(n[:, j], g[0, j], burn, ash, cap)
        assert g[1, j] == pytest.approx(predicted, rel=0.02)  # store of the loser is quasi-steady
    assert g[0, -1] < 0.2 * g0[0] and g[1, -1] > g0[1]


def test_loser_formula_converges_as_the_store_becomes_small():
    burn, ash, cap = (0.5, 1.0), (1.0, 1.0), (1.0, 1.0)
    errors = []
    for scale in (2e-3, 1e-3, 5e-4, 2.5e-4):
        t, n, e, g = lt.simulate_store([1.5, 1.0], burn, ash, cap, 1e4, scale, 0.15)
        errors.append(abs(g[1, -1] / lt.loser_rate(n[:, -1], g[0, -1], burn, ash, cap) - 1))
    orders = np.log2(np.array(errors[:-1]) / np.array(errors[1:]))
    assert errors[-1] < 5e-3 and np.all(orders > 0.8)


@pytest.mark.parametrize("ratio", [0.1, 1.0, 10.0])
@pytest.mark.parametrize("capacity_ratio", [0.7, 1.0, 1.8])
def test_prediction_a_is_the_limit_of_the_simulation(ratio, capacity_ratio):
    burn = (0.4 * capacity_ratio, 1.0)
    ash, cap = (1.0, 1.0), (capacity_ratio, 1.0)
    t, n, e, g = lt.simulate_store([ratio, 1.0], burn, ash, cap, 1e5, 2e-5, 0.02 / (1 + ratio))
    expected = lt.prediction_a(n[0, -1] / n[1, -1], capacity_ratio)
    assert g[1, -1] / 1.0 == pytest.approx(expected, rel=0.03)
    assert g[0, -1] < 0.02 * burn[0]


@pytest.mark.parametrize("x", [0.1, 0.5, 2.0])
def test_loser_follows_the_finite_time_trajectory(x):
    burn, ash, cap = (0.3, 1.0), (1.0, 1.0), (0.8, 1.0)
    end = 0.6 * lt.loser_extinction_time(x, 1.0, 1.0, 0.8)
    t, n, e, g = lt.simulate_store([x, 1.0], burn, ash, cap, 1e6, 5e-5, end)
    expected = lt.loser_trajectory(t, x, 1.0, 1.0, 0.8)
    assert np.max(np.abs(n[1] - expected)) < 5e-3
    assert n[0, -1] / n[0, 0] > 0.995
    assert lt.loser_trajectory(end / 0.6, x, 1.0, 1.0, 0.8) == pytest.approx(0.0, abs=1e-12)
    assert end / 0.6 < np.log(1e3)  # far sooner than an exponential reaches a thousandth


def test_equal_thresholds_change_nothing():
    burn, ash, cap = (0.6, 1.2), (1.0, 1.5), (1.0, 2.0)  # R_1 = R_2
    t, n, e, g = lt.simulate_store([2.0, 1.0], burn, ash, cap, 200.0, 0.02, 1.0)
    assert g[0] == pytest.approx(0.6, rel=1e-7) and g[1] == pytest.approx(0.8, rel=1e-7)


def test_the_ceiling_cuts_prediction_a():
    burn, ash, cap = (0.4, 1.0), (1.0, 1.0), (1.0, 1.0)
    t, n, e, g = lt.simulate_store([100.0, 1.0], burn, ash, cap, 5.0, 0.02, 0.5, e0=None)
    assert np.max(g[1][np.asarray(e[1]) > 0]) <= 5.0 + 1e-9  # no more than gamma(0) while a store is left
    assert lt.prediction_a(100.0, 1.0) > 5.0


# 4 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("a1,y1,y2,s1", [tuple(p) for p in RNG.uniform([1.2, 0.2, 0.2, 0.5], [3.0, 0.8, 0.8, 2.0], size=(20, 4))])
def test_birth_closure_saturates(a1, y1, y2, s1):
    a, store, tau, y = (a1, 1.0), (s1, 1.0), (1.0, 1.0), (y1, y2)
    ratios = np.logspace(-4, 6, 60)
    loser = np.array([lt.birth_death_rates([x, 1.0], a, store, tau, y)[1] for x in ratios])
    alone = (1 - y2) / tau[1]
    limit = lt.prediction_b_limit(a, tau, y)
    assert loser[0] == pytest.approx(alone, abs=1e-3)
    assert loser[-1] == pytest.approx(limit, abs=1e-5)
    assert np.all(loser <= max(alone, limit) + 1e-12) and np.all(loser >= min(alone, limit) - 1e-12)
    assert loser.max() <= 1 / tau[1]


def test_the_three_predictions_differ_by_more_than_a_factor_of_three_at_ratio_ten():
    a = lt.prediction_a(10.0, 1.0)
    b = lt.birth_death_rates([10.0, 1.0], (1.5, 1.0), (1.0, 1.0), (1.0, 1.0), (0.5, 0.5))[1] / 0.5
    assert a / 1.0 > 3 and a / b > 3
