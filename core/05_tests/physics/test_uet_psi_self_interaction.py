"""Physics tests for core/03_lanes/scalar_tensor/uet_psi_self_interaction.py: psi self-scattering in route A."""
import importlib
import math
import random

import pytest
import sympy as sp
from scipy.integrate import quad

pytestmark = pytest.mark.physics
si = importlib.import_module("core.03_lanes.scalar_tensor.uet_psi_self_interaction")


def test_quartic_is_the_psi4_term_of_the_einstein_frame_potential():
    """Derivation check: the psi^4 coefficient of m^2 psi^2 / (2 (1 + xi psi^2 / M^2)^2), times 4!, equals lambda,
    at 20 random (m, xi_c)."""
    psi, m, xi, M = sp.symbols("psi m xi M", positive=True)
    v = m**2 * psi**2 / (2 * (1 + xi * psi**2 / M**2) ** 2)
    c4 = sp.series(v, psi, 0, 6).removeO().coeff(psi, 4)
    rng = random.Random(7)
    for _ in range(20):
        mv, xv = 10 ** rng.uniform(-22, -17), rng.uniform(-5, 5)
        exact = float(24 * c4.subs({m: mv, xi: xv, M: si.M_REDUCED_EV}))
        assert si.quartic_coupling(mv, xv) == pytest.approx(exact, rel=1e-12)


def test_cross_section_matches_the_angular_integral():
    """Independent route: sigma = (1/2) int |M|^2 / (64 pi^2 s) dOmega with |M| = |lambda|, s = 4 m^2."""
    m, xi = 3e-20, 2.0
    lam = si.quartic_coupling(m, xi)
    s = 4 * m * m
    integral = quad(lambda th: 2 * math.pi * math.sin(th) * lam**2 / (64 * math.pi**2 * s), 0, math.pi)[0]
    assert si.cross_section_ev(m, xi) == pytest.approx(0.5 * integral, rel=1e-10)


def test_scaling_limits():
    """Known limits through the general path: sigma/m vanishes at xi_c = 0, scales as xi_c^2 and as m (sigma/m ~ m)."""
    assert si.sigma_over_m_cm2_per_g(1e-20, 0.0) == 0.0
    a = si.sigma_over_m_cm2_per_g(1e-20, 1.0)
    assert si.sigma_over_m_cm2_per_g(1e-20, 3.0) == pytest.approx(9 * a, rel=1e-12)
    assert si.sigma_over_m_cm2_per_g(1e-19, 1.0) == pytest.approx(10 * a, rel=1e-12)


def test_energy_ratio_equals_twice_xi_psi2_over_M2():
    """Identity: quartic over mass energy is 2 |xi_c| psi^2 / M^2 for psi^2 = 2 rho / m^2."""
    rho, m, xi = 50.0, 2e-20, -2.5
    psi2 = 2 * rho * 1e9 * si.HBARC_EV_CM**3 / m**2
    assert si.energy_ratio(rho, m, xi) == pytest.approx(2 * abs(xi) * psi2 / si.M_REDUCED_EV**2, rel=1e-12)


def test_de_broglie_length_scales_inversely_with_mass_and_speed():
    """Known limit: lambda_dB ~ 1/(m v)."""
    a = si.de_broglie_kpc(1e-20, 4500.0)
    assert si.de_broglie_kpc(2e-20, 4500.0) == pytest.approx(a / 2, rel=1e-12)
    assert si.de_broglie_kpc(1e-20, 1500.0) == pytest.approx(3 * a, rel=1e-12)
