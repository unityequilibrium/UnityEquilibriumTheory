"""Physics tests for core/03_lanes/scalar_tensor/uet_xi_sign.py: sign of xi_c and e+e- growth of a frozen psi."""
import importlib

import numpy as np
import pytest
from scipy.special import kn

pytestmark = pytest.mark.physics
m = importlib.import_module("core.03_lanes.scalar_tensor.uet_xi_sign")


def test_jordan_and_einstein_frames_give_the_same_mass():
    """Independent second route: Jordan xi_c (R - 2 Lambda) against the Einstein-frame potential plus F^(-1/2) matter coupling."""
    rng = np.random.default_rng(7)
    for _ in range(25):
        m2, xi, rho, p, lam, kap = rng.uniform(0.1, 2.0), rng.uniform(-5, 5), rng.uniform(0, 3), rng.uniform(0, 1), \
            rng.uniform(0, 1), rng.uniform(0.2, 3)
        j, e = m.mass2_jordan(m2, xi, rho, p, lam, kap), m.mass2_einstein(m2, xi, rho, p, lam, kap)
        assert abs(j - e) <= 1e-10 * max(1.0, abs(j))


def test_def_beta0_is_minus_two_xi_c():
    """Identity of the frame change: A = F^(-1/2) gives DEF beta0 = -2 xi_c (C_UET_DEF_MAPPING)."""
    for xi in np.random.default_rng(3).uniform(-10, 10, 20):
        assert abs(m.beta0_def(xi) + 2.0 * xi) < 1e-6 * max(1.0, abs(xi))


def test_massless_and_heavy_electron_limits():
    """Known limits through the general Fermi-Dirac integral: massless e+e- have rho = 7 pi^2/60 T^4 and rho = 3p; heavy e+e-
    follow the Maxwell-Juttner gas rho/T^4 = (4/2 pi^2) y^2 [3 K_2(y) + y K_1(y)] (Fermi corrections of relative size e^(-y))."""
    rho, p = m.electron_thermo(1e-6)
    assert abs(rho / (7 * np.pi**2 / 60) - 1) < 1e-8
    assert abs(rho - 3 * p) / rho < 1e-10
    y = 20.0
    rho_h, _ = m.electron_thermo(y)
    boltz = 4.0 / (2 * np.pi**2) * y**2 * (3 * kn(2, y) + y * kn(1, y))
    assert abs(rho_h / boltz - 1) < 1e-8


def test_constant_coefficient_growth_matches_power_law():
    """General solver against the exact solution for w = 1/3 and constant Sigma: growth rate r = (-1 + sqrt(1 + 12 xi Sigma))/2."""
    n = np.linspace(0.0, 3.0, 50)
    for xi, sig in ((1.0, 0.1), (5.0, 0.05), (-2.0, 0.02)):
        c = 3.0 * xi * sig
        r1, r2 = (-1 + np.sqrt(1 + 4 * c + 0j)) / 2, (-1 - np.sqrt(1 + 4 * c + 0j)) / 2
        a1 = -r2 / (r1 - r2)
        exact = (a1 * np.exp(r1 * 3.0) + (1 - a1) * np.exp(r2 * 3.0)).real
        got = m.growth(xi, n, np.full_like(n, sig), np.full_like(n, 1.0 / 3.0))
        assert abs(got / exact - 1) < 1e-8


def test_sign_decides_growth_through_annihilation():
    """xi_c = 0 leaves psi frozen; xi_c > 0 grows it, xi_c < 0 does not, and growth rises with xi_c."""
    n, sig, w, _ = m.plasma(n=200)
    assert abs(m.growth(0.0, n, sig, w) - 1.0) < 1e-9
    g = [m.growth(x, n, sig, w) for x in (0.5, 1.0, 2.0)]
    assert 1.0 < g[0] < g[1] < g[2]
    assert abs(m.growth(-1.0, n, sig, w)) < 1.0


def test_species_gas_limits():
    """General ideal-gas integral: Fermi case equals the e+e- routine; massless bosons give g pi^2/30; heavy bosons Maxwell-Juttner."""
    for y in (0.3, 1.0, 4.0):
        assert abs(m.species_thermo(y, 4, -1)[0] / m.electron_thermo(y)[0] - 1) < 1e-9
    rho, p = m.species_thermo(1e-6, 3, +1)
    assert abs(rho / (3 * np.pi**2 / 30) - 1) < 1e-8 and abs(rho - 3 * p) / rho < 1e-10
    y = 20.0
    boltz = 1.0 / (2 * np.pi**2) * y**2 * (3 * kn(2, y) + y * kn(1, y))
    assert abs(m.species_thermo(y, 1, +1)[0] / boltz - 1) < 1e-8


def test_neutrino_to_photon_temperature_after_annihilation():
    """Entropy conservation identity: neutrinos decoupled while e+e- are relativistic end with T_nu/T = (4/11)^(1/3)."""
    _, _, _, temps, t_nu = m.plasma_species([(m.M_E, 4, -1)], t_start=200.0, t_end=0.002, t_dec=100.0, n=400)
    assert abs(t_nu[-1] / temps[-1] / (4.0 / 11.0) ** (1.0 / 3.0) - 1) < 1e-6


def test_muons_add_growth_only_for_positive_xi():
    """Adding the muon threshold raises the growth for xi_c > 0 above the e+e- alone value, and keeps xi_c = 0 frozen."""
    n_e, s_e, w_e, _, _ = m.plasma_species([(m.M_E, 4, -1)], n=400)
    n_mu, s_mu, w_mu, _, _ = m.plasma_species(m.SPECIES_MU, n=400)
    assert abs(m.growth(0.0, n_mu, s_mu, w_mu) - 1) < 1e-9
    assert m.growth(1.0, n_mu, s_mu, w_mu) > m.growth(1.0, n_e, s_e, w_e) > 1.0
