"""Wave SY1: UET's own potential as a symmetron, and what a screened psi can do to G.

(a) Derivation check through the general path (potential and vev included): the Sun's charge factor from the full
    symmetron equation equals SC1's uniform-sphere formula at 20 random (xi, psi_v) in the weak-mixing regime.
(b) Known limit: deep in the thin-shell regime S x^2 / (3 (1 - 1/x)) -> 1 and S = 3 eps (1 - 1/x) with the
    Einstein-frame thin-shell parameter eps (Khoury-Weltman form).
(c) Identities at 40 random points with F > 0: |beta| <= 1/sqrt(6); sigma >= sqrt(3/2) |ln F|; hence
    |ln F_v| <= 2 eps Phi_N.
(d) Identity: the vacuum vev solves F V' = 2 F' V and reduces to sqrt(-mu2/lambda) as xi_c -> 0.
(e) Physics: every grid point that passes Cassini only because the Sun is screened (S < 0.5) has |ln F_v| below
    2 eps Phi_sun ~ 1e-7; screening the Sun needs |xi_c| >= 2.7e6, which makes psi heavy before BBN (z > 1e10).
"""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_symmetron_screening")
sc1 = m.sc1


def _sym(xi: float, psi_v: float):
    lam = 1e-30
    return m.charge(xi, -lam * psi_v ** 2, lam)


@pytest.mark.parametrize("seed", range(20))
def test_symmetron_matches_uniform_sphere(seed: int) -> None:
    rng = np.random.default_rng(28000 + seed)
    x = float(rng.uniform(0.1, 20.0))
    xi = -x * x / (6.0 * m.PHI_SUN)
    psi_v = 1e-7 / abs(xi)
    c = _sym(xi, psi_v)
    assert abs(c.S / sc1.s_linear(sc1.x_param(xi, c.psi_v)) - 1.0) < 1e-6


def test_thin_shell_limit() -> None:
    for x in (50.0, 100.0, 200.0):
        xi = -x * x / (6.0 * m.PHI_SUN)
        psi_v = 1e-8 / abs(xi)
        c = _sym(xi, psi_v)
        xx = sc1.x_param(xi, c.psi_v)
        assert abs(c.S * xx * xx / (3.0 * (1.0 - 1.0 / xx)) - 1.0) < 1e-5
        assert abs(c.S / (3.0 * m.eps_thin(xi, c.psi_v) * (1.0 - 1.0 / xx)) - 1.0) < 1e-5


def test_einstein_frame_identities() -> None:
    rng = np.random.default_rng(28100)
    for _ in range(40):
        psi = 10.0 ** rng.uniform(-6, 1)
        xi = -float(rng.uniform(0.0, 0.95)) / psi ** 2
        assert abs(m.beta(xi, psi)) <= 1.0 / math.sqrt(6.0)
        lnF = abs(math.log(m.F(xi, psi)))
        assert m.sigma(xi, psi) >= math.sqrt(1.5) * lnF * (1.0 - 1e-12)
        assert lnF <= m.dlnG_bound(m.eps_thin(xi, psi)) * (1.0 + 1e-12)


def test_vacuum_vev() -> None:
    mu2, lam = -2.0, 0.5
    for xi in (-1e-3, -0.01, -0.03):
        pv = m.vacuum_vev(xi, mu2, lam, V0=0.3)
        g = m.F(xi, pv) * m.dV(pv, mu2, lam) - 2.0 * m.dF(xi, pv) * m.V(pv, mu2, lam, 0.3)
        assert abs(g) < 1e-12
    assert abs(m.vacuum_vev(-1e-12, mu2, lam, V0=0.3) / 2.0 - 1.0) < 1e-10


def test_screened_points_cannot_change_G() -> None:
    pts = m.scan()
    scr = [p for p in pts if p["cassini_ok"] and p["S"] < 0.5]
    assert len(scr) >= 3
    bound = m.dlnG_bound(0.5 / 3.0)
    assert all(p["abs_lnF"] <= bound for p in scr)
    assert all(p["abs_lnF"] <= m.dlnG_bound(p["eps"]) for p in pts)
    xm = m.xi_min_screen(sc1.sun_case(steps=2000).x_needed)
    assert 2e6 < xm < 4e6
    assert m.z_heavy(xm) > 1e10
