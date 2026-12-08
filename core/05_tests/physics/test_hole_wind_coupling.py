"""Physics tests for wave WC2 (core/03_lanes/persistence/uet_hole_wind_coupling.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

cp = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_coupling")
wc = cp.wc
RNG = np.random.default_rng(20261206)
KM, PC = cp.KM, cp.PC
S200 = 200 * KM
LUM200 = wc.luminosity(wc.m_sigma(S200))
V_IN = wc.ETA * wc.C


@pytest.mark.parametrize("k", range(6))
@pytest.mark.parametrize("rel", [True, False])
def test_cooling_time_goes_exactly_as_radius_squared(k, rel):
    """n_p and U_ph both go as R^-2, so every rate in eqs. (12)-(13) does: the half-life goes as R^2."""
    boost = 10 ** RNG.uniform(-2, 4)
    r1, r2 = 10 ** RNG.uniform(-1, 1) * PC, 10 ** RNG.uniform(1, 3) * PC
    t1 = cp.half_time(LUM200, r1, S200, V_IN, boost, rel, rtol=1e-11)
    t2 = cp.half_time(LUM200, r2, S200, V_IN, boost, rel, rtol=1e-11)
    assert abs((t2 / t1) / (r2 / r1) ** 2 - 1) < 1e-6


def test_plateau_scaling_two_fifths():
    """On the electron plateau R_C grows as A^(2/5) (non-relativistic, weak coupling where T_e^eq << T_p)."""
    a, b = 1e-3, 1e-2
    d = math.log(cp.burn_radius(S200, b, relativistic=False) / cp.burn_radius(S200, a, relativistic=False))
    assert abs(d / math.log(b / a) - 0.4) < 0.01   # lower A: T_e^eq nears T_X and the law bends


def test_coulomb_limit_against_wc1_proton_half_time():
    """A = 1, non-relativistic: the total heat outlasts the protons' heat (the plateau electrons still hold some)."""
    r = wc.KPC
    a = cp.half_time(1e46, r, 1e3 * KM, 3e4 * KM, 1.0, relativistic=False)
    b = wc.half_cooling_time(1e46, r, 1e3 * KM, 3e4 * KM)
    assert 1.0 < a / b < 1.5


def test_full_coupling_matches_one_temperature_closed_form():
    """Second route: with T_e = T_p = T, d theta/dt = -a theta (1 + 5/2 theta), a = 4 U sigma_T / (3 m_e c),
    with T_X = 0 the heat halves in t = [ln 2 + ln((1 + b theta0/2)/(1 + b theta0))] / a, b = 5/2, theta0 = k T_sh / m_e c^2."""
    r = 10 * PC
    u = wc.u_photon(LUM200, r)
    a = 4 * u * wc.SIGMA_T / (3 * wc.M_E * wc.C)
    th0 = wc.K_B * (1 + wc.M_E / wc.M_P) * wc.t_shock(V_IN) / (wc.M_E * wc.C**2)
    t_closed = (math.log(2) + math.log((1 + 1.25 * th0) / (1 + 2.5 * th0))) / a
    assert abs(cp.half_time(LUM200, r, S200, V_IN, 1e8, t_x=0.0) / t_closed - 1) < 1e-4


def test_burned_zone_grows_with_coupling_and_saturates():
    rs = [cp.burn_radius(S200, a) for a in (1, 10, 100, 1e3, 1e4, 1e6, 1e8)]
    assert all(x < y for x, y in zip(rs, rs[1:]))
    assert abs(rs[-2] / rs[-1] - 1) < 1e-3


@pytest.mark.parametrize("case", range(4))
def test_coupling_alone_conserves_heat(case):
    """With no light and T_X = 0 the boosted coupling only moves heat: T_e + T_p is fixed."""
    boost = 10 ** RNG.uniform(0, 4)
    n, tp0 = 1e3, 2 * wc.t_shock(V_IN)
    t_end = 30 * wc.t_ei(n, tp0, tp0) / boost
    sol = solve_ivp(cp.rhs, (0, t_end), [wc.M_E / wc.M_P * tp0, tp0], args=(n, 0.0, boost, 0.0),
                    method="LSODA", rtol=1e-11, atol=1.0)
    tot = sol.y[0] + sol.y[1]
    assert np.max(np.abs(tot / tot[0] - 1)) < 1e-7


def test_half_time_converges_with_tolerance():
    vals = [cp.half_time(LUM200, PC, S200, V_IN, 30.0, rtol=t) for t in (1e-5, 1e-7, 1e-9, 1e-11)]
    assert abs(vals[2] - vals[3]) <= abs(vals[1] - vals[3]) + 1e-12 * vals[3]
    assert abs(vals[2] / vals[3] - 1) < 1e-5


def test_kawazura_limits_and_half_point():
    """Q_i/Q_e -> 35 at high beta, -> 0 at low beta; burned share is 1/2 at beta = 15 * 34^(-1/1.4)."""
    assert abs(cp.heating_ratio(1e9) / 35 - 1) < 1e-6
    assert cp.heating_ratio(1e-9) < 1e-10
    assert abs(cp.beta_half() / (15 * 34 ** (-1 / 1.4)) - 1) < 1e-10
    assert abs(cp.burned_share(cp.beta_half()) - 0.5) < 1e-12


@pytest.mark.parametrize("beta", 10 ** RNG.uniform(-1, 2, 20))
def test_burned_share_falls_with_beta(beta):
    assert cp.burned_share(beta * 1.01) < cp.burned_share(beta)


@pytest.mark.parametrize("k", range(20))
def test_field_for_beta_round_trip(k):
    """beta_i = 8 pi n_p k T_p / B^2 recovered from the computed field."""
    beta = 10 ** RNG.uniform(-1, 2)
    r = 10 ** RNG.uniform(0, 3) * PC
    b = cp.field_for_beta(beta, LUM200, r, S200, V_IN)
    n = wc.n_shocked(LUM200, r, S200, V_IN)
    assert abs(8 * math.pi * n * wc.K_B * 2 * wc.t_shock(V_IN) / b**2 / beta - 1) < 1e-12


def test_report_numbers():
    """Record, sigma = 200 km/s, v_s = sigma."""
    nb = cp.report(200.0)
    assert 65 < nb.r_c_coulomb_pc < 80
    assert 340 < nb.r_c_ceiling_pc < 390
    assert 15 < nb.boost_half_way < 25
    assert 180 < nb.boost_90_percent < 270
    assert 1.1 < nb.beta_half < 1.3
    assert 0.01 < nb.field_beta_half_at_ceiling_gauss < nb.field_beta_half_at_r_c_coulomb_gauss < 0.1
