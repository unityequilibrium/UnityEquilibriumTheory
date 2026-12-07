"""Physics tests for wave DE1 (core/03_lanes/persistence/uet_nucleus_light.py)."""

from __future__ import annotations

import sys
from math import pi, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))

import uet_nucleus_light as nl  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(101207)


@pytest.mark.parametrize("delta", list(nl.XY12))
def test_efficiency_rises_with_accretion_rate_and_pieces_meet(delta):
    grid = np.logspace(-8, -1.5, 400)
    eps = np.array([nl.efficiency(m, delta) for m in grid])
    assert np.all(np.diff(eps) > -0.04 * eps[:-1])  # rises, allowing the table's 4% rounding at the joins
    for top, _, _ in nl.XY12[delta][:-1]:
        assert nl.efficiency(top * (1 + 1e-12), delta) == pytest.approx(nl.efficiency(top, delta), rel=0.04)


@pytest.mark.parametrize("i", range(20))
def test_disc_nucleus_is_at_least_fourteen_times_brighter_than_mad(i):
    p, m, d = 10 ** RNG.uniform(42, 46.5), 10 ** RNG.uniform(8, 10.5), list(nl.XY12)[i % 4]
    ratio = nl.jet_scenario_luminosity(p, 0.1, m, d) / nl.jet_scenario_luminosity(p, 1.4, m, d)
    assert ratio >= 14.0 * (1 - 0.04)


@pytest.mark.parametrize("i", range(20))
def test_horizon_rate_uses_the_schwarzschild_radius(i):
    m, rb = 10 ** RNG.uniform(8, 10), 10 ** RNG.uniform(-3, -1)
    r_s_cm = 2 * 6.674e-8 * m * 1.989e33 / nl.C**2
    r_s_kpc = r_s_cm / 3.0857e21
    expected = (10 * r_s_kpc / rb) ** 0.5
    assert nl.horizon_rate_from_bondi(1.0, rb, m) == pytest.approx(expected, rel=2e-3)


@pytest.mark.parametrize("i", range(20))
def test_toomre_disc_mass_is_the_integral_of_the_marginal_surface_density(i):
    c_s, m, r = RNG.uniform(3, 30), 10 ** RNG.uniform(8, 10), 10 ** RNG.uniform(-3, 0)
    sigma = lambda x: c_s * sqrt(nl.G_KPC * m / x**3) / (pi * nl.G_KPC)
    mass = quad(lambda x: 2 * pi * x * sigma(x), 0.0, r, epsabs=0, epsrel=1e-12, limit=200)[0]
    assert nl.toomre_disc_mass(c_s, m, r) == pytest.approx(mass, rel=1e-9)
