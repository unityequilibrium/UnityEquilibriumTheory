"""Physics tests for wave TB1 (03_lanes/open_system/uet_horizon_ledger.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import log, pi
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANE = Path(__file__).resolve().parents[2] / "03_lanes/open_system"


def load(name):
    spec = importlib.util.spec_from_file_location(name, LANE / f"{name}.py")
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


tb = load("uet_horizon_ledger")
b7 = load("uet_free_energy_burn")
RNG = np.random.default_rng(13)
POINTS = [tuple(p) for p in RNG.uniform([0.3, 0.3], [3.0, 3.0], size=(20, 2))]
RATIOS = [tuple(p) for p in RNG.uniform([0.1, 0.3], [1.5, 3.0], size=(20, 2))]  # (w / a, a)
STATES = [tuple(p) for p in RNG.uniform([0.3, 0.3, 0.05, 0.0, 0.05], [2.0, 3.0, 4.0, 4.0, 0.3], size=(20, 5))]


def pulse(seed, scale=1.0):
    """Smooth flux: a sum of Gaussians well inside 0 < lam < 12."""
    rng = np.random.default_rng(seed)
    c, w, h = rng.uniform(2.0, 8.0, 3), rng.uniform(0.3, 0.6, 3), rng.uniform(0.2, 1.0, 3) * scale
    return lambda x: float(np.sum(h * np.exp(-0.5 * ((x - c) / w) ** 2)))


def none(_):
    return 0.0


# result 1 -------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("w,a", [(r * a, a) for r, a in RATIOS])
def test_vacuum_on_the_accelerated_trajectory_is_thermal(w, a):
    assert tb.response_numeric(w, a) == pytest.approx(tb.response(w, a), rel=1e-8, abs=0)
    up, down = tb.response_numeric(w, a), tb.response_numeric(-w, a)
    assert up / down == pytest.approx(np.exp(-w / tb.unruh_temperature(a)), rel=1e-7, abs=0)  # KMS
    assert down - up == pytest.approx(w / (2 * pi), rel=1e-8)  # ohmic for every a


def test_inertial_limit_is_the_cold_vacuum():
    w = 1.0
    ups = [tb.response(w, a) for a in (1.0, 0.5, 0.25)]
    assert ups[0] > ups[1] > ups[2] and ups[2] < 1e-11
    assert tb.response(-w, 0.05) == pytest.approx(w / (2 * pi), rel=1e-12)


@pytest.mark.parametrize("omega,a", POINTS)
def test_damping_is_the_classical_radiation_rate_for_every_acceleration(omega, a):
    # second route: a point source lam x(t) radiates phi = lam x(t - r) / (4 pi r); its flux is gamma xdot^2
    lam, r, h = 0.4, 1e7, 1e-3

    def phi(t, rr):
        return lam * np.cos(omega * (t - rr)) / (4 * pi * rr)

    t = r + 0.7 / omega
    phi_t = (phi(t + h, r) - phi(t - h, r)) / (2 * h)
    phi_r = (phi(t, r + h) - phi(t, r - h)) / (2 * h)
    flux = -phi_t * phi_r * 4 * pi * r**2
    velocity2 = (omega * np.sin(0.7)) ** 2
    assert flux / velocity2 == pytest.approx(tb.damping_rate(lam, omega, a), rel=1e-5)


@pytest.mark.parametrize("s,a", POINTS)
def test_interval_on_the_trajectory_depends_on_the_proper_time_difference_only(s, a):
    for start in (-0.7, 0.0, 0.4):
        (t1, x1), (t0, x0) = tb.trajectory(start + s, a), tb.trajectory(start, a)
        assert (t1 - t0) ** 2 - (x1 - x0) ** 2 == pytest.approx(4 / a**2 * np.sinh(a * s / 2) ** 2, rel=1e-8)


# result 2 -------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("omega,a,n,alpha2,gamma", STATES)
def test_burn_is_minus_the_free_energy_rate_and_not_negative(omega, a, n, alpha2, gamma):
    temperature = tb.unruh_temperature(a)
    big_n = tb.occupation(omega, temperature)

    def f(t):
        return temperature * tb.relative_entropy(*tb.evolve(n, alpha2, gamma, big_n, t), omega, temperature)

    h = 1e-3 / gamma
    slope = (f(-2 * h) - 8 * f(-h) + 8 * f(h) - f(2 * h)) / (12 * h)
    power = tb.burn_power(n, alpha2, omega, gamma, temperature)
    assert power >= 0.0
    assert -slope == pytest.approx(power, rel=1e-7, abs=1e-10)


def test_relative_entropy_matches_the_number_basis_sum():
    omega, temperature, n = 0.7, 0.5, 1.3
    k = np.arange(0, 400)
    p = (n / (n + 1)) ** k / (n + 1)
    q = np.exp(-omega * k / temperature) * (1 - np.exp(-omega / temperature))
    assert float(np.sum(p * np.log(p / q))) == pytest.approx(
        float(tb.relative_entropy(n, 0.0, omega, temperature)), rel=1e-10)


def test_classical_limit_is_the_b7_burn_power():
    temperature, gamma, e_th, e_mean = 1.0, 0.1, 2.5, 0.8
    errors = []
    for omega in (0.08, 0.04, 0.02, 0.01):
        # period average of B7 for an isotropic Gaussian: mu_p^2 -> energy of the mean, Sigma_pp = e_th
        classical = b7.burn_power(np.array([0.0, np.sqrt(e_mean)]), np.diag([e_th / omega**2, e_th]), gamma, temperature)
        quantum = tb.burn_power(e_th / omega - 0.5, e_mean / omega, omega, gamma, temperature)
        errors.append(abs(quantum / classical - 1))
    orders = np.log2(np.array(errors[:-1]) / np.array(errors[1:]))
    assert errors[-1] < 1e-4 and np.allclose(orders, 2.0, atol=0.05)


# result 3 -------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("seed", range(20))
def test_area_entropy_is_two_pi_times_boost_energy(seed):
    flux = pulse(seed)
    k = tb.flux_boost_energy(flux, 12.0)
    assert tb.area_entropy(1e-8, flux, none, 12.0) == pytest.approx(2 * pi * k, rel=3e-6)


def test_back_reaction_correction_is_first_order_in_g():
    flux = pulse(3)
    k = tb.flux_boost_energy(flux, 12.0)
    err = [abs(tb.area_entropy(g, flux, none, 12.0) / (2 * pi * k) - 1) for g in (4e-5, 2e-5, 1e-5, 5e-6)]
    orders = np.log2(np.array(err[:-1]) / np.array(err[1:]))
    assert np.allclose(orders, 1.0, atol=0.02)


def test_area_does_not_depend_on_the_affine_scale():
    flux, c = pulse(7), 1.7
    scaled = lambda x: flux(x / c) / c**2  # noqa: E731  lam -> c lam, T_kk -> T_kk / c^2
    assert tb.area_entropy(1e-6, scaled, none, 12.0 * c) == pytest.approx(
        tb.area_entropy(1e-6, flux, none, 12.0), rel=1e-7)


@pytest.mark.parametrize("omega,a,n,alpha2,gamma", STATES)
def test_one_ledger_relative_entropy_equals_system_plus_area(omega, a, n, alpha2, gamma):
    temperature = tb.unruh_temperature(a)
    n1, a1 = tb.evolve(n, alpha2, gamma, tb.occupation(omega, temperature), 2.3 / gamma)
    heat = float(tb.energy(n, alpha2, omega) - tb.energy(n1, a1, omega))
    base = pulse(11)
    size = tb.boost_energy(heat, a) / tb.flux_boost_energy(base, 12.0)  # the heat crosses as one pulse
    area = tb.area_entropy(1e-8, lambda x: size * base(x), none, 12.0)
    lost = tb.relative_entropy(n, alpha2, omega, temperature) - tb.relative_entropy(n1, a1, omega, temperature)
    produced = float(tb.entropy(n1) - tb.entropy(n)) + area
    assert produced >= -1e-9
    assert produced == pytest.approx(float(lost), abs=3e-5 * max(1.0, abs(area)))


def test_wrong_temperature_breaks_the_ledger():
    omega, a, n, alpha2, gamma = 1.0, 3.0, 2.0, 1.0, 0.1
    wrong = 1.3 * tb.unruh_temperature(a)
    n1, a1 = tb.evolve(n, alpha2, gamma, tb.occupation(omega, wrong), 2.3 / gamma)
    heat = float(tb.energy(n, alpha2, omega) - tb.energy(n1, a1, omega))
    lost = tb.relative_entropy(n, alpha2, omega, wrong) - tb.relative_entropy(n1, a1, omega, wrong)
    area = 2 * pi * tb.boost_energy(heat, a)
    assert abs(float(tb.entropy(n1) - tb.entropy(n)) + area - lost) > 0.05


# where it fails -------------------------------------------------------------------------------------------------------
def test_area_counts_heat_and_not_burn():
    omega, a, gamma = 1.0, 3.0, 0.1
    temperature = tb.unruh_temperature(a)
    big_n = tb.occupation(omega, temperature)
    hot, coherent = (big_n + 2.0, 0.0), (big_n, 2.0)  # same energy
    assert tb.energy(*hot, omega) == pytest.approx(tb.energy(*coherent, omega))
    heat_rate = gamma * omega * 2.0
    p_hot, p_coh = (tb.burn_power(*s, omega, gamma, temperature) for s in (hot, coherent))
    assert p_coh == pytest.approx(heat_rate, rel=1e-12)  # coherent: burn count = area count
    # same area growth, smaller burn: by the entropy the system itself gives up
    assert p_hot / heat_rate == pytest.approx(1 - temperature / omega * np.log1p(1 / (big_n + 2.0)), rel=1e-12)
    assert p_hot < 0.9 * heat_rate
    total = [float(tb.relative_entropy(*s, omega, temperature)) for s in (hot, coherent)]
    assert total[1] - total[0] == pytest.approx(float(tb.entropy(big_n + 2.0) - tb.entropy(big_n)), rel=1e-10)


def test_area_falls_for_a_cold_system_while_the_burn_is_positive():
    omega, a, gamma = 1.0, 6.0, 0.1
    temperature = tb.unruh_temperature(a)
    big_n = tb.occupation(omega, temperature)
    n = 0.2 * big_n
    heat_rate = gamma * omega * (n - big_n)
    assert heat_rate < 0 < tb.burn_power(n, 0.0, omega, gamma, temperature)
    flux = pulse(5, scale=-1.0)
    assert tb.area_entropy(1e-8, flux, none, 12.0) == pytest.approx(2 * pi * tb.flux_boost_energy(flux, 12.0), rel=3e-6)


def test_matching_distance_is_where_the_unruh_temperature_equals_the_bath():
    for t in (2.7255, 300.0, 5772.0):
        l_t = tb.matching_distance(t)
        unruh = tb.HBAR * (tb.C_LIGHT**2 / l_t) / (2 * pi * tb.C_LIGHT * tb.K_B)  # a = c^2 / l
        assert unruh == pytest.approx(t, rel=1e-12)
        assert tb.area_over_bath(5 * l_t, t) == pytest.approx(5.0)


def test_schwarzschild_correction_is_heat_over_twice_the_mass():
    for q in (1e-1, 1e-2, 1e-3):
        ds = tb.schwarzschild_entropy(1.0 + q) - tb.schwarzschild_entropy(1.0)
        assert ds * tb.schwarzschild_temperature(1.0) / q == pytest.approx(1 + q / 2, rel=1e-10)


@pytest.mark.parametrize("seed", range(5))
def test_shear_adds_the_viscous_term_with_eta_one_over_16_pi_g(seed):
    g = 1e-8
    flux, shape = pulse(seed), pulse(seed + 50)
    shear2 = lambda x: g * shape(x)  # noqa: E731  same order as 8 pi G T
    eta = 1.0 / (16 * pi * g)
    k_shear = tb.flux_boost_energy(lambda x: 2 * eta * shear2(x), 12.0)
    total = 2 * pi * (tb.flux_boost_energy(flux, 12.0) + k_shear)
    assert tb.area_entropy(g, flux, shear2, 12.0) == pytest.approx(total, rel=3e-6)


def test_bits_are_nats_over_ln2():
    assert tb.bits(log(2.0)) == pytest.approx(1.0)
