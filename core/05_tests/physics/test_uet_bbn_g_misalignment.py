"""Physics tests for core/03_lanes/scalar_tensor/uet_bbn_g_misalignment.py: misalignment psi_i and the BBN G shift."""
import importlib
import math

import numpy as np
import pytest
from scipy.special import gamma, jv

pytestmark = pytest.mark.physics
bg = importlib.import_module("core.03_lanes.scalar_tensor.uet_bbn_g_misalignment")


def test_pure_radiation_matches_the_bessel_solution():
    """Known exact limit through the general ODE: H = 1/(2t) gives psi = Gamma(5/4) (2/x)^(1/4) J_(1/4)(x), x = m t."""
    mu = 1e8
    sol, n0, n1 = bg.evolve(mu, start=1e-5, stop=50.0, omega_m=0.0)
    ns = np.linspace(n0 + 0.5, n1, 25)
    x = mu / (2.0 * np.sqrt(bg.OMEGA_R) * np.exp(-2 * ns))
    exact = gamma(1.25) * (2.0 / x) ** 0.25 * jv(0.25, x)
    assert np.allclose(sol.sol(ns)[0], exact, rtol=0, atol=1e-7)


@pytest.mark.parametrize("mu", [1e9, 1e10, 1e11])
def test_late_time_energy_matches_the_closed_form(mu):
    """Independent route: the ODE's adiabatic number density equals the Bessel closed form (pure radiation)."""
    num = bg.omega_today_per_unit_psi2(mu, omega_m=0.0)
    assert num == pytest.approx(bg.omega_today_radiation_closed_form(mu), rel=2e-3)


def test_result_independent_of_start_and_stop():
    """Convergence in the numerical choices: frozen start and WKB hand-over points do not change psi_i."""
    base = bg.psi_i(1e-22)
    assert bg.psi_i(1e-22, start=1e-4) == pytest.approx(base, rel=1e-6)
    assert bg.psi_i(1e-22, stop=10000.0) == pytest.approx(base, rel=2e-3)


def test_radiation_era_scaling_and_bbn_window():
    """psi_i ~ m^(-1/4) deep in radiation; window edges follow 1/(1+s) at the 2-sigma ends."""
    slope = math.log(bg.psi_i(1e-18) / bg.psi_i(1e-20)) / math.log(100.0)
    assert slope == pytest.approx(-0.25, abs=2e-3)
    lo, hi = bg.xi_c_bbn_window(1e-22)
    p2 = bg.psi_i(1e-22) ** 2
    assert 1.0 / (1.0 + lo * p2) == pytest.approx(1.05, rel=1e-12)
    assert 1.0 / (1.0 + hi * p2) == pytest.approx(0.94, rel=1e-12)
