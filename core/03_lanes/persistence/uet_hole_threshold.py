"""Wave TH1 (topic 0.2): the hole-mass threshold when the shocked wind is only partly burned.

Question (author 2026-12-05, "Derive own threshold", then "คำนวณเลย"): MS1 reproduced King's M_sigma, which needs
a wind whose shocked heat is burned (radiated). ZR1 found the heat mostly burned only inside ~25 pc. What hole mass
lets the swept-up shell clear a smooth isothermal bulge when the burned share is ZR1's b(r), and how small must the
kept share be for the threshold to stay near M_sigma?

Field (passages read; `topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_UNCOOLED_THRESHOLD_2026-12-05.md`):
- King 2010 (0911.1639) eqs. 16, 26-27: d/dt[M_g Rdot] = L/c - weight; M_sigma = f_g kappa sigma^4/(pi G^2);
  eq. 30: an uncooled (energy-driven) shock gives M ~ (2 sigma/(eta c)) M_sigma, "well below the observed relation".
- Faucher-Giguere & Quataert 2012 (1204.2547): two-temperature shocked winds are energy-conserving.
- Zubovas & Nayakshin 2014 (1403.3933), Tartenas et al. 2025 (2511.15380): energy leaking from non-spherical or
  clumpy gas brings the threshold back to ~M_sigma. This wave does not model leakage; a uniform kept share stands
  in for it.
The field already answers the two ends; the wave joins them with the chain's own burned share. Not UET-distinct.

Model [AI derivation; checked in core/05_tests/physics/test_hole_threshold.py]
Singular isothermal bulge, gas fraction f_g: shell mass M_g = A R with A = 2 f_g sigma^2/G, weight W = 4 f_g sigma^4/G
(the hole's own gravity dropped, as in King's far-field form and MS1). Hole at Eddington, L = 4 pi G M c/kappa, so
L/c = W m with m = M/M_sigma.
    d(A R v)/dt = b(R) L/c + 2E/R - W          (burned part pushes as momentum L/c; kept heat E pushes as 4 pi R^2 P,
    dE/dt       = k(R) eta L/2 - 2E v/R          P = E/(2 pi R^3) for gamma = 5/3; k = 1 - b)
b = 1 reduces to King/MS1: d(R Rdot)/dt = 2 sigma^2 (m - 1). b = 0 has the coasting solution R = v t with
v^3 + 2 sigma^2 v = eta G L/(6 f_g sigma^2). The interpolation (b L/c plus kept heat) is an AI choice.
Clearing criterion (AI choice, King 2010 sec. 5.2 uses the same kind of time argument): starting at rest at
R0 = 1 pc, the shell must reach R_out = 1 kpc within the Salpeter time t_S = eta kappa c/(4 pi G (1 - eta)) (4.3e7 yr);
for b = 1 this gives m = 1 + R_out^2/(2 sigma^2 t_S^2) = 1.0065, i.e. King's M_sigma. Whenever the push is below the
weight at R0 the shell rests on the inner gas while the kept heat builds up (AI choice; a shell left to fall from
rest gave thresholds that jumped with the start-up, an artefact).
b(R) is ZR1's burned share (WC2 Coulomb + Compton, flow time R/sigma) evaluated at the trial hole's own luminosity.

Numbers (sigma = 200 km/s, M_sigma = 3.13e8 M_sun, q = electron share at the shock; bisection step 0.7%):
    threshold M/M_sigma, smooth bulge:  burned everywhere 1.011 (closed form 1.0065) | kept everywhere 0.0023 |
    ZR1 q = 0: 0.0023 | q = 0.09: 0.0025 | q = 0.17: 0.0028 | q = 0.5: 0.0046   (7e5 to 1.4e6 M_sun)
    uniform kept share that gives m = 0.5: k = 2.3e-3
    criterion checks: R_out = 5 kpc gives 0.016 (q = 0.17) and 0.013 (kept); t_S/10 gives 0.038 (kept)
Why the chain's burning does not help: a lighter hole has a weaker, thinner wind, which cools even less; at
m = 0.0028 the kept share is 0.77 at 1 pc and 0.83 beyond 10 pc. The shell then only needs ~23 km/s, and the
coasting speed of a kept wind is ~28 km/s already at that mass.
So in a smooth bulge the chain's own burned share gives a threshold 60 to 400 times below M_sigma (all criteria
tried), the same problem as King 2010 eq. 30 and FGQ 2012. Holding the threshold even at half of M_sigma needs all
but ~0.2% of the shocked heat to be lost or leaked; the chain's equations do not supply that, and the field's answer
(leaky or clumpy gas) is an added geometric assumption.

Where it fails: thin spherical shell in a smooth isothermal bulge; no leakage, clumps, star formation or hole gravity;
b(R) uses ZR1's flow time R/sigma rather than the shell's own speed; criterion radius and time are AI choices.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import log, pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

zr = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_resonance")
wc, wh = zr.wc, zr.wh

R0 = 1.0 * wc.PC
R_OUT = 1.0 * wc.KPC


def salpeter_time(eta: float = wc.ETA, kappa: float = wc.KAPPA) -> float:
    return eta * kappa * wc.C / (4.0 * pi * wc.G * (1.0 - eta))


def weight(sigma: float, f_g: float = wc.F_G) -> float:
    return 4.0 * f_g * sigma**4 / wc.G


def shell_rhs(t, y, m, sigma, b_of_r, eta=wc.ETA, f_g=wc.F_G):
    """y = [R, p = A R v, E]."""
    r, p, e = y
    a = 2.0 * f_g * sigma**2 / wc.G
    w = 4.0 * f_g * sigma**4 / wc.G
    v = p / (a * r)
    b = b_of_r(r)
    lc = w * m  # L/c at Eddington
    return [v, b * lc + 2.0 * e / r - w, (1.0 - b) * eta * lc * wc.C / 2.0 - 2.0 * e * v / r]


def lift_time(m, sigma, b_of_r, e0, r0=R0, eta=wc.ETA, f_g=wc.F_G):
    """Resting on the inner gas at r0, the bubble heat grows as k eta L/2; time until push = weight (inf if never)."""
    w = 4.0 * f_g * sigma**4 / wc.G
    b = b_of_r(r0)
    need = (w - b * w * m) * r0 / 2.0 - e0
    if need <= 0.0:
        return 0.0
    gain = (1.0 - b) * eta * w * m * wc.C / 2.0
    return need / gain if gain > 0.0 else float("inf")


def run_shell(m, sigma, b_of_r, t_end, r0=R0, r_out=R_OUT, rtol=1e-9, max_rests=200):
    """Shell starts at rest at r0 and rests on the inner gas whenever it falls back to r0 (AI choice).
    Returns (reached r_out, time, final radius)."""
    def out(t, y, *args):
        return y[0] - r_out
    out.terminal, out.direction = True, 1

    def back(t, y, *args):
        return y[0] - r0 * (1.0 - 1e-9)
    back.terminal, back.direction = True, -1
    t, e = 0.0, 0.0
    for _ in range(max_rests):
        t += lift_time(m, sigma, b_of_r, e, r0)
        if t >= t_end:
            return False, t_end, r0
        wsh = 4.0 * wc.F_G * sigma**4 / wc.G
        e = max(e, (wsh - b_of_r(r0) * wsh * m) * r0 / 2.0) * (1.0 + 1e-9)
        sol = solve_ivp(shell_rhs, (t, t_end), [r0, 0.0, e], args=(m, sigma, b_of_r), method="LSODA",
                        rtol=rtol, atol=1e-30, events=(out, back))
        if len(sol.t_events[0]):
            return True, sol.t_events[0][0], r_out
        if not len(sol.t_events[1]):
            return False, t_end, sol.y[0, -1]
        t, e = sol.t_events[1][0], sol.y_events[1][0][2]
    return False, t, r0


def clears(m, sigma, b_of_r, t_end=None, r_out=R_OUT) -> bool:
    t_end = salpeter_time() if t_end is None else t_end
    return run_shell(m, sigma, b_of_r, t_end, r_out=r_out)[0]


def threshold(sigma, b_factory, t_end=None, r_out=R_OUT, lo=1e-4, hi=3.0, xtol=3e-3):
    """Smallest m = M/M_sigma that clears; b_factory(m) returns b(R) for that hole (its luminosity)."""
    t_end = salpeter_time() if t_end is None else t_end
    f = lambda lm: 0.5 - float(clears(10.0**lm, sigma, b_factory(10.0**lm), t_end, r_out))  # noqa: E731
    a, b = log(lo, 10), log(hi, 10)
    if f(b) > 0:
        raise ValueError("does not clear at hi")
    while b - a > xtol:
        c = 0.5 * (a + b)
        if f(c) < 0:
            b = c
        else:
            a = c
    return 10.0**b


def king_threshold_closed(sigma, t_end=None, r0=R0, r_out=R_OUT):
    t_end = salpeter_time() if t_end is None else t_end
    return 1.0 + (r_out**2 - r0**2) / (2.0 * sigma**2 * t_end**2)


def coasting_speed(m, sigma, eta=wc.ETA, f_g=wc.F_G):
    """Root of v^3 + 2 sigma^2 v = eta G L/(6 f_g sigma^2) with L = L_Edd(m M_sigma)."""
    rhs = eta * wc.G * wc.luminosity(m * wc.m_sigma(sigma)) / (6.0 * f_g * sigma**2)
    return brentq(lambda v: v**3 + 2.0 * sigma**2 * v - rhs, 0.0, 1e3 * sigma + rhs ** (1 / 3))


def zr1_burned_factory(q, sigma, n_grid=36):
    """b(R) for a hole of mass m M_sigma: ZR1's burned share at that hole's luminosity, tabulated in log R."""
    w = wh.make_wind()
    rh = wc.r_influence(wc.m_sigma(sigma), sigma)
    st = wh.state_at(w, rh, wh.integrate(w, rh))
    v_in = st["v_over_c"] * wc.C
    lr = np.linspace(log(0.5 * R0, 10), log(2.0 * R_OUT, 10), n_grid)

    def factory(m):
        lum = wc.luminosity(m * wc.m_sigma(sigma))
        vals = np.array([q + (1.0 - q) * zr.proton_loss(lum, 10.0**x, sigma, v_in, w.v0, q, 10.0**x / sigma)
                         for x in lr])
        return lambda r: float(np.interp(log(r, 10), lr, vals))
    return factory


def const_factory(b):
    return lambda m: (lambda r: b)


def kept_share_for(target_m, sigma):
    """Uniform kept share k (b = 1 - k) whose threshold is target_m."""
    g = lambda lk: threshold(sigma, const_factory(1.0 - 10.0**lk)) - target_m  # noqa: E731
    return 10.0 ** brentq(g, -5.0, -0.3, xtol=1e-2)


@dataclass
class Numbers:
    salpeter_time_yr: float
    king_closed: float
    m_burned_everywhere: float
    m_kept_everywhere: float
    m_zr1_q0: float
    m_zr1_q009: float
    m_zr1_q017: float
    m_zr1_q05: float
    kept_share_for_half: float
    m_sigma_msun: float


def report(sigma=200.0 * wc.KM) -> Numbers:
    return Numbers(salpeter_time() / wc.YR, king_threshold_closed(sigma),
                   threshold(sigma, const_factory(1.0)), threshold(sigma, const_factory(0.0)),
                   threshold(sigma, zr1_burned_factory(0.0, sigma)), threshold(sigma, zr1_burned_factory(0.09, sigma)),
                   threshold(sigma, zr1_burned_factory(0.17, sigma)), threshold(sigma, zr1_burned_factory(0.5, sigma)),
                   kept_share_for(0.5, sigma), wc.m_sigma(sigma) / wc.M_SUN)


if __name__ == "__main__":
    print(report())
