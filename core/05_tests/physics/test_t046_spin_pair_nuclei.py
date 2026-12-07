"""Physics tests for the T046 estimator (03_lanes/persistence/t046_spin_pair_nuclei.py); no data are read."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import t046_spin_pair_nuclei as t46  # noqa: E402
import uet_nucleus_light as nl  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(461207)


@pytest.mark.parametrize("z", list(RNG.uniform(0.005, 0.6, 20)))
def test_luminosity_distance_matches_an_adaptive_integral(z):
    integral = quad(lambda x: 1.0 / np.sqrt(0.3 * (1 + x) ** 3 + 0.7), 0.0, z, epsabs=0, epsrel=1e-12)[0]
    assert t46.luminosity_distance_cm(z) == pytest.approx((1 + z) * 2.998e5 / 70.0 * integral * t46.MPC, rel=1e-10)


@pytest.mark.parametrize("z", [1e-4, 3e-4])
def test_luminosity_distance_is_hubble_law_at_small_redshift(z):
    q0 = 0.5 * 0.3 - 0.7  # deceleration parameter
    expected = 2.998e5 * z / 70.0 * (1 + 0.5 * (1 - q0) * z) * t46.MPC
    assert t46.luminosity_distance_cm(z) == pytest.approx(expected, rel=1e-6)


@pytest.mark.parametrize("i", range(20))
def test_mad_floor_is_the_dimmest_model_and_scales_with_power(i):
    p, m = 10 ** RNG.uniform(43, 46), 10 ** RNG.uniform(8.5, 10.5)
    floor = t46.mad_floor(p, m)
    assert all(floor <= nl.jet_scenario_luminosity(p, 1.4, m, d) for d in nl.XY12)
    # L = eps(mdot) P / 1.4 with eps rising in mdot: doubling P more than doubles the floor (or keeps it linear)
    assert t46.mad_floor(2 * p, m) >= 2 * floor * (1 - 0.04)
