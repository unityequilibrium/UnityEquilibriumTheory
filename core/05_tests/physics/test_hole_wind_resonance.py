"""Physics tests for wave ZR1: Zhang resonance check for the hole's reverse shock (topic 0.2)."""

import importlib
import random
from math import log, pi, sqrt

import numpy as np
import pytest
from scipy.optimize import minimize_scalar

pytestmark = pytest.mark.physics

zr = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_resonance")
wc, cp, wh = zr.wc, zr.cp, zr.wh
S200 = 200.0 * wc.KM
RH = wc.r_influence(wc.m_sigma(S200), S200)


@pytest.mark.parametrize("seed", range(20))
def test_whistler_maximum_closed_form(seed):
    r = random.Random(seed)
    mr, c = r.uniform(100, 2000), r.uniform(0.1, 1.0)
    res = minimize_scalar(lambda k: -zr.whistler_phase_speed(k, c, mr), bounds=(1e-3, 1e3), method="bounded",
                          options={"xatol": 1e-12})
    assert res.x == pytest.approx(1.0, rel=1e-5)
    assert -res.fun == pytest.approx(zr.whistler_max_phase_speed(mr) * c, rel=1e-10)


def test_whistler_from_cold_dispersion():
    """Independent route: omega = k^2 c^2 omega_ce cos / (omega_pe^2 + k^2 c^2) in physical units."""
    n, b, cos_t = 1e-2, 1e-4, 0.6
    wpe = sqrt(4 * pi * n * wc.E_CHARGE**2 / wc.M_E)
    wce = wc.E_CHARGE * b / (wc.M_E * wc.C)
    va = b / sqrt(4 * pi * n * wc.M_P)
    de = wc.C / wpe
    for kde in (0.1, 0.5, 1.0, 3.0):
        k = kde / de
        w = k**2 * wc.C**2 * wce * cos_t / (wpe**2 + k**2 * wc.C**2)
        assert (w / k) / va == pytest.approx(zr.whistler_phase_speed(kde, cos_t), rel=1e-6)


@pytest.mark.parametrize("theta", [1e-3, 3e-3, 1e-2])
def test_mj_reduces_to_fgq_first_order(theta):
    """<(gamma beta)^2> -> 3 theta (1 + 5/2 theta): FGQ eq. 10 as used by WC2."""
    assert zr.mj_p2(theta) == pytest.approx(3 * theta * (1 + 2.5 * theta), rel=5 * theta**2 + 1e-9)
    assert zr.mj_kinetic(theta) == pytest.approx(1.5 * theta, rel=2 * theta)


@pytest.mark.parametrize("theta", [50.0, 200.0, 1000.0])
def test_mj_ultrarelativistic_limit(theta):
    assert zr.mj_p2(theta) == pytest.approx(12 * theta**2, rel=2 / theta)
    assert zr.mj_kinetic(theta) == pytest.approx(3 * theta, rel=1 / theta)


def test_compton_time_matches_wc2_rate_when_cold():
    """t = (3/2) kT / power with WC2's exchange at T_X = 0 for cool electrons; they differ at order theta (1.7e-3)."""
    t_e, n, u = 1e7, 1.0, 1e-5
    p_wc2 = cp.compton_exchange(t_e, n, u, 0.0) / n
    th = wc.K_B * t_e / (wc.M_E * wc.C**2)
    assert zr.t_compton_rel(th, u) == pytest.approx(1.5 * wc.K_B * t_e / p_wc2, rel=2 * th)


def test_quasi_parallel_fraction_monte_carlo():
    rng = np.random.default_rng(7)
    for eps in (0.5, 1.0, 2.0):
        x = rng.normal(0.0, eps, 400000)
        assert zr.quasi_parallel_fraction(eps) == pytest.approx(np.mean(np.abs(x) > 1.0), abs=3e-3)


def test_field_tilt_ideal_limit():
    """No dissipation, no heating: B_r/B_phi falls exactly as r0/r."""
    w = wh.make_wind(sigma0=0.99, theta=1e15, coupling=False, t_x=0.0)
    sol = wh.integrate(w, RH)
    for r in (10 * w.r0, 1e3 * w.r0, RH):
        assert zr.field_tilt(r, sol, w) * r / w.r0 == pytest.approx(1.0, rel=2e-4)


def test_dissipation_raises_tilt_by_lost_flux():
    w = wh.make_wind()
    sol = wh.integrate(w, RH)
    v0, s0 = sol.sol(log(w.r0))[:2]
    v, s = sol.sol(log(RH))[:2]
    assert zr.field_tilt(RH, sol, w) / (w.r0 / RH) == pytest.approx(sqrt(s0 / s) * v / v0, rel=1e-12)


def test_coulomb_case_reproduces_wh1_burn_radius():
    v_in = 0.1525 * wc.C
    r50 = zr.radius_for_share(0.5, 0.0, S200, v_in, 0.1 * wc.C)
    assert r50 == pytest.approx(wh.burn_radius_v(S200, v_in, 0.1 * wc.C), rel=1e-4)


def test_large_share_is_mostly_burned():
    """q = 0.9: the electron share plus most of the small proton remainder. (Near q = 1 the proton heat falls below
    what Compton heating by the quasar light (T_X) supplies, so the 'burned' remainder turns negative: the gas gains
    heat from the light.)"""
    assert 0.9 <= zr.burned_share(RH, 0.9) <= 1.0


def test_burned_share_ordering():
    kw = dict(sigma=S200, v_in=0.15 * wc.C, v0=0.1 * wc.C)
    a = [zr.burned_share(r * wc.PC, 0.0, **kw) for r in (30, 100, 300)]
    b = [zr.burned_share(r * wc.PC, 0.5, **kw) for r in (30, 100, 300)]
    assert a[0] > a[1] > a[2] and b[0] > b[1] > b[2]
    assert all(y > x for x, y in zip(a, b)) and all(y >= 0.5 for y in b)


def test_report_numbers():
    n = zr.report()
    assert n.tilt_at_r_h == pytest.approx(4.47e-4, rel=1e-2)
    assert n.tilt_ideal_at_r_h == pytest.approx(4.45e-5, rel=1e-2)
    assert n.qpar_fraction_eps_0p5 == pytest.approx(0.0455, rel=1e-2)
    assert n.qpar_fraction_eps_1 == pytest.approx(0.3173, rel=1e-3)
    assert n.reflected_drift_va == pytest.approx(24.8, rel=1e-2)
    assert n.whistler_max_va == pytest.approx(21.43, rel=1e-3)
    assert n.theta_e_equal == pytest.approx(4.0, rel=1e-2)
    assert n.t_compton_equal_over_flow == pytest.approx(0.030, rel=2e-2)
    assert n.r90_coulomb_pc == pytest.approx(21.7, rel=1e-2)
    assert n.r90_equal_pc == pytest.approx(35.1, rel=1e-2)
    assert n.r50_coulomb_pc == pytest.approx(54.6, rel=1e-2)
    assert n.burned_at_r_h_coulomb == pytest.approx(0.717, rel=1e-2)
    assert n.burned_at_r_h_equal == pytest.approx(0.909, rel=1e-2)
    assert n.burned_at_1kpc_coulomb == pytest.approx(0.018, rel=5e-2)
    assert n.burned_at_1kpc_equal == pytest.approx(0.51, rel=1e-2)
