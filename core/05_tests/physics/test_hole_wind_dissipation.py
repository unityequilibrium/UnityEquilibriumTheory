"""Physics tests for wave WD1: field dissipation in a black-hole wind (topic 0.2)."""

import importlib
import random
from math import exp, log, pi, sqrt

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

wd = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_dissipation")
wc = wd.wc

RNG = random.Random(20261205)
POINTS = [(RNG.uniform(0.05, 3.0), RNG.uniform(0.1, 2.0), RNG.uniform(0.1, 15.0)) for _ in range(20)]


@pytest.mark.parametrize("sigma0,theta,ln_r", POINTS)
def test_kink_closed_form_matches_gs06_sink_integrated(sigma0, theta, ln_r):
    """Independent route: integrate GS06 eq. 14 (gamma = 1, v const) for r B_phi in physical form."""
    def rhs(r, y):
        # y = r B_phi; v_A/v = sqrt(sigma0) * (y / y0) since rho ~ r^-2 and v const; t_k = r theta / v_A
        va_over_v = sqrt(sigma0) * y[0]
        return [-y[0] * va_over_v / (theta * r)]
    r_end = exp(ln_r)
    sol = solve_ivp(rhs, (1.0, r_end), [1.0], rtol=1e-12, atol=1e-14)
    assert sol.y[0, -1] ** 2 == pytest.approx(wd.kink_remaining(sigma0, theta, ln_r), rel=1e-8)


@pytest.mark.parametrize("sigma0,theta,ln_r", POINTS[:5])
def test_kink_rhs_matches_closed_form(sigma0, theta, ln_r):
    sol = solve_ivp(lambda t, y: wd.kink_rhs(t, y, sigma0, theta), (0.0, ln_r), [1.0], rtol=1e-12, atol=1e-14)
    assert sol.y[0, -1] ** 2 == pytest.approx(wd.kink_remaining(sigma0, theta, ln_r), rel=1e-8)


def test_kink_vanishes_for_wide_cone_limit():
    """theta -> infinity: no Alfven crossing, field kept (general path, no branch)."""
    assert wd.kink_remaining(1.0, 1e12, 10.0) == pytest.approx(1.0, rel=1e-10)


def test_kink_small_distance_expansion():
    s, th, l = 0.7, 0.9, 1e-6
    assert 1.0 - wd.kink_remaining(s, th, l) == pytest.approx(2 * sqrt(s) * l / th, rel=1e-5)


def test_kink_decay_is_log_not_power():
    """Equal e-folds of radius give equal increments of 1/sqrt(F): growth times per e-fold are r-independent."""
    a = [1.0 / sqrt(wd.kink_remaining(1.0, 1.0, l)) for l in (2.0, 4.0, 6.0)]
    assert a[1] - a[0] == pytest.approx(a[2] - a[1], rel=1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_striped_radius_from_stripe_erosion(seed):
    """Independent route: erode a stripe of width v t_flip from both sides at eps v_A, march the flow."""
    r = random.Random(seed)
    v, t, s, eps = r.uniform(1e8, 3e9), r.uniform(1e7, 1e11), r.uniform(0.05, 2.0), r.uniform(0.01, 0.2)
    width = v * t
    t_gone = width / (2.0 * eps * v * sqrt(s))  # each sheet eats eps v_A
    assert v * t_gone == pytest.approx(wd.striped_dissipation_radius(v, t, s, eps), rel=1e-12)
    assert wd.t_flip_max(v * t_gone, v, s, eps) == pytest.approx(t, rel=1e-12)


@pytest.mark.parametrize("duty", [0.5, 0.6, 0.75, 0.9, 0.99])
def test_alternating_share_from_square_wave(duty):
    n = 100000
    b = np.where(np.arange(n) < duty * n, 1.0, -1.0)
    assert wd.ac_share(duty) == pytest.approx(1.0 - b.mean() ** 2 / (b**2).mean(), abs=1e-4)


def test_rowan_limits():
    """Rowan et al. 2017 eq. 34: 0.5 at beta_max, 0.5 for s_w >> 1, 0.5/e ~ 0.18 non-relativistic."""
    s = 0.3
    assert wd.rowan_qe(1.0 / (4 * s), s) == pytest.approx(0.5, rel=1e-12)
    assert wd.rowan_qe(0.0, 1e12) == pytest.approx(0.5, rel=1e-6)
    assert wd.rowan_qe(0.0, 1e-12) == pytest.approx(0.5 / exp(1.0), rel=1e-6)
    assert round(wd.rowan_qe(0.0, 1e-12), 2) == 0.18


def test_s_w_scaling():
    assert wd.s_w_of_wind(1.0, 0.1 * wc.C) == pytest.approx(0.01, rel=1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_electron_compton_time_from_power(seed):
    """Independent route: (3/2) k T over P = (4/3) sigma_T c U <v^2/c^2> with <v^2> = 3 kT/m_e."""
    r = random.Random(seed)
    lum, rad, temp = 10 ** r.uniform(44, 47), 10 ** r.uniform(17, 21), 10 ** r.uniform(6, 8.5)
    u = lum / (4 * pi * rad**2 * wc.C)
    power = (4.0 / 3.0) * wc.SIGMA_T * wc.C * u * 3 * wc.K_B * temp / (wc.M_E * wc.C**2)
    assert 1.5 * wc.K_B * temp / power == pytest.approx(wd.t_electron_compton(lum, rad), rel=1e-12)


@pytest.mark.parametrize("seed", range(5))
def test_electron_burn_radius_is_fixed_point(seed):
    r = random.Random(seed)
    lum, v, rref = 10 ** r.uniform(44, 47), r.uniform(1e8, 3e9), 10 ** r.uniform(18, 21)
    re = wd.electron_burn_radius(lum, v, rref)
    assert wd.t_electron_compton(lum, re) == pytest.approx(re / v, rel=1e-12)
    assert wd.electron_burn_radius(lum, v, 3.7 * rref) == pytest.approx(re, rel=1e-12)


def test_report_numbers():
    n = wd.report()
    assert n.r_h_pc == pytest.approx(33.6, rel=1e-2)
    assert n.t_flip_max_yr == pytest.approx(219.4, rel=1e-3)
    assert n.r_e_pc == pytest.approx(0.857, rel=1e-3)
    assert n.t_flip_max_burn_yr == pytest.approx(5.59, rel=1e-3)
    assert n.kink_remaining_theta1 == pytest.approx(0.00823, rel=1e-3)
    assert n.kink_remaining_at_r_e == pytest.approx(0.0185, rel=1e-3)
    assert n.q_e == pytest.approx(0.1925, rel=1e-3)
    assert n.t_e_over_flow == pytest.approx(39.23, rel=1e-3)
    assert n.burned_direct_kink_theta1 == pytest.approx(0.189, rel=1e-2)
    assert log(n.r_h_pc / n.r_e_pc) == pytest.approx(log(n.t_e_over_flow), rel=1e-9)
