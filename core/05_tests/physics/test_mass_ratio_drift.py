"""Physics tests for wave MR1 (03_lanes/observation/uet_mass_ratio_drift.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
mr = importlib.import_module("core.03_lanes.observation.uet_mass_ratio_drift")
RNG = np.random.default_rng(92)
PTS = [(float(RNG.uniform(0.3, 3.0)), RNG.uniform(1e-3, 1e3, size=4)) for _ in range(20)]


@pytest.mark.parametrize("F,m", PTS)
def test_gravity_coupling_scales_all_masses_together(F, m):
    """Identity: Einstein-frame rescaling leaves every mass ratio unchanged."""
    e = mr.einstein_masses(m, F)
    np.testing.assert_allclose(e[1:] / e[0], m[1:] / m[0], rtol=1e-14)


def test_portal_coefficient_matches_microscope_alpha():
    """Second route: c = sqrt(2 alpha) with alpha = 5.1e-12 (T016) equals g_c M_Pl / m_N^2 at g_c = 1.16e-15 eV."""
    assert mr.pc.c_portal() == pytest.approx(math.sqrt(2 * 5.1e-12), rel=0.01)


@pytest.mark.parametrize("pz,p0", [(float(a), float(b)) for a, b in RNG.uniform(-1, 1, size=(20, 2))])
def test_dln_mu_linear_limit(pz, p0):
    c = mr.pc.c_portal()
    assert mr.dln_mu(pz, p0) == pytest.approx(0.5 * c * (p0 - pz), rel=1e-5, abs=1e-20)


def test_no_portal_no_drift():
    assert mr.dln_mu(0.3, 0.6, c=0.0) == 0.0
    assert mr.drift_today(0.2, 0.6, c=0.0) == 0.0


def test_drift_today_against_history_difference():
    """Second route: d ln mu/dN today from psi at two nearby epochs."""
    bg, _ = mr.frw.calibrated(mr.cf.BEST[1], mr.cf.BEST[2], mr.cf.BEST[0], omega_m0=mr.cf.OM, steps=600)
    N, psi, pi = mr.cf.run(bg, mr.cf.BEST[0], steps_past=4000, n_end=0.0)
    rho = np.exp(-3 * N)
    H = mr.frw.hubble(bg, psi, pi, rho)
    k = len(N) - 41
    num = (mr.dln_mu(psi[-1], psi[-1]) - mr.dln_mu(psi[k], psi[-1])) / (N[-1] - N[k])
    ana = mr.drift_today(pi[-1] / H[-1], psi[-1]) / mr.H0_PER_YR
    assert num == pytest.approx(ana, rel=2e-2)


def test_best_point_sizes():
    r = mr.report()
    assert abs(r["best_dlnmu_z089"]) == pytest.approx(3.25e-7, rel=0.02)
    assert abs(r["best_drift_per_yr"]) == pytest.approx(4.8e-17, rel=0.02)
