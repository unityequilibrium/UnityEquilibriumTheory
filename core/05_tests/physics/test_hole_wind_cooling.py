"""Physics tests for wave WC1 (core/03_lanes/persistence/uet_hole_wind_cooling.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

wc = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_cooling")
RNG = np.random.default_rng(20261204)
KM = wc.KM


def _cases(n=20):
    """Random (L, R, v_s, v_in) in the ranges FGQ discuss."""
    return [(10 ** RNG.uniform(43, 47), 10 ** RNG.uniform(0, 3.5) * wc.PC, 10 ** RNG.uniform(2, 3.3) * KM,
             10 ** RNG.uniform(3.8, 4.7) * KM) for _ in range(n)]


@pytest.mark.parametrize("case", _cases())
def test_two_temp_cooling_time_equals_fgq_closed_form(case):
    """Route eqs. (7)+(11)+(14)+(16) gives eq. (17) exactly (T_p / m_p dropped, as FGQ do)."""
    lum, r, v_s, v_in = case
    a = wc.t_cool_two_temp(lum, r, v_s, v_in)
    b = wc.t_cool_two_temp_closed(lum, r, v_s, v_in)
    assert abs(a / b - 1) < 1e-10


@pytest.mark.parametrize("case", _cases())
def test_cooling_radius_root_equals_closed_form(case):
    """t_cool ~ R^2 / L and t_flow = R / v_s give R_C = L / (K v_s); the root search finds it."""
    lum, _, v_s, v_in = case
    for tc, k in ((lambda r: wc.t_compton_one_temp(lum, r, v_in), wc.t_compton_one_temp(1.0, 1.0, v_in)),
                  (lambda r: wc.t_cool_two_temp(lum, r, v_s, v_in), wc.t_cool_two_temp_closed(1.0, 1.0, v_s, v_in))):
        assert abs(wc.cooling_radius(tc, lum, v_s, v_in) / (lum / (k * v_s)) - 1) < 1e-10


def test_fgq_quoted_numbers_reproduced():
    """FGQ quote 2e7 yr (eq. 15), 2.9e9 K (eq. 16) and 1.4e9 yr (eq. 17) at 1 kpc, 1e46 erg/s, 30000 km/s, 1000 km/s."""
    lum, r, v_s, v_in = 1e46, wc.KPC, 1e3 * KM, 3e4 * KM
    assert abs(wc.t_compton_one_temp(lum, r, v_in) / wc.YR / 2e7 - 1) < 0.3      # quoted to one figure
    n = wc.n_shocked(lum, r, v_s, v_in)
    assert abs(wc.t_e_plateau(n, 2 * wc.t_shock(v_in), wc.u_photon(lum, r)) / 2.9e9 - 1) < 0.1
    assert abs(wc.t_cool_two_temp_closed(lum, r, v_s, v_in) / wc.YR / 1.4e9 - 1) < 0.1


def _integrate(lum, r, v_s, v_in, u_scale=1.0, t_x=wc.T_X, t_end=None, rtol=1e-9):
    n = wc.n_shocked(lum, r, v_s, v_in)
    u = u_scale * wc.u_photon(lum, r)
    tp0 = 2 * wc.t_shock(v_in)
    t_end = t_end or 3 * wc.t_cool_two_temp(lum, r, v_s, v_in)
    return n, u, tp0, solve_ivp(wc.two_temp_rhs, (0, t_end), [wc.M_E / wc.M_P * tp0, tp0], args=(n, u, t_x),
                                method="LSODA", rtol=rtol, atol=1.0, dense_output=True)


@pytest.mark.parametrize("v_in", [2.5e4 * KM, 3e4 * KM, 4e4 * KM, 5e4 * KM])
def test_electron_plateau_from_integration_matches_eq16(v_in):
    """Integrating eqs. (12)-(13): once the protons have lost 40%, T_e sits at the eq. (16) plateau for that T_p.

    (Before that the electrons are still warming up from T_p m_e / m_p; FGQ fig. 2 shows the same.)"""
    lum, r, v_s = 1e46, wc.KPC, 1e3 * KM
    n, u, tp0, sol = _integrate(lum, r, v_s, v_in)
    ts = np.linspace(0, sol.t[-1], 20001)
    te, tp = sol.sol(ts)
    i = int(np.argmax(tp < 0.6 * tp0))
    assert i > 0
    assert abs(te[i] / wc.t_e_plateau(n, tp[i], u) - 1) < 0.1


@pytest.mark.parametrize("case", _cases(5))
def test_coulomb_exchange_conserves_heat_without_light(case):
    """With no radiation field and T_X = 0 the two species only trade heat: T_e + T_p stays fixed."""
    lum, r, v_s, v_in = case
    n0 = wc.n_shocked(lum, r, v_s, v_in)
    t_hot = 2 * wc.t_shock(v_in)
    n, _, tp0, sol = _integrate(lum, r, v_s, v_in, u_scale=0.0, t_x=0.0, rtol=1e-11,
                                t_end=40 * wc.t_ei(n0, t_hot, t_hot))
    total = sol.y[0] + sol.y[1]
    assert np.max(np.abs(total / total[0] - 1)) < 1e-7
    assert abs(sol.y[0][-1] / sol.y[1][-1] - 1) < 1e-3          # and they reach one temperature


def test_electrons_below_compton_temperature_are_heated():
    """Limit: electrons colder than the light's Compton temperature gain heat from it (sign of eq. 10)."""
    n, u = 1.0, 1.0
    d_te, _ = wc.two_temp_rhs(0.0, [1e6, 1e6], n, u, t_x=2e7)
    assert d_te > 0


def test_half_cooling_time_converges_with_tolerance():
    """Half-cooling time from the integrator converges as the tolerance tightens (3 tolerances)."""
    lum, r, v_s, v_in = 1e46, wc.KPC, 1e3 * KM, 3e4 * KM
    vals = []
    for rtol in (1e-5, 1e-7, 1e-9, 1e-11):
        n, u, tp0, sol = _integrate(lum, r, v_s, v_in, rtol=rtol)
        ts = np.linspace(0, sol.t[-1], 200001)
        tp = sol.sol(ts)[1]
        vals.append(ts[int(np.argmax(tp < 0.5 * tp0))])
    d1, d2 = abs(vals[1] - vals[3]), abs(vals[2] - vals[3])
    assert d2 <= d1 + 1e-12 * vals[3]
    assert abs(vals[2] / vals[3] - 1) < 1e-4
    assert 0.3 < vals[3] / wc.t_cool_two_temp(lum, r, v_s, v_in) < 1.0   # same order as eq. (17)


@pytest.mark.parametrize("which,slope", [("one", 3.0), ("two", 2.6)])
def test_cooling_radius_scaling_with_sigma(which, slope):
    """With L = L_Edd(M_sigma) ~ sigma^4 and v_s = sigma: R_C ~ sigma^3 (one T), sigma^(3 - 2/5) (two T)."""
    f = wc.r_c_one_temp if which == "one" else wc.r_c_two_temp
    for s in (80 * KM, 200 * KM, 350 * KM):
        h = 1e-4
        d = (math.log(f(s * (1 + h))) - math.log(f(s * (1 - h)))) / (math.log(1 + h) - math.log(1 - h))
        assert abs(d - slope) < 1e-6


@pytest.mark.parametrize("which,slope", [("one", -1.0), ("two", -1.4)])
def test_cooling_radius_scaling_with_shell_speed(which, slope):
    f = wc.r_c_one_temp if which == "one" else wc.r_c_two_temp
    s = 200 * KM
    a, b = f(s, 300 * KM), f(s, 1500 * KM)
    assert abs(math.log(b / a) / math.log(5.0) - slope) < 1e-9


@pytest.mark.parametrize("sigma", 10 ** RNG.uniform(np.log10(50), np.log10(400), 20) * KM)
def test_burned_zone_over_influence_two_routes(sigma):
    """R_C / r_h from the root search and from the closed ratio 4 pi c sigma^2 / (kappa K v_s) agree."""
    m = wc.m_sigma(sigma)
    a = wc.r_c_two_temp(sigma) / wc.r_influence(m, sigma)
    assert abs(a / wc.burned_zone_over_influence(sigma) - 1) < 1e-10


def test_report_numbers():
    """Record of the sigma = 200 km/s case (v_s = sigma): King's zone ~ 0.9 kpc, FGQ's ~ the hole's own sphere."""
    nb = wc.report(200.0)
    assert 800 < nb.r_c_one_pc < 1000
    assert 25 < nb.r_c_two_pc < 40
    assert 25 < nb.r_influence_pc < 40
    assert 0.8 < nb.burned_over_influence < 1.2
    assert 20 < nb.r_c_one_pc / nb.r_c_two_pc < 35
