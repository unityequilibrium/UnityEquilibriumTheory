"""Physics tests for wave HK1 (03_lanes/observation/uet_half_kt.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
hk = importlib.import_module("core.03_lanes.observation.uet_half_kt")
sr1 = importlib.import_module("core.03_lanes.observation.uet_seed_rule_bounds")
RNG = np.random.default_rng(83)
PTS = [(int(RNG.integers(4, 12)), float(10 ** RNG.uniform(-2, 3)), float(RNG.uniform(0.5, 5.0)),
        float(RNG.uniform(1.0, 20.0))) for _ in range(20)]


@pytest.mark.parametrize("d", [4, 5, 6, 7, 10])
def test_smarr_relation_symbolic(d):
    """Identity from the Tangherlini metric: M = (D-2)/(D-3) T S."""
    expr = hk.smarr_ratio().subs(hk.D, d)
    assert sp.simplify(expr - sp.Rational(d - 2, d - 3)) == 0


@pytest.mark.parametrize("d,m,g,om", PTS)
def test_first_law_and_smarr_at_random_points(d, m, g, om):
    """dM = T dS (first law) and M / (T S) = (D-2)/(D-3), numerically at random D, M, G, Omega."""
    subs = {hk.D: d, hk.G: g, hk.OMEGA: om}
    T = sp.lambdify(hk.M, hk.temperature().subs(subs))
    S = sp.lambdify(hk.M, hk.entropy().subs(subs))
    h = 1e-6 * m
    dS = (S(m + h) - S(m - h)) / (2 * h)
    assert T(m) * dS == pytest.approx(1.0, rel=1e-7)
    assert m / (T(m) * S(m)) == pytest.approx((d - 2) / (d - 3), rel=1e-12)


@pytest.mark.parametrize("d,m,g,om", PTS)
def test_energy_per_planck_area_slot(d, m, g, om):
    """eta_D = M / (N T) with N = A / G = 4 S; 1/2 only at D = 4."""
    subs = {hk.D: d, hk.G: g, hk.OMEGA: om, hk.M: m}
    t, s = float(hk.temperature().subs(subs)), float(hk.entropy().subs(subs))
    assert m / (4 * s * t) == pytest.approx(hk.eta_d(d), rel=1e-12)
    assert (hk.eta_d(d) == 0.5) is (d == 4)


def test_large_dimension_limit():
    assert hk.eta_d(1e8) == pytest.approx(0.25, rel=1e-7)


@pytest.mark.parametrize("x", [float(10 ** RNG.uniform(-4, -2)) for _ in range(5)])
def test_oscillator_classical_limit(x):
    """Known limit: hbar w << k T gives k T per oscillator (two quadratic degrees of freedom of 1/2 k T)."""
    assert hk.oscillator_energy(x) == pytest.approx(1.0 - x / 2, rel=1e-6)


def test_horizon_frequency_oscillator_is_excluded():
    lo, hi = sr1.mu_range(stiff=True)
    mu = hk.mu_from_eta(hk.oscillator_energy(2 * math.pi))
    assert mu == pytest.approx(42.53, rel=1e-3)
    assert not (lo <= mu <= hi)


@pytest.mark.parametrize("r1,r2", [(1.0, math.e), (2.0, 50.0), (1e-3, 1e3)])
def test_crossing_mode_count_is_padmanabhan_two_over_three_pi(r1, r2):
    """Second route to SC1's I_c definition: phase-space integration gives (2 / 3 pi) ln(r2 / r1)."""
    assert hk.crossing_modes(r1, r2) == pytest.approx(2 / (3 * math.pi) * math.log(r2 / r1), rel=1e-10)


def test_phase_space_states_of_planck_sphere_are_excluded():
    lo, hi = sr1.mu_range(stiff=True)
    assert hk.planck_sphere_states() == pytest.approx(2 / (9 * math.pi), rel=1e-14)
    for pol in (1, 2):
        mu = hk.planck_sphere_states(pol) / (4 * math.pi)
        assert mu < lo
