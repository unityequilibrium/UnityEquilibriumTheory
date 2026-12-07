"""Physics tests for the T045 estimator (03_lanes/persistence/t045_bubble_only_balance.py); no data are read."""

from __future__ import annotations

import importlib.util
import math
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


t45 = load("persistence/t045_bubble_only_balance.py")
eh = load("persistence/uet_bubble_heating.py")


@pytest.mark.parametrize("kT,c_l", [(1.0, 1.0), (2.5, 1.0), (5.0, 2.0), (8.0, 1.0)])
def test_cooling_pressure_gives_back_the_cooling_time(kT, c_l):
    """Identity: the gas pressure built from t_cool = 7.7 Gyr has that cooling time, t = (3/2) n kT / (n_e n_H Lambda)."""
    p = t45.cooling_pressure(kT, c_l)
    n_e = p / (1.92 * kT * t45.KEV)
    lam = c_l * 1.42e-27 * 1.2 * 1.33 * math.sqrt(kT * t45.K_PER_KEV)
    t = 1.5 * 1.92 * n_e * kT * t45.KEV / (n_e * (n_e / 1.2) * lam)
    assert abs(t / t45.T_COOL - 1.0) < 1e-12


def test_free_free_pressure_scales_as_t_to_three_halves():
    """Known limit: free-free cooling (Lambda ~ T^1/2) at fixed t_cool gives p ~ T^(3/2)."""
    r = t45.cooling_pressure(8.0, 1.0) / t45.cooling_pressure(2.0, 1.0)
    assert abs(r - 4.0**1.5) < 1e-9


@pytest.mark.parametrize("ratio", [0.05, 0.3, 0.9])
def test_release_fraction_matches_eh1_closed_form(ratio):
    """Second route: one cavity at pressure p_i with p_cool = ratio p_i gives EH1's 1 - ratio^(1/4)."""
    kT = 3.0
    p_cool = t45.cooling_pressure(kT, 1.0)
    p_i = p_cool / ratio
    a = b = 10.0
    vol = 4.0 / 3.0 * math.pi * a * b**2 * t45.KPC**3
    sys_row = {"kT": kT, "cav": [{"a": a, "b": b, "pV": p_i * vol / 1e58}]}
    beta = 2.0 / 3.0
    x0 = 0.1
    x = math.sqrt((ratio ** (-1.0 / (1.5 * beta))) * (1 + x0**2) - 1)
    assert abs(t45.release_fraction(sys_row, 1.0, 1.0) - (1 - ratio**0.25)) < 1e-12
    assert abs(eh.released_inside(x, x0, beta) - (1 - ratio**0.25)) < 1e-12


def test_cavity_beyond_the_cooling_pressure_releases_nothing():
    kT = 3.0
    p_cool = t45.cooling_pressure(kT, 1.0)
    vol = 4.0 / 3.0 * math.pi * 1000.0 * t45.KPC**3
    sys_row = {"kT": kT, "cav": [{"a": 10.0, "b": 10.0, "pV": 0.5 * p_cool * vol / 1e58}]}
    assert t45.release_fraction(sys_row, 1.0, 1.0) == 0.0
    assert np.isfinite(t45.release_fraction(sys_row, 0.5, 1.0))
