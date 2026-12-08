"""Physics tests for wave LS1 (core/03_lanes/persistence/uet_last_step.py)."""

from __future__ import annotations

import sys
from math import pi, sqrt
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))

import uet_last_step as ls  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(81207)


def _disc(q, r, m):
    omega0 = sqrt(ls.G_CGS * m * ls.M_SUN / r**3)
    return lambda x: omega0 * (x / r) ** (-q)


@pytest.mark.parametrize("i", range(20))
def test_toomre_surface_density_gives_q_critical(i):
    q, c, qc = RNG.uniform(0.5, 1.9), RNG.uniform(1, 30), RNG.uniform(0.5, 2)
    omega = 10 ** RNG.uniform(-15, -11)
    sig = ls.sigma_toomre(c, omega, q, qc)
    kappa = sqrt(2 * (2 - q)) * omega
    assert c * ls.KM * kappa / (pi * ls.G_CGS * sig) == pytest.approx(qc, rel=1e-13)


@pytest.mark.parametrize("i", range(20))
def test_ceiling_from_the_angular_momentum_flux(i):
    """Second route: Mdot = torque / j with the torque 2 pi r^3 nu Sigma |dOmega/dr| from a numerical derivative."""
    q, c, a = RNG.uniform(0.5, 1.9), RNG.uniform(1, 30), 10 ** RNG.uniform(-3, 0)
    r, m = 10 ** RNG.uniform(-1, 2) * ls.PC, 10 ** RNG.uniform(7, 10)
    om = _disc(q, r, m)
    h = 1e-5 * r
    domega = (om(r + h) - om(r - h)) / (2 * h)
    sigma = ls.sigma_toomre(c, om(r), q)
    nu = a * (c * ls.KM) ** 2 / om(r)
    mdot = 2 * pi * r**3 * nu * sigma * abs(domega) / (r * r * om(r))
    assert ls.mdot_max(a, c, q) == pytest.approx(mdot, rel=1e-8)


def test_kepler_ceiling_is_three_alpha_cs_cubed_over_g():
    assert ls.mdot_max(0.01, 10.0) == pytest.approx(3 * 0.01 * (10 * ls.KM) ** 3 / ls.G_CGS, rel=1e-14)


@pytest.mark.parametrize("i", range(20))
def test_viscous_time_is_r_squared_over_nu(i):
    r_pc, m, c, a = 10 ** RNG.uniform(-1, 2), 10 ** RNG.uniform(7, 10), RNG.uniform(1, 30), 10 ** RNG.uniform(-3, 0)
    r = r_pc * ls.PC
    omega = sqrt(ls.G_CGS * m * ls.M_SUN / r**3)
    nu = a * (c * ls.KM) ** 2 / omega
    assert ls.viscous_time_yr(r_pc, m, c, a) == pytest.approx(r * r / nu / ls.YR, rel=1e-12)


@pytest.mark.parametrize("i", range(20))
def test_alpha_needed_inverts_the_ceiling(i):
    mdot, c, q = 10 ** RNG.uniform(-5, 1), RNG.uniform(1, 30), RNG.uniform(0.5, 1.9)
    a = ls.alpha_needed(mdot, c, q)
    assert ls.msun_per_yr(ls.mdot_max(a, c, q)) == pytest.approx(mdot, rel=1e-12)
