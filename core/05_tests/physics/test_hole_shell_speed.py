"""Physics tests for wave SS1: burned share that follows the shell's own speed (topic 0.2)."""

import importlib
import random
from math import log

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

ss = importlib.import_module("core.03_lanes.persistence.uet_hole_shell_speed")
th, lk, wc, zr = ss.th, ss.lk, ss.wc, ss.zr
S200 = 200.0 * wc.KM
CB = 0.085 * wc.C
INF = float("inf")


def _point(r):
    a = 2.0 * wc.F_G * S200**2 / wc.G
    rad = 10.0 ** r.uniform(18.5, 21.5)
    v = r.uniform(-300, 2000) * wc.KM
    return [rad, a * rad * v, r.uniform(0, 1) * th.weight(S200) * rad], r.uniform(0.001, 3.0)


@pytest.mark.parametrize("seed", range(20))
def test_sigma_mode_no_leak_is_th1_rhs(seed):
    r = random.Random(seed)
    y, m = _point(r)
    k = r.uniform(0, 1)
    got = ss.shell_rhs(r.uniform(1e10, 1e15), y, m, S200, lambda x, v: 1.0 - k * x / (x + 3e20), INF, 0.0, "sigma")
    ref = th.shell_rhs(0.0, y, m, S200, lambda x: 1.0 - k * x / (x + 3e20))
    assert got == pytest.approx(ref, rel=1e-12, abs=1e-30)


@pytest.mark.parametrize("seed", range(20))
def test_sigma_mode_leak_is_lk1_rhs(seed):
    r = random.Random(seed)
    y, m = _point(r)
    lam = r.uniform(0.05, 20)
    g = lambda x: 0.3 + 0.5 * x / (x + 1e20)  # noqa: E731
    got = ss.shell_rhs(1e12, y, m, S200, lambda x, v: g(x), lam, CB, "sigma")
    ref = lk.leak_rhs(0.0, y, m, S200, g, lam, CB)
    assert got == pytest.approx(ref, rel=1e-12, abs=1e-30)


@pytest.mark.parametrize("seed", range(20))
def test_effective_speed_is_shell_speed_capped_by_age(seed):
    r = random.Random(seed)
    rad, v, t = 10 ** r.uniform(18, 22), r.uniform(-1e8, 1e8), 10 ** r.uniform(9, 16)
    assert ss.effective_speed(rad, v, t, S200, "own") == max(abs(v), rad / t)
    assert ss.effective_speed(rad, v, t, S200, "sigma") == S200


def test_sigma_node_on_grid():
    lv = ss.v_grid(S200)
    assert np.any(np.abs(lv - log(S200, 10)) < 1e-9)
    assert lv[0] <= log(ss.V_LO, 10) + 1e-9 and lv[-1] >= log(ss.V_HI, 10) - 1e-9


def test_table_at_sigma_is_zr1_factory():
    """Known limit through the general table: v_s = sigma gives TH1's ZR1 burned share at the nodes."""
    m, q = 0.3, 0.17
    lr = np.linspace(log(0.5 * th.R0, 10), log(2.0 * th.R_OUT, 10), 36)
    tab = ss.burned_table(m, S200, q, lr[::5], [log(S200, 10)])
    ref = th.zr1_burned_factory(q, S200)(m)
    for x, b in zip(lr[::5], tab[:, 0]):
        assert b == pytest.approx(ref(10.0**x), rel=1e-10)


@pytest.mark.parametrize("m", [0.003, 0.1, 1.0])
def test_faster_shell_burns_less(m):
    """FGQ eq. 17 sign: at fixed R the burned share never rises with shell speed (it saturates where the protons
    have cooled to the Compton floor) and falls somewhere in the range."""
    lr = np.array([log(x * wc.PC, 10) for x in (1.0, 10.0, 100.0)])
    lv = np.log10(np.array([1.0, 10.0, 100.0, 1000.0]) * wc.KM)
    tab = ss.burned_table(m, S200, 0.0, lr, lv)
    assert np.all(np.diff(tab, axis=1) <= 1e-9)  # saturated share carries ~1e-12 integration noise on Linux (rtol 1e-8)
    assert np.any(np.diff(tab, axis=1) < -1e-3)


def test_burned_radius_scales_as_fgq_eq17():
    """Independent route: at FGQ's own settings (L = 1e46, v_in = 30,000 km/s) the 50%-burned radius moves as
    v_s^-1.4 (FGQ eq. 17 with t_flow = R/v_s), within 10%."""
    v_in = v0 = 3.0e4 * wc.KM
    lum = 1e46

    def r50(vs):
        from scipy.optimize import brentq
        f = lambda lr: zr.proton_loss(lum, 10**lr, vs, v_in, v0, 0.0, 10**lr / vs) - 0.5  # noqa: E731
        return 10 ** brentq(f, log(1e-3 * wc.PC, 10), log(1e4 * wc.PC, 10), xtol=1e-8)
    assert r50(200 * wc.KM) / r50(1000 * wc.KM) == pytest.approx(5**1.4, rel=0.1)


@pytest.mark.parametrize("seed", range(20))
def test_rest_phase_lift_time_matches_closed_form(seed):
    """Constant b, no leak: the resting ODE reaches push = weight at TH1's closed-form lift time."""
    r = random.Random(seed)
    b, m = r.uniform(0.0, 0.9), r.uniform(0.01, 0.9)
    bf = lambda x, v: b  # noqa: E731

    def lift(t, y, *a):
        return ss.push_minus_weight(t, y[0], m, S200, bf, "own", th.R0)
    lift.terminal = True
    sol = solve_ivp(ss.rest_rhs, (0.0, 1e20), [0.0], args=(m, S200, bf, INF, 0.0, "own", th.R0),
                    rtol=1e-12, atol=1e-30, events=lift)
    assert sol.t_events[0][0] == pytest.approx(th.lift_time(m, S200, lambda x: b, 0.0), rel=1e-8)


def test_burned_everywhere_gives_king():
    t = ss.threshold(S200, lambda m: (lambda r, v: 1.0), mode="own", lo=0.5, hi=3.0)
    assert t == pytest.approx(th.king_threshold_closed(S200), rel=0.01)


def test_kept_everywhere_matches_th1():
    t = ss.threshold(S200, lambda m: (lambda r, v: 0.0), mode="own", lo=1e-4, hi=0.1)
    assert t == pytest.approx(th.threshold(S200, th.const_factory(0.0)), rel=0.015)


def test_constant_share_with_leak_matches_lk1():
    lam = lk.lam_of_open_fraction(0.5)
    t = ss.threshold(S200, lambda m: (lambda r, v: 0.17), lam, CB, mode="sigma")
    assert t == pytest.approx(lk.threshold(S200, th.const_factory(0.17), lam, CB), rel=0.015)
