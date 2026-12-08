"""Physics tests for wave HC1 (03_lanes/observation/uet_horizon_capacity.py)."""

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


hc = load("observation/uet_horizon_capacity.py")
RNG = np.random.default_rng(1206)


def test_equation_of_state_formula_matches_density_derivative_at_random_points():
    # derivation check: w from Li's closed form against w from d ln rho_de / d ln a with the ODE
    for _ in range(25):
        omega, c = RNG.uniform(0.01, 0.99), RNG.uniform(0.5, 1.5)
        a, b = hc.w_de(omega, c), hc.w_from_density(0.0, omega, c)
        assert abs(a - b) < 1e-10 * max(1.0, abs(a))


def test_event_horizon_by_direct_integral_matches_li_closure():
    # independent second route: R_h from its definition against H R_h = c / sqrt(Omega)
    for _ in range(4):
        c, omega0 = RNG.uniform(0.7, 1.3), RNG.uniform(0.6, 0.75)
        om = hc.omega_path(c, omega0)
        for x in (0.0, -1.0):
            d = hc.horizon_direct(x, c, omega0)
            li = hc.horizon_li(x, om(x), omega0, c)
            assert abs(d - li) < 2e-6 * li


def test_horizon_rate_equals_numerical_derivative_of_the_definition():
    # identity dR_h/dt = H R_h - 1 against a finite difference of the direct integral (dt = dx/H)
    c, omega0, h = 0.9, 0.7, 2e-3
    om = hc.omega_path(c, omega0)
    num = (hc.horizon_direct(h, c, omega0) - hc.horizon_direct(-h, c, omega0)) / (2 * h) * hc.hubble(0.0, om(0.0), omega0)
    assert abs(num - hc.horizon_rate(om(0.0), c)) < 1e-5


def test_shrinking_horizon_is_the_same_as_phantom_energy():
    for _ in range(40):
        omega, c = RNG.uniform(0.01, 0.999), RNG.uniform(0.5, 1.5)
        assert np.sign(hc.horizon_rate(omega, c)) == np.sign(hc.w_de(omega, c) + 1.0)


def test_area_never_falls_only_for_c_at_least_one():
    grid = np.round(np.arange(0.90, 1.101, 0.01), 2)
    for omega0 in (0.65, 0.70, 0.73):
        assert hc.lowest_c_keeping_area(grid, omega0) == 1.0


def test_no_collapse_bound_is_c_squared_at_most_one():
    for _ in range(20):
        c = RNG.uniform(0.3, 2.0)
        assert abs(hc.capacity_ratio(c) - c**2) < 1e-12 * c**2


def test_c_equal_one_tends_to_de_sitter_through_the_general_path():
    om = hc.omega_path(1.0, 0.7)
    x = 11.0
    assert abs(hc.w_de(om(x), 1.0) + 1.0) < 1e-8
    assert abs(hc.horizon_rate(om(x), 1.0)) < 1e-8


def test_counting_all_energy_leaves_only_de_sitter():
    # all-energy version allows only H R_h <= 1; with c = 1 it fails at every Omega < 1
    for omega in (0.1, 0.5, 0.7, 0.99):
        assert hc.total_energy_bound(omega, 1.0) > 1.0


def test_reproduces_li_equation_29():
    # Li eq. 26-27 define w by fitting rho ~ a^{-3(1+w)} to second order, i.e. the mean w over [0, z]:
    # his z coefficient is half the instantaneous dw/dz
    w0, slope = hc.w_today_and_slope(1.0, 0.73)
    assert abs(w0 - (-0.903)) < 1e-3
    assert abs(slope / 2 - 0.104) < 5e-4
