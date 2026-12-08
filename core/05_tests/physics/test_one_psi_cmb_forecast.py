"""Wave QH2: the QH1 one-psi window against the CMB angle.

(a) Known limit through the general code path: as the EMG strength xi psi_i^2 goes to zero the angle shift from
    LambdaCDM goes to zero, each decade at least 10 times smaller, below 1e-6 at 1e-5.
(b) Independent routes: in that limit the comoving distance on the ODE grid equals direct quadrature of LambdaCDM
    (rel < 1e-5 at the BAO redshifts); the background of the window point matches hi_class v3.4.0.1 with
    hiclass_uet_psi.patch (E(z) at z = 1, 10, 1090 and F(1090)/F0, run 2026-12-03, recorded values).
(c) Identity: the Friedmann constraint 3 F H^2 = rho_m + rho_r + rho_psi + Lambda_eff - 3 H F' pi holds along the run.
(d) Physics of the window point (xi = 0.02, lambda = 1e3, m = H0): the field holds over 30 percent of the energy at
    z of a few, theta* is more than 5 percent above LambdaCDM at fixed densities, and even at h = 0.45 the shift stays
    above 10 times Planck's error; the shift converges when the step count is halved.
"""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

f = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_one_psi_cmb_forecast")
c2 = f.c2


def _shift(strength: float, steps: int = 3000) -> float:
    md, rn = f._model(0.02, 1e3, 1.0, 0.3, strength=strength, steps=steps)
    th = c2.cmb_angle(md, rn, f.OMEGA_B, f.OMEGA_M_H2).theta_star
    return th / c2.theta_lcdm(f.OMEGA_B, f.OMEGA_M_H2, 0.3) - 1.0


def test_weak_field_limit_is_lcdm() -> None:
    s = [abs(_shift(x)) for x in (1e-3, 1e-4, 1e-5)]
    assert s[0] / s[1] > 10 and s[1] / s[2] > 10
    assert s[2] < 1e-6


@pytest.mark.parametrize("z", f.BAO_Z)
def test_distance_matches_quadrature_in_weak_limit(z: float) -> None:
    md, rn = f._model(0.02, 1e3, 1.0, 0.3, strength=1e-6, steps=6000)
    assert abs(f.d_m(rn, z) / f.d_m_lcdm(z, 0.3) - 1.0) < 1e-5


# hi_class v3.4.0.1 (commit b425aef) + hiclass_uet_psi.patch, parameters_smg = 0.7, 0.02, 1., 900., 1.28452,
# h = 0.688882, omega_b = 0.02237, omega_cdm = 0.12, N_ur = 3.046, massless neutrinos; values read 2026-12-03
HICLASS_E = {1.0: 1.831524, 10.0: 24.850003, 1090.0: 22264.191610}
HICLASS_DF_REC = 0.03614


def test_background_matches_hiclass() -> None:
    md, rn = f._model(0.02, 1e3, 1.0, 0.3, steps=12000)
    for z, E in HICLASS_E.items():
        ours = float(np.interp(-np.log1p(z), rn.N, rn.H / rn.H0))
        assert abs(ours / E - 1.0) < 3e-4
    F = md.F(rn.psi)
    dF = float(np.interp(-np.log1p(1090.0), rn.N, F)) / float(F[-1]) - 1.0
    assert abs(dF - HICLASS_DF_REC) < 1e-4


def test_friedmann_constraint() -> None:
    md, rn = f._model(0.02, 1e3, 1.0, 0.3, steps=3000)
    a = np.exp(rn.N)
    rho_psi = 0.5 * rn.pi ** 2 + 0.5 * md.m2 * rn.psi ** 2 + 0.25 * md.lam * rn.psi ** 4
    lhs = 3.0 * md.F(rn.psi) * rn.H ** 2
    rhs = a ** -3 + md.r * a ** -4 + rho_psi + md.lambda_eff - 3.0 * rn.H * md.dF(rn.psi) * rn.pi
    assert np.max(np.abs(lhs / rhs - 1.0)) < 1e-10


def test_window_point_loses_the_cmb_angle() -> None:
    md, rn = f._model(0.02, 1e3, 1.0, 0.3, steps=6000)
    z = np.exp(-rn.N) - 1.0
    share = f.field_share(md, rn)
    sel = (z > 2.0) & (z < 12.0)
    assert share[sel].max() > 0.3
    t6 = f.theta_shift(0.02, 1e3, 1.0, 0.3, steps=6000)
    t3 = f.theta_shift(0.02, 1e3, 1.0, 0.3, steps=3000)
    assert t6 > 0.05 and abs(t6 - t3) < 1e-4
    assert f.theta_shift(0.02, 1e3, 1.0, f.OM_MAX, steps=3000) > 10 * f.PLANCK_THETA_REL
