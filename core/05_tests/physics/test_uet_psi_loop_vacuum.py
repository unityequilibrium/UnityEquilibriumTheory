"""Physics tests for core/03_lanes/scalar_tensor/uet_psi_loop_vacuum.py: vacuum constant and the psi mass."""
import importlib
import math
from dataclasses import replace

import numpy as np
import pytest

pytestmark = pytest.mark.physics
pv = importlib.import_module("core.03_lanes.scalar_tensor.uet_psi_loop_vacuum")

CASES = [(0.3, 1.0, 0.05, 2.0, 1.0, 0.1), (1.5, 0.4, -0.2, 0.7, 0.5, 0.0), (0.8, 2.0, 0.6, 3.0, 2.0, 0.3)]


@pytest.mark.parametrize("lw,m2,xi,c0,rho_m,rho_r", CASES)
def test_gr_mass_follows_the_trace_and_feels_the_vacuum_constant(lw, m2, xi, c0, rho_m, rho_r):
    """Known GR limit through the Lagrangian: m_eff^2 = m2 - xi (rho_m + 4 W(0)), so c0 shifts it by -4 xi c0."""
    m = pv.vd.Model(lambda_eff=lw, m2=m2, lam=0.1, xi=xi)
    base = pv.meff2_gr(m, rho_m, rho_r)
    assert base == pytest.approx(m2 - xi * (rho_m + 4 * lw), rel=1e-7, abs=1e-9)
    shifted = pv.meff2_gr(replace(m, lambda_eff=lw + c0), rho_m, rho_r)
    assert shifted - base == pytest.approx(-4 * xi * c0, rel=1e-6, abs=1e-9)


@pytest.mark.parametrize("lw,m2,xi,c0,rho_m,rho_r", CASES)
def test_unimodular_mass_ignores_the_vacuum_constant(lw, m2, xi, c0, rho_m, rho_r):
    """UM1: a constant c0 in W is absorbed by Lambda_HT; m_eff^2 at the same (a, H) is unchanged."""
    m = pv.vd.Model(lambda_eff=lw, m2=m2, lam=0.1, xi=xi)
    h = pv.vd.h_from_constraint(m, 0.0, 0.0, rho_m, rho_r, 0.0, 0.0)
    base = pv.meff2_unimodular(m, h, rho_m, rho_r)
    shifted = pv.meff2_unimodular(replace(m, lambda_eff=lw + c0), h, rho_m, rho_r)
    assert abs(shifted - base) <= 1e-7 * max(1.0, abs(base))
    assert base == pytest.approx(pv.meff2_gr(m, rho_m, rho_r), rel=1e-7, abs=1e-9)  # same history when C = 0


def test_unimodular_mass_uses_the_measured_vacuum_energy():
    """Identity at 20 random data: m_eff^2 = m2 - xi (rho_m + 4 (lw + Lambda_HT)) in UM1, with H a free datum."""
    rng = np.random.default_rng(5)
    for _ in range(20):
        lw, m2, xi, h = rng.uniform(0, 3), rng.uniform(0.1, 2), rng.uniform(-0.5, 0.5), rng.uniform(0.5, 3)
        rho_m, rho_r = rng.uniform(0, 2), rng.uniform(0, 1)
        m = pv.vd.Model(lambda_eff=lw, m2=m2, lam=0.0, xi=xi)
        lam_ht = pv.um.lambda_from_data(m, 1.0, h, 0.0, 0.0, rho_m, rho_r)
        got = pv.meff2_unimodular(m, h, rho_m, rho_r)
        assert got == pytest.approx(m2 - xi * (rho_m + 4 * (lw + lam_ht)), rel=1e-6, abs=1e-8)


def test_top_zero_point_closed_form():
    """CW at psi = 0 and mu = m equals 9 N_c m^4 / (96 pi^2), and the GR xi floor follows from -4 xi kappa rho_v."""
    m = 1.7e11
    assert pv.top_zero_point(m) == pytest.approx(9 * 3 * m ** 4 / (96 * math.pi ** 2), rel=1e-12)
    assert pv.xi_floor_gr(1.0) == pytest.approx(math.sqrt(4 * pv.top_zero_point()) / pv.pm.M_REDUCED_PLANCK_EV, rel=1e-12)
