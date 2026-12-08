"""Wave SS1 (topic 0.2): the hole-mass threshold when the burned share follows the shell's own speed.

Question (author 2026-12-06, "Test shell speed", then "คำนวณเลย"): TH1 and LK1 took ZR1's burned share b(R) with the
flow time fixed at R/sigma. FGQ 2012 eq. (17) puts the burned zone at R ~ L/v_s^1.4 (checked in
`topics/0.2_Black_Hole_Physics/Doc/FGQ_GAP_CHECK_2026-12-06.md`), so a slow shell burns more and a fast shell less.
What happens to the TH1 (no leak) and LK1 (leaking bubble) thresholds when b uses the shell's own speed?

Field (passages read): Faucher-Giguere & Quataert 2012 (1204.2547) sec. 2.2: flow time t_flow = R_s/v_s, shocked-wind
density eq. (14) n ~ L/(pi R^2 v_s v_in c m_p), effective proton cooling time eq. (17). King 2010 (0911.1639) and
Zubovas & Nayakshin 2014 (1403.3933) as in TH1/LK1. The field already treats the burned share as set by the outflow's
own speed (FGQ); this wave only feeds that into the chain's shell. Not UET-distinct.

Model [AI derivation; checked in core/05_tests/physics/test_hole_shell_speed.py]
Same shell as TH1 with LK1's leak term (lambda = inf gives TH1):
    d(A R v)/dt = b L/c + 2E/R - W,    dE/dt = (1 - b) eta L/2 - 2E v/R - E c_b/(lambda R)
b(R, v_s) = q + (1 - q) x ZR1's proton heat loss within R/v_s, with the shocked-wind density taken at v_s
(ZR1's `proton_loss`; ZR1 itself used v_s = sigma). Speed fed in (AI choice):
    v_s = max(|Rdot|, R/t)   (t = time since the hole switched on; heat cannot have sat longer than that),
and v_s = sigma reproduces TH1/LK1 through the same code path. While the shell rests at R0 (push below weight),
Rdot = 0, so v_s = R0/t: the longer it rests, the more of the new heat burns. Rest phase integrated as an ODE in E.
b is tabulated per hole mass on a grid in log R (as TH1) and log v_s (0.01 to 1e4 km/s, sigma on a node), bilinear.

Numbers: see `report()` and the wave note `topics/0.2_Black_Hole_Physics/Doc/SS1_SHELL_SPEED_2026-12-06.md`.

Where it fails: thin spherical shell, smooth isothermal bulge; the speed feeding b and the age cap are AI choices;
the density at v_s is FGQ's steady-flow estimate; leak as in LK1 (open fraction is gas geometry, not fixed by UET).
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import log

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import RegularGridInterpolator

th = importlib.import_module("core.03_lanes.persistence.uet_hole_threshold")
lk = importlib.import_module("core.03_lanes.persistence.uet_hole_leak")
wc, wh, zr = th.wc, th.wh, th.zr

V_LO, V_HI = 0.01 * wc.KM, 1.0e4 * wc.KM


def wind_at_rh(sigma):
    w = wh.make_wind()
    rh = wc.r_influence(wc.m_sigma(sigma), sigma)
    st = wh.state_at(w, rh, wh.integrate(w, rh))
    return st["v_over_c"] * wc.C, w.v0


def v_grid(sigma, step=0.4):
    """log10 v_s nodes from V_LO to V_HI with sigma exactly on a node."""
    ls = log(sigma, 10)
    lo = ls - step * np.ceil((ls - log(V_LO, 10)) / step)
    hi = ls + step * np.ceil((log(V_HI, 10) - ls) / step)
    return np.round(np.arange(lo, hi + 0.5 * step, step), 12)


def burned_table(m, sigma, q, lr, lv):
    v_in, v0 = wind_at_rh(sigma)
    lum = wc.luminosity(m * wc.m_sigma(sigma))
    out = np.empty((len(lr), len(lv)))
    for i, x in enumerate(lr):
        r = 10.0**x
        for j, y in enumerate(lv):
            vs = 10.0**y
            out[i, j] = q + (1.0 - q) * zr.proton_loss(lum, r, vs, v_in, v0, q, r / vs)
    return out


def speed_factory(q, sigma, n_r=36, step=0.4):
    """factory(m) -> b(R, v_s) for that hole's luminosity; same R grid as TH1's zr1_burned_factory."""
    lr = np.linspace(log(0.5 * th.R0, 10), log(2.0 * th.R_OUT, 10), n_r)
    lv = v_grid(sigma, step)
    cache = {}

    def factory(m):
        if m not in cache:
            interp = RegularGridInterpolator((lr, lv), burned_table(m, sigma, q, lr, lv))
            cache[m] = interp
        f = cache[m]

        def b(r, vs):
            x = min(max(log(r, 10), lr[0]), lr[-1])
            y = min(max(log(vs, 10), lv[0]), lv[-1])
            return float(f((x, y)))
        return b
    return factory


def effective_speed(r, v, t, sigma, mode):
    if mode == "sigma":
        return sigma
    return max(abs(v), r / t if t > 0.0 else float("inf"))


def shell_rhs(t, y, m, sigma, bfun, lam, c_b, mode, eta=wc.ETA, f_g=wc.F_G):
    """y = [R, p = A R v, E]; lam = inf switches the leak off (TH1)."""
    r, p, e = y
    a = 2.0 * f_g * sigma**2 / wc.G
    w = th.weight(sigma, f_g)
    v = p / (a * r)
    b = bfun(r, effective_speed(r, v, t, sigma, mode))
    lc = w * m
    leak = 0.0 if lam == float("inf") else e * c_b / (lam * r)
    return [v, b * lc + 2.0 * e / r - w, (1.0 - b) * eta * lc * wc.C / 2.0 - 2.0 * e * v / r - leak]


def rest_rhs(t, y, m, sigma, bfun, lam, c_b, mode, r0, eta=wc.ETA):
    """Heat of the bubble while the shell rests at r0 (Rdot = 0)."""
    b = bfun(r0, effective_speed(r0, 0.0, t, sigma, mode))
    lc = th.weight(sigma) * m
    leak = 0.0 if lam == float("inf") else y[0] * c_b / (lam * r0)
    return [(1.0 - b) * eta * lc * wc.C / 2.0 - leak]


def push_minus_weight(t, e, m, sigma, bfun, mode, r0):
    w = th.weight(sigma)
    b = bfun(r0, effective_speed(r0, 0.0, t, sigma, mode))
    return b * w * m + 2.0 * e / r0 - w


def run_shell(m, sigma, bfun, t_end, lam=float("inf"), c_b=0.0, mode="own", r0=th.R0, r_out=th.R_OUT,
              rtol=1e-8, max_rests=200):
    """Starts at rest at r0 (t = 0 hole switch-on); rests whenever it falls back. Returns (reached, t, R)."""
    def out(t, y, *args):
        return y[0] - r_out
    out.terminal, out.direction = True, 1

    def back(t, y, *args):
        return y[0] - r0 * (1.0 - 1e-9)
    back.terminal, back.direction = True, -1

    def lift(t, y, *args):
        return push_minus_weight(t, y[0], m, sigma, bfun, mode, r0)
    lift.terminal, lift.direction = True, 1
    t, e = 0.0, 0.0
    t_start = 1e-6 * t_end
    for _ in range(max_rests):
        if push_minus_weight(max(t, t_start), e, m, sigma, bfun, mode, r0) < 0.0:
            rs = solve_ivp(rest_rhs, (max(t, t_start), t_end), [e], args=(m, sigma, bfun, lam, c_b, mode, r0),
                           method="LSODA", rtol=rtol, atol=1e-30, events=lift)
            if not len(rs.t_events[0]):
                return False, t_end, r0
            t, e = rs.t_events[0][0], rs.y_events[0][0][0]
        t = max(t, t_start)
        w = th.weight(sigma)
        b0 = bfun(r0, effective_speed(r0, 0.0, t, sigma, mode))
        e = max(e, (w - b0 * w * m) * r0 / 2.0) * (1.0 + 1e-9)
        sol = solve_ivp(shell_rhs, (t, t_end), [r0, 0.0, e], args=(m, sigma, bfun, lam, c_b, mode),
                        method="LSODA", rtol=rtol, atol=1e-30, events=(out, back))
        if len(sol.t_events[0]):
            return True, sol.t_events[0][0], r_out
        if not len(sol.t_events[1]):
            return False, t_end, sol.y[0, -1]
        t, e = sol.t_events[1][0], sol.y_events[1][0][2]
    return False, t, r0


def threshold(sigma, factory, lam=float("inf"), c_b=0.0, mode="own", t_end=None, r0=th.R0, r_out=th.R_OUT,
              lo=1e-4, hi=30.0, xtol=3e-3):
    t_end = th.salpeter_time() if t_end is None else t_end
    f = lambda lm: run_shell(10.0**lm, sigma, factory(10.0**lm), t_end, lam, c_b, mode, r0, r_out)[0]  # noqa: E731
    a, b = log(lo, 10), log(hi, 10)
    if not f(b):
        raise ValueError("does not clear at hi")
    while b - a > xtol:
        c = 0.5 * (a + b)
        if f(c):
            b = c
        else:
            a = c
    return 10.0**b


@dataclass
class Numbers:
    no_leak_sigma_q017: float
    no_leak_own_q0: float
    no_leak_own_q017: float
    leak_sigma_q017: dict
    leak_own_q017: dict
    leak_own_q017_r0_10pc: dict


def report(sigma=200.0 * wc.KM, fractions=(1.0, 0.5, 0.2, 0.05, 0.02)) -> Numbers:
    c_b = lk.bubble_sound_speed(sigma)
    f17 = speed_factory(0.17, sigma)
    f0 = speed_factory(0.0, sigma)
    lam = lk.lam_of_open_fraction
    return Numbers(
        threshold(sigma, f17, mode="sigma"), threshold(sigma, f0), threshold(sigma, f17),
        {fo: threshold(sigma, f17, lam(fo), c_b, mode="sigma") for fo in (1.0, 0.02)},
        {fo: threshold(sigma, f17, lam(fo), c_b) for fo in fractions},
        {fo: threshold(sigma, f17, lam(fo), c_b, r0=10.0 * wc.PC) for fo in (1.0, 0.2, 0.02)})


if __name__ == "__main__":
    print(report())
