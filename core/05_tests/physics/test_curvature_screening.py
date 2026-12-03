"""Wave SC1: can the parent action's xi_c psi^2 R term screen psi in the Sun?

(a) Derivation check: the full nonlinear shooting solution (charge) equals the uniform-sphere formula
    S(x) = 3 (1 - tanh x / x) / x^2 at 20 random x in (0.05, 30) when xi psi is small.
(b) Known limits through the general path: (1 - S)/x^2 -> 2/5 for x << 1, and S x^2 / 3 -> 1 - 1/x for x >> 1.
(c) Derivation check, any profile: the central field drop equals |xi| kappa int rho r dr / D to first order, for two
    non-uniform profiles, with the residual falling as xi^2 (second order).
(d) Identity: for any xi_c < 0 with F > 0, x^2 <= sqrt(6/F) (GM/Rc^2)/(2 psi_inf), with equality at
    F = 6 xi^2 psi^2.
(e) Physics: at Ye's point (xi_c = -10^-2.8, xi psi_i^2 = -0.05) the Sun is unscreened (1 - S < 1e-7), |gamma - 1|
    stays above 10 times the Cassini bound, no xi_c could screen the Sun at this psi (x_max < 1e-2), and screening
    would need psi_inf < 1e-6; the shooting converges in its tolerance.
"""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_curvature_screening")


def _xi_for(x: float) -> float:
    return -x * x / (6.0 * m.PHI_SUN)


@pytest.mark.parametrize("seed", range(20))
def test_uniform_sphere_formula(seed: int) -> None:
    x = float(np.random.default_rng(27000 + seed).uniform(0.05, 30.0))
    xi = _xi_for(x)
    psi = 1e-8 / abs(xi)
    c = m.charge(xi, psi)
    assert abs(c.S / m.s_linear(m.x_param(xi, psi)) - 1.0) < 1e-8


def test_small_x_limit() -> None:
    for x in (1e-3, 3e-3, 1e-2):
        xi = _xi_for(x)
        c = m.charge(xi, 1e-8 / abs(xi))
        assert abs((1.0 - c.S) / x ** 2 / 0.4 - 1.0) < 1e-3


def test_large_x_limit() -> None:
    for x in (50.0, 100.0, 200.0):
        xi = _xi_for(x)
        c = m.charge(xi, 1e-8 / abs(xi))
        assert abs(c.S * x * x / 3.0 / (1.0 - 1.0 / x) - 1.0) < 1e-6


@pytest.mark.parametrize("profile", [lambda r: 1.0 - r * r, lambda r: math.exp(-5.0 * r)])
def test_first_order_drop_any_profile(profile) -> None:
    res = []
    for k in (1e-3, 2.5e-4):
        xi = -k / (6.0 * m.PHI_SUN)
        psi = 1e-8 / abs(xi)
        c = m.charge(xi, psi, profile=profile)
        drop = 1.0 - c.psi_centre / psi
        res.append(abs(drop / m.first_order_drop(xi, psi, m.PHI_SUN, profile) - 1.0))
    assert res[0] < 1e-3
    assert 3.0 < res[0] / res[1] < 5.0     # residual is second order in xi


def test_bound_over_xi() -> None:
    rng = np.random.default_rng(27100)
    for psi in (1e-4, 0.1, 5.0):
        for _ in range(20):
            xi = -float(rng.uniform(0.0, 0.99)) / psi ** 2
            assert m.x_param(xi, psi) <= m.x_max(psi, m.F(xi, psi)) * (1.0 + 1e-12)
    psi = 1e-3
    xi = (psi ** 2 - math.sqrt(psi ** 4 + 24.0 * psi ** 2)) / (12.0 * psi ** 2)   # F = 6 xi^2 psi^2
    assert abs(m.x_param(xi, psi) / m.x_max(psi, m.F(xi, psi)) - 1.0) < 1e-12


def test_sun_at_ye_point() -> None:
    c = m.sun_case(steps=2000)
    assert 1.0 - c.S < 1e-7
    assert abs(c.gamma_screened) > 10.0 * m.CASSINI_GAMMA
    assert c.x_max_any_xi < 1e-2
    assert c.psi_max_for_cassini < 1e-6
    full = m.charge(c.xi, c.psi_today)
    assert abs(full.S - c.S) < 1e-8
    assert abs(m.charge(c.xi, c.psi_today, rtol=1e-9).S - full.S) < 1e-9
