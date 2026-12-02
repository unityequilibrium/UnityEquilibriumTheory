"""Physics tests for wave SC1 (03_lanes/persistence/uet_store_closure.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import log
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


sc = load("persistence/uet_store_closure.py")
RNG = np.random.default_rng(5)


# 1 threshold
@pytest.mark.parametrize("diff", [0.03, 0.3, 3.0])
@pytest.mark.parametrize("store", [0.5, 1.0, 4.0])
def test_steady_population_needs_zero_net_uptake_for_any_store_and_noise(diff, store):
    scale = diff / store**2
    assert abs(sc.growth_rate_noise(0.0, diff, store, 200)) < 1e-7 * scale
    v = 0.2 * diff / store
    assert sc.growth_rate_noise(v, diff, store, 200) > 1e-3 * scale
    assert sc.growth_rate_noise(-v, diff, store, 200) < -1e-3 * scale


def test_growth_rate_converges_and_meets_the_deterministic_limit():
    r = [sc.growth_rate_noise(0.7, 0.2, 1.0, n) for n in (100, 200, 400)]
    assert abs(r[2] - r[1]) < 0.3 * abs(r[1] - r[0])
    assert sc.growth_rate_noise(1.0, 1e-3, 1.0, 1200) == pytest.approx(2 * sc.LN2, rel=1e-2)


def test_total_store_identity_with_unequal_division_and_random_uptake():
    # individuals: random uptake packets, unequal division; births and deaths do not change the summed drift
    rng = np.random.default_rng(1)
    v, e = -0.002, list(rng.uniform(0.5, 1.0, 4000))
    total0, expect = sum(e), 0.0
    e = np.array(e)
    for _ in range(300):
        step = v + 0.02 * rng.standard_normal(len(e))
        new = e + step
        lost = np.minimum(new, 0)  # only what a dying structure overdraws
        expect += step.sum() - lost.sum()
        e = new[new > 0]
        big = e >= 1.0
        frac = rng.uniform(0.3, 0.7, int(big.sum()))
        e = np.concatenate([e[~big], e[big] * frac, e[big] * (1 - frac)])
    assert e.sum() - total0 == pytest.approx(expect, rel=1e-9)


@pytest.mark.parametrize("a,f,p", [tuple(x) for x in RNG.uniform([0.2, 0.5, 0.1], [2, 4, 2], size=(20, 3))])
def test_registered_threshold_is_the_same_energy_statement(a, f, p):
    reg = load("persistence/uet_persistence_selection.py")
    tau = reg.lifetime(f, p)
    assert 1 / (a * tau) == pytest.approx(sc.threshold(p, a * f), rel=1e-12)


# 2 loss from outside
@pytest.mark.parametrize("store,mu,v", [tuple(x) for x in RNG.uniform([0.5, 0.1, 0], [3, 2, 1], size=(5, 3))])
def test_mean_store_and_price_of_loss(store, mu, v):
    mean = quad(lambda x: x * float(sc.steady_density(x, store)), store / 2, store, epsrel=1e-11)[0]
    assert quad(lambda x: float(sc.steady_density(x, store)), store / 2, store)[0] == pytest.approx(1, rel=1e-10)
    assert sc.mean_store(store) == pytest.approx(mean, rel=1e-9)
    drift = mu * sc.mean_store(store)  # c R* - P from the threshold
    diff = 2e-3 * store * drift
    assert sc.growth_rate_noise(drift, diff, store, 800) == pytest.approx(mu, rel=2e-2)
    assert sc.threshold(1.0, 2.0, mu, sc.mean_store(store)) == pytest.approx((1 + drift) / 2)


# 3 starvation
@pytest.mark.parametrize("pt", [0.1, 0.5, 0.6, 0.8, 0.95, 1.2])
def test_survivors_of_starvation(pt):
    store, burn = 2.0, 0.7
    t = pt * store / burn
    lo = min(max(burn * t, store / 2), store)
    want = quad(lambda x: float(sc.steady_density(x, store)), lo, store, epsrel=1e-11)[0]
    assert sc.survival(t, burn, store) == pytest.approx(want, rel=1e-8, abs=1e-12)


def test_registered_model_loses_structures_from_the_start():
    t = 0.45  # before half of the full life
    assert sc.survival(t, 1.0, 1.0) == 1.0
    sol = solve_ivp(lambda s, y: -y, (0, t), [1.0], rtol=1e-10)  # dn/dt = (a R - P/F) n at R = 0, P = F = 1
    assert sc.survival_registered(t, 1.0, 1.0) == pytest.approx(float(sol.y[0, -1]), rel=1e-6)
    assert sc.survival_registered(t, 1.0, 1.0) < 0.65


# 4 feast and famine
@pytest.mark.parametrize("store", [2.0, 3.0, 5.0])
@pytest.mark.parametrize("gain", [1.1, 2.0, 4.0])
def test_no_deaths_and_average_growth_when_the_store_outlasts_two_gaps(store, gain):
    rng = np.random.default_rng(4)
    g, deaths = sc.cycle_no_death(store * (1 + 1e-9), 1.0, gain, 4000, 400, rng)
    assert deaths == 0
    assert g == pytest.approx(2 * log(2) * (gain - 1) / store, rel=0.02)


def test_deaths_begin_below_two_gaps_and_are_total_below_one():
    rng = np.random.default_rng(4)
    assert sc.cycle_no_death(1.9, 1.0, 2.7, 4000, 50, rng)[1] > 0
    assert sc.cycle_no_death(0.99, 1.0, 5.0, 4000, 50, rng)[0] == -np.inf
    assert sc.cycle_growth(0.9, 1.0, 5.0, 0.1) < -2.0  # only what noise and ordering let through
    dead = sc.cycle_growth(0.9, 1.0, 5.0, 0.1)
    assert dead == -np.inf or dead < sc.cycle_growth(1.5, 1.0, 5.0, 0.1)


@pytest.mark.parametrize("surplus,lo,hi", [(0.5, 1.9, 2.6), (2.0, 1.2, 1.8), (8.0, 1.0, 1.25)])
@pytest.mark.parametrize("sigma", [0.1, 0.3, 0.6])
def test_best_store_is_one_to_two_and_a_half_gaps(surplus, lo, hi, sigma):
    grid = np.arange(1.1, 3.3, 0.1)
    g = [sc.cycle_growth(x, 1.0, 1 + surplus, sigma, 160) for x in grid]
    best = grid[int(np.argmax(g))]
    assert lo <= best <= hi
    assert g[-1] < max(g)


def test_cycle_growth_converges_to_the_no_death_value():
    want = 2 * log(2) * 0.5 / 3.0
    err = [abs(sc.cycle_growth(3.0, 1.0, 1.5, 0.05, n) - want) for n in (120, 240, 480)]
    assert err[-1] < 0.02 * want
