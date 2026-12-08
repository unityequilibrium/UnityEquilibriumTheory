"""Estimator checks for T043 on synthetic stars; the catalogue is never opened here."""

import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

SPEC = importlib.util.spec_from_file_location(
    "t043", Path(__file__).resolve().parents[2] / "03_lanes/persistence/t043_white_dwarf_40pc_slope.py")
t043 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(t043)
pytestmark = pytest.mark.physics


def draw(slope, n, seed, low=6.0, high=13.5):
    u, a, w = np.random.default_rng(seed).random(n), slope * math.log(10), high - low
    return low + np.log1p(u * np.expm1(a * w)) / a


def test_sun_has_its_bolometric_magnitude():
    logg_sun = math.log10(6.67430e-8 * 1.98841e33 / 6.957e10**2)
    assert t043.bolometric_magnitude(5772.0, logg_sun, 1.0) == pytest.approx(4.74, abs=1e-3)


@pytest.mark.parametrize("a", [-1.5, -0.2, 1e-7, 1e-4, 0.2, 2 / 7 * math.log(10), 2.0])
def test_truncated_moments_match_quadrature(a):
    w = 7.5
    z0, z1, z2 = (quad(lambda x: x**k * math.exp(a * x), 0, w, epsabs=1e-13, epsrel=1e-12)[0] for k in range(3))
    mean, var = t043.mean_and_variance(a, w)
    assert mean == pytest.approx(z1 / z0, rel=1e-6)
    assert var == pytest.approx(z2 / z0 - (z1 / z0) ** 2, rel=1e-6)


@pytest.mark.parametrize("slope", [-0.1, 0.15, 2 / 7, 0.5])
@pytest.mark.parametrize("n", [10_000, 1_000_000])
def test_slope_is_recovered_and_converges(slope, n):
    s, sigma = t043.ml_slope(draw(slope, n, 5), 6.0, 13.5)
    assert abs(s - slope) < 4 * sigma
    per_star = math.sqrt(t043.mean_and_variance(slope * math.log(10), 7.5)[1])
    assert sigma * math.sqrt(n) == pytest.approx(1 / (math.log(10) * per_star), rel=0.1)


def test_fisher_error_matches_scatter():
    fits = [t043.ml_slope(draw(2 / 7, 200, 100 + i), 6.0, 13.5) for i in range(400)]
    assert np.std([f[0] for f in fits]) == pytest.approx(np.mean([f[1] for f in fits]), rel=0.15)


def test_prediction_is_mestel_two_sevenths():
    assert t043.predicted_slope() == pytest.approx(2 / 7, rel=1e-12)
