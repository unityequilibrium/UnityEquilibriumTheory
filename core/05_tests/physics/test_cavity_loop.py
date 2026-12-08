"""Physics checks for wave CV1 (the cavity as a store in the hole-cluster loop)."""

import sys
from math import exp, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_cavity_loop as cv  # noqa: E402
import uet_hole_loop as hl  # noqa: E402
import uet_lift_spread as ls  # noqa: E402

pytestmark = pytest.mark.physics

LIFTS = (1.05, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0)
UP1_DRAG = (1.542, 3.141, 5.524, 8.695, 13.408, 20.531, 34.253)
K_B, M_P = 1.380649e-16, 1.67262192e-24


def _rng(seed, base):
    return np.random.default_rng(base + seed)


@pytest.mark.parametrize("seed", range(20))
def test_rise_time_against_direct_integration(seed):
    # independent route: integrate dr/dt = beta sqrt(g r) with g = G0 / r, divide by t_ff = sqrt(2 r0 / g(r0))
    rng = _rng(seed, 1900)
    r0, g0, lam, beta = float(rng.uniform(0.1, 5)), float(rng.uniform(0.5, 4)), float(rng.uniform(1.2, 4)), float(rng.uniform(0.2, 1))
    sol = solve_ivp(lambda t, r: [beta * sqrt(g0 / r[0] * r[0])], (0, 1e3), [r0], events=lambda t, r: r[0] - lam * r0,
                    rtol=1e-12, atol=1e-14)
    t_ff = sqrt(2 * r0 / (g0 / r0))
    assert sol.t_events[0][0] / t_ff == pytest.approx(cv.rise_time(lam, beta), rel=1e-9)


@pytest.mark.parametrize("seed", range(20))
def test_free_fall_time_to_the_centre(seed):
    # derivation check: r'' = -v_K^2 / r from rest at r0 reaches the centre after sqrt(pi)/2 t_ff
    rng = _rng(seed, 2000)
    r0, vk = float(rng.uniform(0.1, 5)), float(rng.uniform(0.5, 3))
    ev = lambda t, y: y[0] - 1e-12 * r0  # noqa: E731
    ev.terminal = True
    sol = solve_ivp(lambda t, y: [y[1], -vk * vk / y[0]], (0, 10 * r0 / vk), [r0, 0.0], events=ev,
                    method="DOP853", rtol=1e-12, atol=1e-16 * r0)
    t_ff = sqrt(2.0) * r0 / vk
    assert sol.t_events[0][0] / t_ff == pytest.approx(cv.FALL_FREE, rel=1e-6)


@pytest.mark.parametrize("seed", range(20))
def test_displaced_share_from_the_enthalpy_balance(seed):
    # identity in physical units: cavities of enthalpy gamma/(gamma-1) p V replacing the cooling enthalpy 5/2 kT
    rng = _rng(seed, 2100)
    rho, kt, mu = float(10 ** rng.uniform(-27, -24)), float(10 ** rng.uniform(-9.5, -7.5)), float(rng.uniform(0.55, 0.65))
    lum, gam = float(10 ** rng.uniform(42, 46)), float(rng.uniform(1.3, 1.7))
    p = rho * kt / (mu * M_P)
    vdot = lum / (gam / (gam - 1.0) * p)
    mdot_cool = lum / (2.5 * kt / (mu * M_P))
    assert rho * vdot / mdot_cool == pytest.approx(cv.displaced_share(gam), rel=1e-12)
    assert cv.lifted_share(0.4, gam) == pytest.approx(0.4 * rho * vdot / mdot_cool, rel=1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_cavity_store_is_a_first_order_delay_that_conserves_energy(seed):
    # the cavity store (OS1 flow) under a step of jet power: E = P t_r (1 - e^-t/t_r); input = stored + handed out
    rng = _rng(seed, 2200)
    pw, tr, t1 = float(rng.uniform(0.1, 5)), float(rng.uniform(0.05, 3)), float(rng.uniform(0.1, 6))
    rhs = lambda t, y: [cv.cavity_rhs(t, [y[0]], lambda s: pw, tr)[0], y[0] / tr]  # noqa: E731
    sol = solve_ivp(rhs, (0, t1), [0.0, 0.0], rtol=1e-12, atol=1e-14)
    e, out = sol.y[0, -1], sol.y[1, -1]
    assert e == pytest.approx(pw * tr * (1 - exp(-t1 / tr)), rel=1e-8)
    assert e + out == pytest.approx(pw * t1, rel=1e-8)


@pytest.mark.parametrize("seed", range(10))
def test_floor_case_sits_on_the_stability_edge_with_the_cavitys_delay(seed):
    rng = _rng(seed, 2300)
    curve = ls.RCurve(LIFTS, UP1_DRAG)
    lam, beta, fall, eta = float(rng.uniform(1.3, 3)), float(rng.uniform(0.3, 0.9)), float(rng.uniform(0.9, 3)), float(rng.uniform(0.1, 1))
    f = 2.648e-3
    r = cv.floor_case(f, curve, 10.0, lam, beta, fall, eta)
    xs, e = ls.pinned(f, curve, "lognormal", r["max_median"], r["min_width"], cv.lifted_share(eta))
    assert xs == pytest.approx(10.0, rel=1e-9)
    assert r["tau_tcool"] == pytest.approx((cv.rise_time(lam, beta) + fall) / 10.0, rel=1e-12)
    assert abs(hl.growth(hl.A_COOL * e, 5.0 / 3.0, 0.1, r["tau_tcool"], 40)[0]) < 1e-7
