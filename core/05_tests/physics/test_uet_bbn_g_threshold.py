"""Physics tests for core/03_lanes/scalar_tensor/uet_bbn_g_threshold.py: the e+e- kick between BBN and the late psi."""
import importlib

import numpy as np
import pytest
from scipy.integrate import cumulative_trapezoid

pytestmark = pytest.mark.physics
b2 = importlib.import_module("core.03_lanes.scalar_tensor.uet_bbn_g_threshold")


@pytest.fixture(scope="module")
def hist():
    return b2.history(t_start=150.0, t_end=0.002, n=600)


def test_first_order_matches_the_radiation_greens_function(hist):
    """Derivation check: with w = 1/3 the kernel of psi_NN + psi_N = 3 xi Sigma psi is 1 - exp(-(N - N')), so to first
    order ln c = 2 [g(N_b) - g_inf] = -6 xi [int_{N0}^{N_s} Sigma - int_{N0}^{N_b} (1 - e^{-(N_b - N')}) Sigma]."""
    n_grid, sigma, w, temps = hist
    h13 = (n_grid, sigma, np.full_like(w, 1.0 / 3.0), temps)
    xi = 1e-5
    n_b, n_s = b2.n_at_t(h13, b2.T_WEAK), b2.n_at_t(h13, 0.005)
    fine = np.linspace(n_grid[0], n_s, 200001)
    sig = np.interp(fine, n_grid, sigma)
    total = np.trapezoid(sig, fine)
    sel = fine <= n_b
    part = np.trapezoid((1.0 - np.exp(-(n_b - fine[sel]))) * sig[sel], fine[sel])
    expected = -6.0 * xi * (total - part)
    got = np.log(b2.bbn_factor(xi, b2.T_WEAK, h13))
    assert got == pytest.approx(expected, rel=2e-3)


@pytest.mark.parametrize("xi", [-2.0, 1.0])
def test_asymptote_psi_plus_psin_is_the_late_frozen_value(hist, xi):
    """Identity: once Sigma = 0 and w = 1/3, psi + psi_N is conserved, so g_inf taken at 5 keV and at 2.5 keV agree."""
    sol = b2.kick(xi, hist)
    a = b2.g_inf(sol, b2.n_at_t(hist, 0.005))
    b = b2.g_inf(sol, b2.n_at_t(hist, 0.0025))
    assert a == pytest.approx(b, rel=1e-6)


def test_zero_coupling_leaves_psi_at_bbn_equal_to_psi_i(hist):
    """Known limit through the general path: xi_c = 0 gives c = 1 (BG1 is recovered)."""
    assert b2.bbn_factor(0.0, b2.T_WEAK, hist) == pytest.approx(1.0, abs=1e-12)


@pytest.mark.parametrize("xi", [-0.5, -0.2, 0.2, 0.5])
def test_sign_of_the_correction(hist, xi):
    """Physics: tachyonic xi_c > 0 grows psi after BBN (c < 1); restoring xi_c < 0 shrinks it (c > 1); the later the
    BBN time, the less annihilation is left, so c at 0.07 MeV lies between 1 and c at 0.67 MeV."""
    cw = b2.bbn_factor(xi, b2.T_WEAK, hist)
    cd = b2.bbn_factor(xi, b2.T_DEUTERIUM, hist)
    assert (cw < 1.0) if xi > 0 else (cw > 1.0)
    assert min(1.0, cw) < cd < max(1.0, cw)


def test_converges_with_the_plasma_grid():
    """Convergence on three grids: c(-2) at T_weak changes less with each doubling of the thermodynamic grid."""
    cs = [b2.bbn_factor(-2.0, b2.T_WEAK, b2.history(150.0, 0.002, n)) for n in (300, 600, 1200)]
    assert abs(cs[2] - cs[1]) < abs(cs[1] - cs[0])
    assert abs(cs[2] - cs[1]) / cs[2] < 1e-3


def test_cumulative_route_agrees_with_ode_at_small_xi(hist):
    """Independent route at small xi: first-order g(N) from a cumulative integral of the kernel tracks the ODE solution."""
    n_grid, sigma, w, temps = hist
    h13 = (n_grid, sigma, np.full_like(w, 1.0 / 3.0), temps)
    xi = 1e-6
    sol = b2.kick(xi, h13)
    fine = np.linspace(n_grid[0], b2.n_at_t(h13, 0.01), 100001)
    sig = np.interp(fine, n_grid, sigma)
    # g - 1 = 3 xi int (1 - e^{-(N-N')}) Sigma dN' = 3 xi [I0(N) - e^{-N} I1(N)], I1 = int e^{N'} Sigma
    i0 = cumulative_trapezoid(sig, fine, initial=0.0)
    i1 = cumulative_trapezoid(np.exp(fine - fine[0]) * sig, fine, initial=0.0)
    approx = 3 * xi * (i0 - np.exp(-(fine - fine[0])) * i1)
    pick = np.linspace(1000, 100000, 20).astype(int)
    got = sol.sol(fine[pick])[0] - 1.0
    assert np.allclose(got, approx[pick], rtol=2e-3, atol=1e-15)


@pytest.mark.parametrize("xi", [-2.0, -0.7, 1.0])
def test_rate_factor_equals_c_times_log_derivative(hist, xi):
    """Independent route for the 2006.04820 eq. 54 factor: c (1 + d ln psi^2 / d ln a) with the derivative taken by a
    central finite difference of the dense solution equals the closed form (g^2 + 2 g g_N) / g_inf^2."""
    sol = b2.kick(xi, hist)
    n_b = b2.n_at_t(hist, b2.T_WEAK)
    h = 1e-4
    lp, lm = (np.log(sol.sol(n_b + d)[0] ** 2) for d in (h, -h))
    c = b2.bbn_factor(xi, b2.T_WEAK, hist)
    assert b2.rate_factor(xi, b2.T_WEAK, hist) == pytest.approx(c * (1.0 + (lp - lm) / (2 * h)), rel=1e-6)
    assert b2.rate_factor(0.0, b2.T_WEAK, hist) == pytest.approx(1.0, abs=1e-12)
