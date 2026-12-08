"""Physics tests for wave HB1 (03_lanes/observation/uet_house_birth.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


hb = load("observation/uet_house_birth.py")
RNG = np.random.default_rng(1205)


# 1 birth ---------------------------------------------------------------------------------------------------------------------
def test_growth_rate_matches_formula_at_random_points():
    for _ in range(25):
        r, s = RNG.uniform(0.1, 20), RNG.uniform(0.5, 20)
        assert abs(hb.growth_rate(r, s) - max(hb.growth_rate_formula(r, s), -hb.B)) < 1e-10 * max(1, abs(hb.growth_rate(r, s)))


def test_birth_at_r_equal_one_through_the_general_path():
    assert hb.growth_rate(0.999) < 0 < hb.growth_rate(1.001)
    from scipy.optimize import brentq
    assert abs(brentq(hb.growth_rate, 0.5, 2.0, xtol=1e-14) - 1.0) < 1e-10


def test_ripple_fades_below_and_grows_into_rolls_above():
    v, _ = hb.settle(0.8, t_end=200)
    assert np.max(np.abs(v)) < 1e-8
    for r in (1.5, 4.0, 15.0):
        v, _ = hb.settle(r)
        assert np.allclose(np.abs(v), hb.steady_rolls(r), rtol=1e-6)


# 2 heat through ------------------------------------------------------------------------------------------------------------
def test_heat_through_rises_after_birth_and_matches_steady_rolls():
    _, nu_below = hb.settle(0.8, t_end=200)
    assert abs(nu_below - 1) < 1e-8
    for r in (1.5, 4.0, 15.0):
        _, nu = hb.settle(r)
        assert abs(nu - (1 + 2 * (r - 1) / r)) < 1e-6
        assert nu > 1


def test_roll_strength_goes_as_square_root_and_heat_as_linear_just_above_birth():
    eps = np.array([1e-4, 4e-4, 1.6e-3])
    amp = np.array([hb.steady_rolls(1 + e)[0] for e in eps])
    nu1 = np.array([hb.nusselt(hb.steady_rolls(1 + e)[2], 1 + e) - 1 for e in eps])
    assert abs(np.polyfit(np.log(eps), np.log(amp), 1)[0] - 0.5) < 1e-6
    assert abs(np.polyfit(np.log(eps), np.log(nu1), 1)[0] - 1.0) < 1e-3


# 4 critical number ---------------------------------------------------------------------------------------------------------
def test_free_free_critical_rayleigh_is_27_pi4_over_4():
    ra, a2 = hb.critical_rayleigh_free_free()
    assert abs(ra - 27 * np.pi ** 4 / 4) < 1e-8 and abs(ra - 657.51) < 0.01
    assert abs(a2 - 0.5) < 1e-5


# 5 end of steadiness ----------------------------------------------------------------------------------------------------------
def test_rolls_lose_stability_at_lorenz_eq34():
    from scipy.optimize import brentq
    r_num = brentq(hb.rolls_stability, 5, 40, xtol=1e-12)
    assert abs(r_num - hb.hopf_r()) < 1e-8 and abs(hb.hopf_r() - 470 / 19) < 1e-12
