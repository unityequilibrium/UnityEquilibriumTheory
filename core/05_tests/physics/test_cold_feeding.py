"""Physics tests for wave CF1 (core/03_lanes/persistence/uet_cold_feeding.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))

import uet_cold_feeding as cf  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(1207)


@pytest.mark.parametrize("i", range(20))
def test_enthalpy_is_first_law_heat_at_constant_pressure(i):
    """Second route: heat released cooling isobarically from T to 0, du + p dv per unit mass integrated."""
    kT = RNG.uniform(0.3, 10.0)
    unit = cf.K_B_KEV / (cf.MU * cf.M_P)
    # per unit mass: du = (3/2) k dT / (mu m_p), p dv = k dT / (mu m_p) at fixed p
    heat = quad(lambda t: (1.5 + 1.0) * unit, 0.0, kT, epsabs=0, epsrel=1e-13)[0]
    assert cf.enthalpy_per_mass(kT) == pytest.approx(heat, rel=1e-12)


@pytest.mark.parametrize("i", range(20))
def test_fraction_is_the_ratio_of_the_two_rates(i):
    p, l = 10 ** RNG.uniform(41, 47), 10 ** RNG.uniform(41, 46)
    kT, eta = RNG.uniform(0.3, 10.0), RNG.uniform(0.01, 1.4)
    assert cf.fraction_needed(p, l, kT, eta) == pytest.approx(cf.hole_rate(p, eta) / cf.cooling_rate(l, kT), rel=1e-12)


@pytest.mark.parametrize("i", range(20))
def test_fraction_does_not_depend_on_system_size(i):
    p, l, kT, eta = 1e44, 1e44, RNG.uniform(0.3, 10.0), 0.1
    s = 10 ** RNG.uniform(-4, 4)
    assert cf.fraction_needed(s * p, s * l, kT, eta) == pytest.approx(cf.fraction_needed(p, l, kT, eta), rel=1e-12)


def test_rest_mass_scale_of_the_fraction():
    """f = (5/2) kT / (mu m_p c^2 eta) at P = L_cool: 3 keV against 0.62 x 938.27 MeV."""
    expected = 2.5 * 3.0e-3 / (0.62 * 938.272 * 0.1)
    assert cf.fraction_needed(1e44, 1e44, 3.0, 0.1) == pytest.approx(expected, rel=2e-3)


def test_store_time_is_energy_over_power():
    t = cf.store_time_gyr(1e10, 1e44, 0.1)
    assert t * 1e9 * cf.YR * 1e44 == pytest.approx(0.1 * 1e10 * cf.M_SUN * cf.C**2, rel=1e-12)
