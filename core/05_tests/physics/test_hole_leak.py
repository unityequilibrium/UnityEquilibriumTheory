"""Physics tests for wave LK1: leaky hot bubble and the hole-mass threshold (topic 0.2)."""

import importlib
import random
from math import sqrt

import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

lk = importlib.import_module("core.03_lanes.persistence.uet_hole_leak")
th, wc = lk.th, lk.wc
S200 = 200.0 * wc.KM
CB = 0.085 * wc.C


def test_sound_speed_of_strong_shock_gas():
    """c_b^2 = gamma k T/(mu m_p) with T = 3 mu m_p v^2/(16 k): c_b = sqrt(5/16) v (independent route via t_shock)."""
    v = 0.153 * wc.C
    t = wc.t_shock(v)
    assert sqrt(5.0 / 3.0 * wc.K_B * t / (wc.MU * wc.M_P)) == pytest.approx(sqrt(5.0 / 16.0) * v, rel=1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_resting_heat_matches_direct_integration(seed):
    r = random.Random(seed)
    m, k, lam = r.uniform(0.01, 3), r.uniform(0.01, 1), r.uniform(0.05, 20)
    b_of_r = lambda x: 1.0 - k  # noqa: E731
    lum = th.weight(S200) * m * wc.C
    tau = lam * th.R0 / CB
    t_end = r.uniform(0.1, 5) * tau
    e0 = r.uniform(0, 2) * k * wc.ETA * lum / 2 * tau
    sol = solve_ivp(lambda t, y: [k * wc.ETA * lum / 2 - y[0] * CB / (lam * th.R0)], (0, t_end), [e0],
                    rtol=1e-12, atol=1e-30)
    assert lk.resting_heat(t_end, m, S200, b_of_r, lam, CB, e0) == pytest.approx(sol.y[0, -1], rel=1e-8)


def test_no_leak_limit_is_th1():
    """lambda -> infinity through the general leaky path reproduces TH1's threshold."""
    fac = th.const_factory(0.5)
    a = lk.threshold(S200, fac, 1e12, CB, xtol=1e-3)
    b = th.threshold(S200, fac, xtol=1e-3)
    assert a == pytest.approx(b, rel=5e-3)


@pytest.mark.parametrize("b", [0.25, 0.5, 1.0])
def test_instant_leak_limit_is_burned_push_only(b):
    """lambda -> 0: only b L/c pushes, threshold = (1 + R_out^2/(2 sigma^2 t_S^2))/b."""
    m = lk.threshold(S200, th.const_factory(b), 1e-9, CB, xtol=1e-5)
    assert m == pytest.approx(lk.burned_only_closed(S200, b), rel=1e-4)


@pytest.mark.parametrize("m,lam", [(0.3, 3.0), (1.0, 10.0), (3.0, 1.0), (10.0, 0.5), (0.1, 30.0)])
def test_kept_wind_coasting_speed_with_leak(m, lam):
    """b = 0: late shell speed -> root of (v^2 + 2 sigma^2)(3v + c_b/lambda) = eta G L/(2 f_g sigma^2)."""
    a = 2.0 * wc.F_G * S200**2 / wc.G
    v_c = lk.coasting_speed(m, S200, lam, CB)
    t_end = 3e3 * th.R0 / v_c
    sol = solve_ivp(lk.leak_rhs, (0, t_end), [th.R0, a * th.R0 * v_c, 0.0],
                    args=(m, S200, lambda x: 0.0, lam, CB), method="LSODA", rtol=1e-10, atol=1e-30)
    r, p, _ = sol.y[:, -1]
    assert p / (a * r) == pytest.approx(v_c, rel=2e-2)


def test_more_open_sky_raises_threshold():
    fac = th.const_factory(0.2)
    ms = [lk.threshold(S200, fac, lk.lam_of_open_fraction(f), CB, xtol=1e-2) for f in (0.01, 0.1, 1.0)]
    assert ms[0] < ms[1] < ms[2]


def test_strong_leak_has_no_kept_only_coasting():
    """If the leak removes heat faster than gravity work can be paid (2 sigma^2 c_b/lambda >= eta G L/(2 f_g sigma^2)),
    a kept-only wind cannot coast: the shell decelerates."""
    m, lam = 0.01, 0.3
    assert lk.coasting_speed(m, S200, lam, CB) == 0.0
    a = 2.0 * wc.F_G * S200**2 / wc.G
    sol = solve_ivp(lk.leak_rhs, (0, 50 * th.R0 / S200), [th.R0, a * th.R0 * S200, 0.0],
                    args=(m, S200, lambda x: 0.0, lam, CB), method="LSODA", rtol=1e-9, atol=1e-30)
    assert sol.y[1].min() < 0.0
