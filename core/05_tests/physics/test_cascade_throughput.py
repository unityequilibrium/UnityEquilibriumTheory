"""Physics tests for wave H4 (03_lanes/open_system/uet_cascade_throughput.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
ct = importlib.import_module("core.03_lanes.open_system.uet_cascade_throughput")
RNG = np.random.default_rng(4004)
STATES = [RNG.normal(size=14) + 1j * RNG.normal(size=14) for _ in range(20)]
K = ct.shells(14)


@pytest.mark.parametrize("u", STATES)
def test_nonlinear_term_conserves_energy(u):
    """Identity (a + b + c = 0): the cascade moves energy between scales without creating or burning it."""
    assert np.real(np.sum(np.conj(u) * ct.nonlinear(u, K))) == pytest.approx(0.0, abs=1e-9 * np.sum(K * np.abs(u) ** 3))


@pytest.mark.parametrize("u", STATES)
def test_nonlinear_term_conserves_helicity(u):
    """Identity: the second invariant sum (a/c)^n |u_n|^2 is also conserved."""
    w = (ct.A / ct.C) ** np.arange(len(u))
    assert np.real(np.sum(w * np.conj(u) * ct.nonlinear(u, K))) == pytest.approx(
        0.0, abs=1e-9 * np.sum(np.abs(w) * K * np.abs(u) ** 3))


@pytest.mark.parametrize("u", STATES)
def test_budget_injection_minus_burn(u):
    """Ledger: dE/dt = injection - burn at every instant (energy through = kept + burned)."""
    f = np.zeros(14, complex)
    f[0] = 0.3 - 0.2j
    dE, net = ct.budget(u, K, 1e-3, f)
    assert dE == pytest.approx(net, rel=1e-9, abs=1e-9)


@pytest.mark.parametrize("u", STATES[:5])
def test_flux_leaves_through_the_top(u):
    """Identity: flux through the last shell is zero (nothing leaves the shell chain)."""
    assert ct.flux(u, K)[-1] == pytest.approx(0.0, abs=1e-9 * np.sum(K * np.abs(u) ** 3))


def test_integrator_fourth_order():
    """Convergence: integrating-factor RK4 error falls as dt^4 on 3 step sizes."""
    k = ct.shells(8)
    f = np.zeros(8, complex)
    f[0] = 0.05 * (1 + 1j)
    u0 = 0.3 * (RNG.normal(size=8) + 1j * RNG.normal(size=8)) * k ** (-1 / 3)
    ref = ct.evolve(u0, k, 1e-2, f, 1e-4, 1.0)
    errs = [np.max(np.abs(ct.evolve(u0, k, 1e-2, f, dt, 1.0) - ref)) for dt in (4e-3, 2e-3, 1e-3)]
    assert errs[0] / errs[1] == pytest.approx(16.0, rel=0.25)
    assert errs[1] / errs[2] == pytest.approx(16.0, rel=0.25)


def test_kolmogorov_scale_identity():
    """Identity: nu (u_K / eta_K)^2 = eps and u_K = eta_K / tau_K."""
    for nu, eps in RNG.uniform(1e-6, 1e-2, size=(20, 2)):
        s = ct.kolmogorov_scales(nu, eps)
        assert nu * (s["u"] / s["eta"]) ** 2 == pytest.approx(eps, rel=1e-12)
        assert s["u"] == pytest.approx(s["eta"] / s["tau"], rel=1e-12)


@pytest.fixture(scope="module")
def runs():
    return {nu: ct.run(nu) for nu in (1e-3, 1e-4, 1e-5)}


def test_steady_injection_equals_burn(runs):
    """Ledger over the steady run: mean injection = mean burn (nothing kept on average)."""
    for r in runs.values():
        assert r["eps"] == pytest.approx(r["injection"], rel=0.03)


def test_throughput_independent_of_viscosity(runs):
    """Dissipative anomaly: a 100-fold drop in nu changes eps by under 2 (laminar flow would drop 100-fold)."""
    ratio = runs[1e-5]["eps"] / runs[1e-3]["eps"]
    assert 0.5 < ratio < 2.0


def test_burn_moves_to_smaller_scales(runs):
    """Kolmogorov: the burn peak moves by (3/4) log2(100) = 5 shells as nu drops 100-fold."""
    assert ct.burn_peak(runs[1e-5]) - ct.burn_peak(runs[1e-3]) == pytest.approx(5.0, abs=1.0)


def test_flux_constant_through_inertial_shells(runs):
    """Energy through every inertial scale equals eps: Pi_n / eps in [0.9, 1.1] for shells 0-7 at nu = 1e-5."""
    r = runs[1e-5]
    np.testing.assert_allclose(r["flux"][:8] / r["eps"], 1.0, atol=0.1)


def test_spectrum_near_kolmogorov(runs):
    """Kolmogorov scaling: <|u_n|^2> ~ k_n^(-zeta2), zeta2 between 0.6 and 0.95 (K41 2/3; Sabra about 0.72)."""
    assert 0.6 < ct.zeta2(runs[1e-5]) < 0.95
