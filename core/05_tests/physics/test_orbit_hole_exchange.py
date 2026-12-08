"""Physics tests for wave BH1 (03_lanes/persistence/uet_orbit_hole_exchange.py)."""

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


bh = load("persistence/uet_orbit_hole_exchange.py")
d18 = load("persistence/uet_tidal_settling.py")
tb = load("open_system/uet_horizon_ledger.py")
RNG = np.random.default_rng(2)


# 1 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("mass", [0.5, 1.0, 3.0])
def test_static_odd_solution_is_r_cubed(mass):
    for r_end in (10.0 * mass, 50.0 * mass):
        psi, dpsi = bh.static_growth(bh.regge_wheeler_potential, mass, r_end)
        assert psi == pytest.approx((r_end / (2 * mass)) ** 3, rel=1e-6)
        assert dpsi == pytest.approx(3 * psi / r_end, rel=1e-6)


@pytest.mark.parametrize("potential", [bh.regge_wheeler_potential, bh.zerilli_potential])
@pytest.mark.parametrize("mass", [0.5, 1.0])
def test_horizon_value_is_eight_m_cubed_in_both_parities(potential, mass):
    assert bh.horizon_over_cubic(potential, mass, 400.0 * mass) == pytest.approx(8 * mass**3, rel=1e-5)


def test_power_coefficient_is_the_published_sixteen_over_fortyfive():
    ratio = bh.horizon_over_cubic(bh.zerilli_potential, 1.0, 400.0)
    assert bh.power_coefficient(ratio) == pytest.approx(16 / 45, rel=2e-5)  # Poisson 2004
    assert bh.horizon_power(1.0, 2.0) == pytest.approx(64 * 16 / 45)


@pytest.mark.parametrize("potential", [bh.regge_wheeler_potential, bh.zerilli_potential])
def test_absorption_probability_tends_to_the_matching_law(potential):
    ratio = [bh.absorption_probability(w, 1.0, potential) / (256 / 225 * w**6) for w in (0.02, 0.01, 0.005)]
    err = np.abs(np.array(ratio) - 1)
    assert np.all(np.diff(err) < 0) and err[-1] < 0.06
    assert np.all(np.abs(np.log2(err[:-1] / err[1:]) - 1) < 0.35)  # first order in M w


def test_absorption_is_the_same_in_both_parities():
    for w in (0.05, 0.1):
        a, b = (bh.absorption_probability(w, 1.0, p) for p in (bh.regge_wheeler_potential, bh.zerilli_potential))
        assert a == pytest.approx(b, rel=1e-5, abs=0)
        assert 0 < a < 1


# 2 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("amp,om", [tuple(p) for p in RNG.uniform([0.2, 0.02], [2.0, 0.2], size=(5, 2))])
def test_mean_expansion_is_shear_over_surface_gravity(amp, om):
    kappa, t_end = 0.25, 2 * pi / om * 40
    got = bh.mean_expansion(lambda v: amp * np.sin(om * v) ** 2, kappa, t_end)
    assert got == pytest.approx(0.5 * amp / kappa, rel=2e-2)


def test_shear_burn_in_the_tb1_ledger_is_the_same_number():
    # TB1: delta A / 4G = 2 pi K_sigma, K_sigma = (1/8 pi G) int lam sigma_affine^2 dlam. With lam = exp(kappa v) and
    # sigma_affine = sigma_killing / (kappa lam) this is (1/(8 pi G kappa^2)) int sigma_killing^2 kappa dv.
    g, kappa = 1e-8, 0.25
    s2 = lambda x: g * np.exp(-0.5 * ((x - 5.0) / 0.5) ** 2)  # noqa: E731
    area = tb.area_entropy(g, lambda x: 0.0, s2, 12.0)
    k = tb.flux_boost_energy(s2, 12.0) / (8 * pi * g)
    assert area == pytest.approx(2 * pi * k, rel=3e-6)
    v = np.linspace(np.log(1e-3) / kappa, np.log(12.0) / kappa, 200001)
    lam = np.exp(kappa * v)
    sk2 = np.array([s2(x) for x in lam]) * (kappa * lam) ** 2  # Killing-time shear squared
    power = np.sum(0.5 * (sk2[1:] + sk2[:-1]) * np.diff(v)) / (8 * pi * g)  # int P dv per area
    assert 2 * pi / kappa * power == pytest.approx(area, rel=1e-5)  # energy / T_H with T_H = kappa / 2 pi


@pytest.mark.parametrize("mass", [0.7, 1.0, 5.0])
def test_first_law_of_the_hole(mass):
    h = 1e-6 * mass
    s = lambda m: 4 * pi * m * m  # noqa: E731
    assert (s(mass + h) - s(mass - h)) / (2 * h) == pytest.approx(bh.area_entropy_rate(1.0, mass), rel=1e-8)


# 3 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("m,mass,v", [tuple(p) for p in RNG.uniform([1e-4, 0.5, 0.05], [1e-2, 3.0, 0.35], size=(20, 3))])
def test_d18_resistance_gives_the_hole_power_and_share(m, mass, v):
    r, omega = mass / v**2, v**3 / mass
    # D18 code with G: a = r, omega_spin = 0, tidal source m; orbit frequency from total mass
    a = r * d18.G  # choose SI-like numbers so that G M / a^3 scales out
    f_d18 = d18.flex_rate(a, 0.0, 0.0, m, mass - m)
    n2 = d18.G * mass / a**3
    f_units = f_d18 / ((d18.G / a**3) ** 2 * n2)  # = 18 m^2
    assert f_units == pytest.approx(18 * m**2, rel=1e-8)
    p_hole = bh.horizon_power(bh.tidal_rate_squared(m, r, omega), mass)
    assert p_hole == pytest.approx(32 / 5 * (m / mass) ** 2 * v**18, rel=1e-10)
    assert p_hole / bh.wave_power(m, mass, v) == pytest.approx(bh.hole_share(v), rel=1e-10)


def test_life_shortening_closed_form():
    err = []
    for v0 in (0.2, 0.1, 0.05):
        full = 1 - bh.life(v0, 0.4, bh.hole_share) / bh.life(v0, 0.4, lambda v: 0.0)
        err.append(abs(full / bh.life_shortening(v0, 0.4) - 1))
    assert err[0] > err[1] > err[2] and err[2] < 2e-3


# 4 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("chi", [0.1, 0.5, 0.9, 0.99])
def test_the_hole_gives_below_corotation_and_takes_above(chi):
    v = bh.corotation_speed(chi)
    assert v**3 == pytest.approx(bh.horizon_angular_velocity(chi), rel=1e-12)
    assert bh.spin_share(v, chi) == pytest.approx(0.0, abs=1e-15)
    assert bh.spin_share(0.9 * v, chi) < 0 < bh.spin_share(1.1 * v, chi)


@pytest.mark.parametrize("v", [0.05, 0.1, 0.3])
def test_spin_share_reduces_to_the_perturbation_result(v):
    assert bh.spin_share(v, 0.0) == pytest.approx(bh.hole_share(v), rel=1e-12)


@pytest.mark.parametrize("chi", [0.0, 0.2, 0.5, 0.8, 0.95])
def test_spin_factor_comes_out_of_the_low_frequency_absorption(chi):
    # the gravitational field of a slow orbit is absorbed as an m = 2 wave at w = 2 Omega; compare the spin dependence
    omega_h = bh.horizon_angular_velocity(chi)
    r_plus = 1 + sqrt(1 - chi**2)
    if chi == 0:
        for w in (1e-3, 1e-4):
            assert bh.kerr_absorption(w, 0.0) == pytest.approx(256 / 225 * w**6, rel=5 * (4 * w) ** 2, abs=0)
        return
    w = 1e-5 * omega_h
    ratio = bh.kerr_absorption(w, chi) / (256 / 225 * w**5)
    v = (w / 2) ** (1 / 3)
    assert ratio == pytest.approx((1 + 3 * chi**2) * (w - 2 * omega_h) * r_plus / 2, rel=1e-4)
    share = bh.spin_share(v, chi) / v**5
    assert share / ratio == pytest.approx((1 / 4) * (-chi + 2 * r_plus * v**3) / ((w - 2 * omega_h) * r_plus / 2), rel=1e-4)
    assert share < 0 and ratio < 0


def test_a_spinning_hole_lengthens_the_orbit():
    with_spin = bh.life(0.1, 0.3, lambda v: bh.spin_share(v, 0.7))
    alone = bh.life(0.1, 0.3, lambda v: 0.0)
    taken = bh.life(0.1, 0.3, bh.hole_share)
    assert taken < alone < with_spin


# 5 --------------------------------------------------------------------------------------------------------------------
def test_dissipation_number_of_a_hole_is_one_sixtieth():
    d = bh.dissipation_number_per_radius()
    assert d == pytest.approx(1 / 60, rel=1e-12)
    mass = 1.7
    assert bh.lag_power(d * 2 * mass, 2 * mass, 3.0) == pytest.approx(bh.horizon_power(3.0, mass), rel=1e-12)


def test_lag_power_is_the_work_on_a_lagging_quadrupole():
    # Q = -lambda (E - Dt Edot), lambda = 2 k2 R^5 / 3; mean absorbed power = -<E Qdot>/2 over a cycle
    k2, dt, radius, om, e0 = 0.3, 0.01, 2.0, 1.3, 0.7
    t = np.linspace(0, 2 * pi / om, 4001)[:-1]
    e, ed, edd = e0 * np.cos(om * t), -e0 * om * np.sin(om * t), -e0 * om**2 * np.cos(om * t)
    lam = 2 * k2 * radius**5 / 3
    power = -0.5 * np.mean(e * (-lam * (ed - dt * edd)))
    assert power == pytest.approx(bh.lag_power(k2 * dt, radius, np.mean(ed**2)), rel=1e-9)


def test_h_number_gives_the_same_power():
    h = bh.dissipation_number_h()
    assert h == pytest.approx(32 / 45)
    assert 0.5 * h * 1.3**6 * 2.0 == pytest.approx(bh.horizon_power(2.0, 1.3))
    assert sqrt(bh.hole_share(0.1)) == pytest.approx(1e-4)
