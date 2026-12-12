"""Physics tests for core/03_lanes/scalar_tensor/uet_bbn_g_massive.py: mass term and e+e- kick solved together."""
import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
b3 = importlib.import_module("core.03_lanes.scalar_tensor.uet_bbn_g_massive")
bg = b3.bg
b2 = b3.b2


@pytest.fixture(scope="module")
def hist():
    return b3.history(150.0, b3.T_HAND, 600)


def test_hubble_rate_from_the_plasma_matches_bg1_background(hist):
    """Independent route: H from integrating w back from 2 keV equals BG1's radiation + matter H at the hand-over."""
    _, _, _, temps, ln_h = hist
    n_bg = math.log(b3.T0_EV / (temps[-1] * 1e6))
    assert math.exp(ln_h[-1]) == pytest.approx(bg.h_of_n(n_bg) * bg.H0_EV, rel=2e-3)


@pytest.mark.parametrize("t_mev", [60.0, 5.0, 0.3, 0.02])
def test_hubble_rate_equals_friedmann_with_direct_energy_density(hist, t_mev):
    """Independent route: H from integrating w equals sqrt(rho / 3) / M with rho summed directly from the species
    (photons, e+-, mu+-, neutrinos at the plasma's own T_nu) at the same temperature."""
    n_grid, _, _, temps, ln_h = hist
    _, _, _, _, t_nu = b3.xs.plasma_species(b3.xs.SPECIES_MU, t_start=150.0, t_end=b3.T_HAND, n=600)
    i = int(np.argmin(abs(temps - t_mev)))
    t = temps[i]
    rho = np.pi**2 / 15.0 * t**4 + b3.xs.G_NU * np.pi**2 / 30.0 * t_nu[i] ** 4
    for mass, g, stat in b3.xs.SPECIES_MU:
        rho += b3.xs.species_thermo(mass / t, g, stat)[0] * t**4
    h_direct = math.sqrt(rho * 1e24 / 3.0) / b3.M_EV
    assert math.exp(ln_h[i]) == pytest.approx(h_direct, rel=1e-3)


def test_zero_coupling_reproduces_bg1_psi_i(hist):
    """Known limit through the general path: xi_c = 0 gives BG1's misalignment psi_i."""
    _, p = b3.bbn_shift(1e-22, 0.0, hist)
    assert p == pytest.approx(bg.psi_i(1e-22), rel=2e-4)


@pytest.mark.parametrize("xi", [-1.0, 1.0])
def test_light_mass_limit_reproduces_bg2(hist, xi):
    """Known limit: at 1e-23 eV (m / H = 0.01 at the 2 keV hand-over) the mass term is negligible during the kick, so
    BG3's shift equals BG2's (rate term). At 1e-22 eV m / H is already 0.1 there and the two differ by 0.3%."""
    s3, _ = b3.bbn_shift(1e-23, xi, hist)
    s2 = xi * bg.psi_i(1e-23) ** 2 * b2.rate_factor(xi, b2.T_WEAK, b2.history(150.0, 0.002, 600))
    assert s3 == pytest.approx(s2, rel=1e-3)


def test_result_independent_of_the_hand_over_temperature():
    """The split point is technical: handing over at 2 keV or 1 keV gives the same psi_pre at 1e-20 eV."""
    _, p2 = b3.bbn_shift(1e-20, -1.5, b3.history(150.0, 0.002, 600))
    _, p1 = b3.bbn_shift(1e-20, -1.5, b3.history(150.0, 0.001, 700))
    assert p1 == pytest.approx(p2, rel=2e-3)


def test_converges_with_the_plasma_grid():
    """Convergence on three grids: s(1e-20 eV, xi_c = -2) changes less with each doubling."""
    s = [b3.bbn_shift(1e-20, -2.0, b3.history(150.0, b3.T_HAND, n))[0] for n in (300, 600, 1200)]
    assert abs(s[2] - s[1]) < abs(s[1] - s[0])
    assert abs(s[2] - s[1]) / abs(s[2]) < 2e-3
