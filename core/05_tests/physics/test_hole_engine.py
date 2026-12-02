"""Physics tests for wave BH2 (03_lanes/persistence/uet_hole_engine.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import asin, e, pi, sqrt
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


hx = load("persistence/uet_hole_engine.py")
RNG = np.random.default_rng(22)


@pytest.mark.parametrize("m,chi", [tuple(p) for p in RNG.uniform([0.5, 0.05], [3.0, 0.97], size=(20, 2))])
def test_first_law_fixes_temperature_and_rotation(m, chi):
    j, h = chi * m * m, 1e-6
    ds_dm = (hx.entropy(m * (1 + h), j) - hx.entropy(m * (1 - h), j)) / (2 * h * m)
    ds_dj = (hx.entropy(m, j * (1 + h)) - hx.entropy(m, j * (1 - h))) / (2 * h * j)
    assert 1 / ds_dm == pytest.approx(hx.temperature(chi, m), rel=1e-6)
    assert -ds_dj / ds_dm == pytest.approx(hx.omega_h(chi, m), rel=1e-6)
    assert hx.entropy(m, j) == pytest.approx(4 * pi * hx.irreducible(m, chi) ** 2, rel=1e-12)


@pytest.mark.parametrize("g,chi,k", [tuple(p) for p in RNG.uniform([0.01, 0.1, 0.05], [1, 0.95, 0.95], size=(20, 3))])
def test_load_and_burn_add_up_to_the_rotational_work_and_burn_is_t_sigma(g, chi, k):
    w, t = hx.omega_h(chi), hx.temperature(chi)
    jdot = -g * (w - k * w)
    mdot = -hx.load_power(g, chi, k)  # all energy that leaves goes to the load
    h = 1e-5
    sdot = (hx.entropy(1 + h * mdot, chi + h * jdot) - hx.entropy(1 - h * mdot, chi - h * jdot)) / (2 * h)
    assert t * sdot == pytest.approx(hx.horizon_burn(g, chi, k), rel=1e-5)
    assert hx.load_power(g, chi, k) + hx.horizon_burn(g, chi, k) == pytest.approx(-jdot * w, rel=1e-12)
    assert hx.load_power(g, chi, k) / (-jdot * w) == pytest.approx(k, rel=1e-12)


def test_power_is_largest_at_matching_where_burn_equals_power():
    k = np.linspace(0.01, 0.99, 981)
    p = np.array([hx.load_power(0.3, 0.8, x) for x in k])
    assert k[np.argmax(p)] == pytest.approx(0.5, abs=2e-3)
    assert hx.load_power(0.3, 0.8, 0.5) == pytest.approx(hx.horizon_burn(0.3, 0.8, 0.5), rel=1e-12)


@pytest.mark.parametrize("chi", [0.3, 0.7, 0.95])
@pytest.mark.parametrize("k", [0.2, 0.5, 0.8, 1.0])
def test_closed_form_of_the_emptied_mass_matches_the_trajectory(chi, k):
    m, s = hx.emptying_ode(chi, k)
    assert hx.final_mass(chi, k) == pytest.approx(m, rel=1e-9)
    s0 = hx.entropy(1.0, chi)
    if k == 1.0:
        assert m == pytest.approx(hx.irreducible(1.0, chi), rel=1e-9) and s == pytest.approx(s0, rel=1e-8)
    else:
        assert s > s0  # power costs area


def test_matched_limits():
    for chi in (0.2, 0.6, 1.0):
        assert hx.final_mass(chi, 0.5) == pytest.approx(hx.final_mass_matched(chi), rel=1e-10)
    out = 1 - hx.final_mass(1.0, 0.5)
    assert out == pytest.approx(1 - e**0.25 / sqrt(2), rel=1e-9) and out == pytest.approx(0.09206, abs=5e-6)
    assert hx.store_fraction(1.0) == pytest.approx(1 - 1 / sqrt(2), rel=1e-12)
    assert out / hx.store_fraction(1.0) == pytest.approx(0.3143, abs=1e-4)
    assert 1 - hx.final_mass(1.0, 1 - 1e-6) == pytest.approx(hx.store_fraction(1.0), rel=1e-3)
    assert hx.final_mass(1.0, 0.5) ** 2 / hx.irreducible(1.0, 1.0) ** 2 == pytest.approx(sqrt(e), rel=1e-9)


@pytest.mark.parametrize("chi", [0.0, 0.3, 0.7, 0.95])
def test_last_stable_orbit_is_the_energy_minimum_and_orbits_obey_de_is_omega_dl(chi):
    r0 = hx.isco(chi)
    es = [hx.orbit(r0 * (1 + d), chi)[0] for d in (-1e-2, 0, 1e-2)]
    ls = [hx.orbit(r0 * (1 + d), chi)[1] for d in (-1e-2, 0, 1e-2)]
    assert es[1] < min(es[0], es[2]) and ls[1] < min(ls[0], ls[2])
    r, h = 2 * r0, 1e-4
    de = hx.orbit(r + h, chi)[0] - hx.orbit(r - h, chi)[0]
    dl = hx.orbit(r + h, chi)[1] - hx.orbit(r - h, chi)[1]
    assert de / dl == pytest.approx(1 / (r**1.5 + chi), rel=1e-6)


@pytest.mark.parametrize("chi", [0.0, 0.1, 0.5, 0.9, 0.99])
def test_split_of_a_unit_of_rest_mass(chi):
    rad, stored, locked = hx.split(chi)
    assert rad + stored + locked == pytest.approx(1.0, rel=1e-12)
    assert hx.heat_per_rest_mass(chi) > 0 and locked > 0 and stored >= -1e-12
    en, ell = hx.orbit(hx.isco(chi), chi)
    h = 1e-6  # finite step of the hole itself
    up = hx.irreducible(1 + h * en, (chi + h * ell) / (1 + h * en) ** 2)
    assert (up - hx.irreducible(1.0, chi)) / h == pytest.approx(locked, rel=2e-3)


def test_known_ends():
    assert hx.split(0.0)[0] == pytest.approx(1 - sqrt(8 / 9), rel=1e-12)
    assert hx.split(0.0)[1] == pytest.approx(0.0, abs=1e-12)
    en, _ = hx.orbit(hx.isco(1 - 1e-12), 1 - 1e-12)
    assert en == pytest.approx(1 / sqrt(3), rel=1e-3)
    assert hx.heat_per_rest_mass(1 - 1e-12) == pytest.approx(0.0, abs=1e-3)


def test_filling_from_zero_to_full_spin():
    m, m0 = hx.fill(1 - 1e-10)
    assert m == pytest.approx(sqrt(6), rel=1e-3)
    assert m0 == pytest.approx(3 * (asin(sqrt(2 / 3)) - asin(1 / 3)), rel=2e-3)  # Bardeen 1970
    total = 1 + m0
    radiated, kept, locked = (total - m) / total, m * hx.store_fraction(1.0) / total, m / sqrt(2) / total
    assert (radiated, kept, locked) == pytest.approx((0.139, 0.252, 0.609), abs=1.5e-3)
    assert m * (1 - hx.final_mass(1.0, 0.5)) / total == pytest.approx(0.079, abs=1e-3)
    for chi in (0.3, 0.8):
        m, m0 = hx.fill(chi)
        assert 1 < m < 1 + m0  # some rest mass is always radiated
