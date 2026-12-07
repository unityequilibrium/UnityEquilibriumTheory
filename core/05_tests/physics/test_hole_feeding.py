"""Physics tests for wave JF1 (03_lanes/persistence/uet_hole_feeding.py); no data are read."""

from __future__ import annotations

import importlib.util
import sys
from math import pi, sqrt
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


hf = load("persistence/uet_hole_feeding.py")
RNG = np.random.default_rng(15)
POINTS = [tuple(p) for p in RNG.uniform([-3.0, 0.3, 7.5], [0.0, 10.0, 10.5], size=(20, 3))]


@pytest.mark.parametrize("log_n,kT,log_m", POINTS)
def test_rate_scales_as_m2_n_t_minus_three_halves(log_n, kT, log_m):
    """Derivation check: Mdot_B = coefficient x n_e (kT)^-3/2 (M/1e9)^2 at 20 random points."""
    n, m = 10**log_n, 10**log_m
    ref = hf.rate_coefficient() * n * kT**-1.5 * (m / 1e9) ** 2
    assert abs(hf.bondi_rate(n, kT, m) * hf.YR / hf.M_SUN / ref - 1.0) < 1e-12


@pytest.mark.parametrize("log_n,kT,log_m", POINTS[:8])
def test_rate_equals_flux_through_bondi_radius(log_n, kT, log_m):
    """Second route: Mdot_B = pi lambda R_B^2 rho c_s, since R_B = 2 G M / c_s^2."""
    n, m = 10**log_n, 10**log_m
    rb = hf.bondi_radius_kpc(kT, m) * hf.KPC
    flux = pi * hf.LAMBDA * rb**2 * hf.MU_E * hf.M_P * n * sqrt(hf.sound_speed2(kT))
    assert abs(hf.bondi_rate(n, kT, m) / flux - 1.0) < 1e-12


def test_coefficients_match_rafferty_eqs_6_and_7():
    """Known published forms (Rafferty et al. 2006 eqs. 6-7: 0.012 M_sun/yr, 0.031 kpc) within the mu/rho conventions."""
    assert abs(hf.rate_coefficient() / 0.012 - 1.0) < 0.12
    assert abs(hf.radius_coefficient() / 0.031 - 1.0) < 0.10


def test_efficiency_inverts_the_rate_and_classes_follow_thresholds():
    n, kT, m = 0.1, 1.0, 3e9
    p = 1e44
    eta = hf.efficiency(p, n, kT, m)
    assert abs(eta * hf.bondi_rate(n, kT, m) * hf.C**2 / p - 1.0) < 1e-12
    assert hf.feeding_class(0.5) == "hot gas pays"
    assert hf.feeding_class(1.2) == "needs spin draw"
    assert hf.feeding_class(2.0) == "hot gas cannot pay"
    assert abs(hf.spin_half_time_gyr(1e9, 1e45) - 0.090 * 1.989e33 * hf.C**2 * 1e9 / 1e45 / 3.156e16) < 1e-9
