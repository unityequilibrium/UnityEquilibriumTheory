"""Physics tests for wave HE1 (03_lanes/observation/uet_slot_one_planck.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
he = importlib.import_module("core.03_lanes.observation.uet_slot_one_planck")
RNG = np.random.default_rng(71)
PTS = [(float(RNG.uniform(0.1, 3.0)), float(RNG.uniform(0.1, 3.0)), float(RNG.uniform(0.1, 10.0)),
        float(RNG.uniform(-1.0, 1.0))) for _ in range(20)]


def test_equilibrium_gives_friedmann_only_for_half_kT_per_planck_area():
    h2 = he.friedmann_h2()
    gr = 8 * sp.pi * he.G * he.rho / 3
    assert sp.simplify(h2.subs(he.eta, 1 / (2 * he.mu)) - gr) == 0
    assert sp.simplify(h2 / gr - 1 / (2 * he.mu * he.eta)) == 0


def test_rate_law_gives_raychaudhuri_only_for_half_kT_per_planck_area():
    """GR: dH/dt = -H^2 - (4 pi G / 3)(rho + 3p). Matching every rho, p, H needs kappa_V mu = 1 and kappa_V = 2 eta."""
    hdot = he.raychaudhuri_hdot()
    gr = -he.H ** 2 - 4 * sp.pi * he.G * (he.rho + 3 * he.p) / 3
    diff = sp.expand(hdot - gr)
    coeffs = sp.Poly(diff, he.H, he.rho, he.p).coeffs()
    sol = sp.solve(coeffs, [he.kv, he.eta], dict=True)
    assert len(sol) == 1
    assert sp.simplify(sol[0][he.eta] * he.mu - sp.Rational(1, 2)) == 0
    assert sp.simplify(sol[0][he.kv] * he.mu - 1) == 0


@pytest.mark.parametrize("mu_, eta_, rho_, w", PTS)
def test_friedmann_ratio_at_random_points(mu_, eta_, rho_, w):
    h2 = float(he.friedmann_h2().subs({he.mu: mu_, he.eta: eta_, he.rho: rho_, he.G: 1}))
    assert h2 / (8 * math.pi * rho_ / 3) == pytest.approx(1 / (2 * mu_ * eta_), rel=1e-12)


@pytest.mark.parametrize("mu_, eta_, rho_, w", PTS)
def test_de_sitter_is_static_under_the_rate_law(mu_, eta_, rho_, w):
    """Known limit: with mu eta = 1/2 and p = -rho at the Friedmann H, dH/dt = 0 for any kappa_V."""
    eta_ = 0.5 / mu_
    h = math.sqrt(8 * math.pi * rho_ / 3)
    hdot = float(he.raychaudhuri_hdot().subs({he.mu: mu_, he.eta: eta_, he.rho: rho_, he.p: -rho_, he.G: 1,
                                              he.H: h, he.kv: 1 / mu_}))
    assert abs(hdot) < 1e-10 * h * h


def test_smarr_relation():
    assert sp.simplify(he.smarr_ratio() - 2 * he.mu * he.eta) == 0


def test_seed_sphere_carries_four_pi_slots():
    """At H = 1 / L_P (G = 1) the surface count is 4 pi mu: the I_c of SC1 at mu = 1."""
    for m in (1.0, 0.5, 0.361):
        assert float(he.n_sur(m).subs({he.H: 1, he.G: 1})) == pytest.approx(4 * math.pi * m, rel=1e-14)


@pytest.mark.parametrize("stiff", [False, True])
def test_energy_window_from_sr1(stiff):
    lo, hi = he.eta_window(stiff)
    mlo, mhi = he.sr1.mu_range(stiff=stiff)
    assert lo * mhi == pytest.approx(0.5, rel=1e-14)
    assert hi * mlo == pytest.approx(0.5, rel=1e-14)
