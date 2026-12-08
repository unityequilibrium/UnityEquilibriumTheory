"""Physics checks for wave SL1 (whole-system ledger of the hole, the hot gas and the stars)."""

import sys
from math import exp
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_system_ledger as sl  # noqa: E402

pytestmark = pytest.mark.physics


def _p(seed, **kw):
    rng = np.random.default_rng(2400 + seed)
    p = sl.Params(t_dep=float(rng.uniform(0.1, 1.0)), s_star=float(rng.uniform(0.01, 0.1)),
                  eps_fast=float(rng.uniform(3e-4, 1e-3)), tau_fast=float(rng.uniform(0.05, 0.2)),
                  eps_slow=float(rng.uniform(5e-4, 2e-3)), tau_slow=float(rng.uniform(5, 30)),
                  e_th=sl.enthalpy_per_c2(float(rng.uniform(1, 8))), spin0=float(rng.uniform(2e-4, 9e-3)),
                  eta=float(rng.uniform(0.05, 0.3)))
    return sl.with_(p, **kw), rng


@pytest.mark.parametrize("seed", range(20))
def test_energy_is_conserved_through_both_phases(seed):
    # identity: stores + radiated - rest energy converted by the hole stay constant (spin may run out midway)
    p, rng = _p(seed)
    fb = seed % 2 == 0
    run, _, _ = sl.run(p, fb, 200.0)
    q0 = sl.conserved(np.array([1.0, 0, 0, p.spin0, 0, 0, 0]), p)
    for t in rng.uniform(0, 200, 5):
        assert sl.conserved(run.sol(float(t)), p) == pytest.approx(q0, rel=1e-7)


@pytest.mark.parametrize("seed", range(20))
def test_spin_paid_feedback_matches_closed_form(seed):
    # derivation: M_h = e^(-s t / t_dep), spin used = e_th (1 - s) / s (1 - M_h)
    p, rng = _p(seed, spin0=1.0)
    run, _, _ = sl.run(p, True, 60.0)
    t = float(rng.uniform(0.1, 50))
    y = run.sol(t)
    mh = exp(-p.s_star * t / p.t_dep)
    assert y[0] == pytest.approx(mh, rel=1e-7)
    assert p.spin0 - y[3] == pytest.approx(sl.spin_cost(p) * (1 - mh), rel=1e-7)


@pytest.mark.parametrize("seed", range(20))
def test_no_feedback_slow_stars_match_closed_form(seed):
    # derivation: S_slow = eps_s (e^(-t/tau_s) - e^(-t/t_dep)) / (t_dep (1/t_dep - 1/tau_s))
    p, rng = _p(seed)
    run, _, _ = sl.run(p, False, 60.0)
    t = float(rng.uniform(0.05, 50))
    a, b = 1 / p.t_dep, 1 / p.tau_slow
    exact = p.eps_slow * a * (exp(-b * t) - exp(-a * t)) / (a - b)
    assert run.sol(t)[2] == pytest.approx(exact, rel=1e-6, abs=1e-14)


@pytest.mark.parametrize("seed", range(20))
def test_accretion_paid_feedback_matches_closed_form(seed):
    # derivation (no spin): the hole eats k = e_th (1 - s) / (eta + e_th) of the cooling rate
    p, rng = _p(seed, spin0=0.0)
    run, _, _ = sl.run(p, True, 60.0)
    t = float(rng.uniform(0.1, 50))
    k = p.e_th * (1 - p.s_star) / (p.eta + p.e_th)
    mh = exp(-(p.s_star + k) * t / p.t_dep)
    y = run.sol(t)
    assert y[0] == pytest.approx(mh, rel=1e-7)
    assert y[4] == pytest.approx(k / (p.s_star + k) * (1 - mh), rel=1e-7)
    assert y[5] == pytest.approx(p.eta * y[4], rel=1e-12)


@pytest.mark.parametrize("seed", range(10))
def test_fast_starburst_limit_of_the_fuel_half_life(seed):
    # known limit through the general path: all gas to stars at once, fast stars burn at once
    p, _ = _p(seed, t_dep=1e-6, tau_fast=1e-6, eps_slow=1.5e-3, eps_fast=5e-4)
    _, th, _ = sl.run(p, False, 100.0)
    assert th == pytest.approx(sl.fuel_half_life_fast_limit(p), rel=1e-4)
