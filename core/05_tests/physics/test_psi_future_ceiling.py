"""Physics tests for wave CF1 (03_lanes/observation/uet_psi_future_ceiling.py).

(a) Identity from the Friedmann constraint: the all-of-psi fill equals (H R_E)^2 - rho_m R_E^2/(3F)
    + H F' pi R_E^2 / F at every step, at 20 random backgrounds.
(b) Independent second route and known limit: with psi_i -> 0 the run is LambdaCDM, and the horizon and fill
    today agree with wave CE1's separate CPL code; the psi excess in the all-energy fill falls as psi_i^2.
(c) Convergence of today's H R_E and the past vacuum fill with the RK4 step.
(d) Identity: dR_E/dt = H R_E - 1 along a run.
(e) Physics: T040's best point passes when only the constant term counts and overfills today when all of psi's
    energy counts; a light (overdamped) psi approaches the vacuum ceiling from below while the area still grows.
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
m = importlib.import_module("core.03_lanes.observation.uet_psi_future_ceiling")
frw = m.frw
LANES = Path(__file__).resolve().parents[2] / "03_lanes"
spec = importlib.util.spec_from_file_location("uet_horizon_ceiling", LANES / "observation/uet_horizon_ceiling.py")
ce = sys.modules.setdefault("uet_horizon_ceiling", importlib.util.module_from_spec(spec))
spec.loader.exec_module(ce)


def _random_case(seed):
    r = np.random.default_rng(3300 + seed)
    bg = frw.Background(float(r.uniform(1.5, 3.0)), float(r.uniform(0.2, 6.0)), 0.0, float(r.uniform(-0.05, 0.05)))
    return bg, float(r.uniform(0.1, 1.0))


@pytest.mark.parametrize("seed", range(20))
def test_field_fill_identity(seed):
    bg, psi_i = _random_case(seed)
    N, psi, pi = m.run(bg, psi_i, steps_past=300, n_end=8.0)
    rho_m = np.exp(-3 * N)
    H = frw.hubble(bg, psi, pi, rho_m)
    R = np.linspace(0.5, 3.0, len(N)) / H  # any radius: the identity is algebraic in R
    F, dF = bg.F(psi), bg.dF(psi)
    lhs = (0.5 * pi**2 + bg.W(psi)) * R**2 / (3 * F)
    rhs = (H * R) ** 2 - rho_m * R**2 / (3 * F) + H * dF * pi * R**2 / F
    assert np.max(np.abs(lhs - rhs) / (H * R) ** 2) < 1e-12


def test_lcdm_limit_matches_ce1_and_excess_is_quadratic():
    bg, _ = frw.calibrated(2.0, 0.0, 1e-6, omega_m0=m.OM, steps=1200)
    c = m.ceiling(bg, 1e-6)
    ref = ce.ceiling(ce.Model(-1.0, 0.0, "lambda", om=m.OM, orad=0.0))
    assert abs(c.HR[c.today] / ref["HR_today"] - 1) < 1e-6
    assert abs(c.fill["vac"][c.today] / ref["fill_today"] - 1) < 1e-6
    ex = []
    for p in (0.2, 0.02, 0.002):
        bg, _ = frw.calibrated(2.0, 0.0, p, omega_m0=m.OM, steps=1200)
        cc = m.ceiling(bg, p, n_end=30.0)
        ex.append(cc.fill["field"][cc.today] - cc.fill["vac"][cc.today])
    assert 80 < ex[0] / ex[1] < 120 and 80 < ex[1] / ex[2] < 120


def test_convergence_with_step():
    bg, _ = frw.calibrated(2.0, -0.003, 0.6, omega_m0=m.OM, steps=1200)
    v = [m.ceiling(bg, 0.6, steps_past=s, n_end=30.0) for s in (300, 600, 1200, 2400)]
    hr = [c.HR[c.today] for c in v]
    fv = [c.worst("vac", True) for c in v]
    e_hr = [abs(x - hr[-1]) for x in hr[:-1]]
    e_f = [abs(x - fv[-1]) for x in fv[:-1]]
    assert e_hr[0] > e_hr[1] > e_hr[2] and e_hr[2] < 1e-8
    assert e_f[0] > e_f[1] > e_f[2] and e_f[2] < 1e-8


def test_area_rate_identity():
    bg, _ = frw.calibrated(1.0, 0.01, 0.8, omega_m0=m.OM, steps=1200)
    c = m.ceiling(bg, 0.8, n_end=30.0)
    N, psi, pi = m.run(bg, 0.8, n_end=30.0)
    H = frw.hubble(bg, psi, pi, np.exp(-3 * N))
    R = c.HR / H
    dRdt = np.gradient(R, N, edge_order=2) * H
    sel = slice(100, -1500)
    assert np.max(np.abs(dRdt[sel] - (c.HR[sel] - 1)) / c.HR[sel]) < 1e-5


def test_t040_best_point_two_countings():
    bg, _ = frw.calibrated(m.BEST[1], m.BEST[2], m.BEST[0], omega_m0=m.OM, steps=1200)
    c = m.ceiling(bg, m.BEST[0])
    assert abs(c.w0 + 0.902) < 2e-3
    assert c.passes("vac") and abs(c.fill["vac"][c.today] - 0.8736) < 1e-3
    assert not c.passes("field") and c.fill["field"][c.today] > 1.01
    assert c.min_hr(True) > 1.2 and c.min_hr(False) > 1 - m.TOL


def test_light_psi_approaches_vacuum_ceiling_from_below():
    bg, _ = frw.calibrated(0.5, 0.0, 1.2, omega_m0=m.OM, steps=1200)
    c = m.ceiling(bg, 1.2)
    sel = (c.N > 5) & (c.N < 40)
    assert np.all(c.fill["vac"][sel] < 1.0) and np.all(c.HR[sel] > 1.0)
    assert np.all(c.fill["field"][sel] > 1.0)


def test_all_energy_count_mass_threshold_at_critical_damping():
    # overdamped psi (m < 1.5 H_inf = 1.255 H0 at Omega_m = 0.3) overfills the future; oscillating psi does not
    assert abs(1.5 * np.sqrt(1 - m.OM) - 1.255) < 1e-3
    for mh, ok in ((1.0, False), (1.2, False), (1.35, True), (2.0, True)):
        bg, _ = frw.calibrated(mh, 0.0, 0.1, omega_m0=m.OM, steps=1200)
        c = m.ceiling(bg, 0.1)
        assert c.passes("vac")
        assert (c.worst("field", False) <= 1 + m.TOL) is ok
