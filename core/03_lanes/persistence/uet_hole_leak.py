"""Wave LK1 (topic 0.2): how much open sky must the hot bubble leak through for the threshold to return to M_sigma?

Question (author 2026-12-05, "Model energy leakage", then "คำนวณเลย"): TH1 found that with ZR1's burned share a
smooth bulge is cleared by a hole 60-400 times lighter than M_sigma, because the kept heat stays in the bubble. If
the bubble leaks heat through low-density channels (non-spherical gas), what open fraction of the sky brings the
threshold back near M_sigma?

Field (passages read; `topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_UNCOOLED_THRESHOLD_2026-12-05.md`):
- Zubovas & Nayakshin 2014 (1403.3933) sec. 2.4: bubble energy escapes in t_esc = (R/c_b)(4 pi/(3 Omega)) = lambda R/c_b
  (eq. 6), Omega the solid angle open for direct escape; with c_b ~ v_w the force on the shell becomes ~lambda L/c
  (eq. 11), so the threshold returns to ~King's. Their cubic (eq. 8) 3v^3 + 10 sigma^2 v + (c_b/lambda)(v^2 + 2 sigma^2)
  = eta G L/(2 f_g sigma^2).
- Tartenas et al. 2025 (2511.15380): turbulent multi-phase runs, dense gas feels mostly momentum; growth self-regulates
  near 0.7 M_sigma, rising by a few over episodes.
The field already answers that leakage restores ~M_sigma; this wave puts the leak into the chain's own equations
(ZR1 burned share, TH1 shell) and asks for the open fraction. Not UET-distinct.

Model [AI derivation; checked in core/05_tests/physics/test_hole_leak.py]
TH1's shell equations plus Zubovas & Nayakshin's leak:
    d(A R v)/dt = b L/c + 2E/R - W,     dE/dt = k eta L/2 - 2E v/R - E c_b/(lambda R),   lambda = 4 pi/(3 Omega).
c_b = sqrt(5/16) v_in: sound speed of the strong-shock gas (T = 3 mu m_p v^2/(16 k), gamma = 5/3), v_in = WH1's
wind speed at r_h (0.153c). The leaked heat does no further work on the shell (AI choice).
Limits: lambda -> infinity gives TH1; lambda -> 0 leaves only the burned push b L/c, threshold (1 + R_out^2/(2 sigma^2
t_S^2))/b. Kept-only coasting solution R = v t: (v^2 + 2 sigma^2)(3v + c_b/lambda) = eta G L/(2 f_g sigma^2) (our
energy bookkeeping; Zubovas & Nayakshin's eq. 8 has the same structure with different gravity-work coefficients).
Resting shell, criterion (1 pc -> 1 kpc within t_S) and b(R) at each hole's own luminosity are TH1's.

Numbers (sigma = 200 km/s, c_b = 0.085c, start radius 1 pc unless stated; bisection step 0.7%):
    open fraction of sky      1.0    0.5    0.3    0.2    0.1    0.05   0.02   0.01
    threshold, ZR1 q = 0.17   1.84   1.21   1.00   1.00   1.00   1.00   0.99   0.97   (x M_sigma)
    threshold, ZR1 q = 0      2.18   1.27   1.00   1.00   1.00   1.00   0.99   0.97
    open fraction for 0.5 M_sigma (q = 0.17): 8e-4; threshold equals M_sigma at 0.067
    start-radius check (q = 0.17; open 1.0 / 0.2 / 0.02): 1 pc 1.86 / 1.01 / 0.99; 10 pc 1.86 / 1.01 / 0.081;
    30 pc 1.86 / 0.81 / 0.065
Reading [AI inference]: once the bubble leaks, a hole near M_sigma is luminous enough that its wind is burned
within ~10 pc (kept share < 0.4%), and there only the burned push L/c acts: the shell cannot leave unless m >~ 1,
which is King's gate. With 20% or more of the sky open the threshold is 0.8-1.9 M_sigma for every start radius
tried; a fully open sky overshoots (~1.9-2.2) because far out only 17% of the push is burned momentum and leaked
heat does not push. With only a few % open, the answer depends on whether the shell starts inside the burned zone
(0.99 at 1 pc, 0.07-0.08 at 10-30 pc), so it is not settled by this model.

Where it fails: Zubovas & Nayakshin's escape law is a quasi-spherical toy; one open fraction for all radii; c_b
ignores the burned share's cooling of the bubble; the leaked heat is lost; thin shell, no hole gravity.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import exp, log, pi, sqrt

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

th = importlib.import_module("core.03_lanes.persistence.uet_hole_threshold")
wc, wh = th.wc, th.wh


def bubble_sound_speed(sigma=200.0 * wc.KM) -> float:
    w = wh.make_wind()
    rh = wc.r_influence(wc.m_sigma(sigma), sigma)
    st = wh.state_at(w, rh, wh.integrate(w, rh))
    return sqrt(5.0 / 16.0) * st["v_over_c"] * wc.C


def lam_of_open_fraction(f_open: float) -> float:
    """lambda = 4 pi/(3 Omega) with Omega = 4 pi f_open."""
    return 1.0 / (3.0 * f_open)


def leak_rhs(t, y, m, sigma, b_of_r, lam, c_b, eta=wc.ETA, f_g=wc.F_G):
    r, p, e = y
    d = th.shell_rhs(t, y, m, sigma, b_of_r, eta, f_g)
    d[2] -= e * c_b / (lam * r)
    return d


def resting_heat(t, m, sigma, b_of_r, lam, c_b, e0, r0=th.R0, eta=wc.ETA):
    """Heat of the bubble while the shell rests at r0: relaxes to E_max = k eta L lambda r0/(2 c_b)."""
    k = 1.0 - b_of_r(r0)
    lum = th.weight(sigma) * m * wc.C
    tau = lam * r0 / c_b
    e_max = k * eta * lum / 2.0 * tau
    return e_max + (e0 - e_max) * exp(-t / tau)


def lift_time(m, sigma, b_of_r, lam, c_b, e0, r0=th.R0, eta=wc.ETA):
    w = th.weight(sigma)
    b = b_of_r(r0)
    e_need = (w - b * w * m) * r0 / 2.0
    if e0 >= e_need:
        return 0.0
    k = 1.0 - b
    tau = lam * r0 / c_b
    e_max = k * eta * w * m * wc.C / 2.0 * tau
    if e_max <= e_need:
        return float("inf")
    return tau * log((e_max - e0) / (e_max - e_need))


def run_shell(m, sigma, b_of_r, lam, c_b, t_end, r0=th.R0, r_out=th.R_OUT, rtol=1e-9, max_rests=200):
    def out(t, y, *args):
        return y[0] - r_out
    out.terminal, out.direction = True, 1

    def back(t, y, *args):
        return y[0] - r0 * (1.0 - 1e-9)
    back.terminal, back.direction = True, -1
    w = th.weight(sigma)
    t, e = 0.0, 0.0
    for _ in range(max_rests):
        dt = lift_time(m, sigma, b_of_r, lam, c_b, e, r0)
        if t + dt >= t_end:
            return False, t_end, r0
        t += dt
        e = max(e, (w - b_of_r(r0) * w * m) * r0 / 2.0) * (1.0 + 1e-9)
        sol = solve_ivp(leak_rhs, (t, t_end), [r0, 0.0, e], args=(m, sigma, b_of_r, lam, c_b), method="LSODA",
                        rtol=rtol, atol=1e-30, events=(out, back))
        if len(sol.t_events[0]):
            return True, sol.t_events[0][0], r_out
        if not len(sol.t_events[1]):
            return False, t_end, sol.y[0, -1]
        t, e = sol.t_events[1][0], sol.y_events[1][0][2]
    return False, t, r0


def threshold(sigma, b_factory, lam, c_b, t_end=None, r_out=th.R_OUT, lo=1e-4, hi=30.0, xtol=3e-3, r0=th.R0):
    t_end = th.salpeter_time() if t_end is None else t_end
    f = lambda lm: run_shell(10.0**lm, sigma, b_factory(10.0**lm), lam, c_b, t_end, r0=r0, r_out=r_out)[0]  # noqa: E731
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


def burned_only_closed(sigma, b, t_end=None, r0=th.R0, r_out=th.R_OUT):
    return th.king_threshold_closed(sigma, t_end, r0, r_out) / b


def coasting_speed(m, sigma, lam, c_b, eta=wc.ETA, f_g=wc.F_G):
    """Root of (v^2 + 2 sigma^2)(3 v + c_b/lambda) = eta G L/(2 f_g sigma^2), kept-only wind (0 if none)."""
    rhs = eta * wc.G * wc.luminosity(m * wc.m_sigma(sigma)) / (2.0 * f_g * sigma**2)
    if 2 * sigma**2 * c_b / lam >= rhs:
        return 0.0
    return brentq(lambda v: (v**2 + 2 * sigma**2) * (3 * v + c_b / lam) - rhs, 0.0, 1e2 * c_b + rhs ** (1 / 3))


def open_fraction_for(target_m, sigma, b_factory, c_b):
    g = lambda lf: threshold(sigma, b_factory, lam_of_open_fraction(10.0**lf), c_b) - target_m  # noqa: E731
    return 10.0 ** brentq(g, -4.0, 0.0, xtol=1e-2)


@dataclass
class Numbers:
    c_b_over_c: float
    thresholds_q017: dict
    thresholds_q0: dict
    open_fraction_for_half_q017: float
    open_fraction_for_one_q017: float
    burned_only_limit_q017_at_1kpc: float


def report(sigma=200.0 * wc.KM, fractions=(1.0, 0.5, 0.3, 0.2, 0.1, 0.05, 0.02, 0.01)) -> Numbers:
    c_b = bubble_sound_speed(sigma)
    f17 = th.zr1_burned_factory(0.17, sigma)
    f0 = th.zr1_burned_factory(0.0, sigma)
    t17 = {fo: threshold(sigma, f17, lam_of_open_fraction(fo), c_b) for fo in fractions}
    t0 = {fo: threshold(sigma, f0, lam_of_open_fraction(fo), c_b) for fo in fractions}
    return Numbers(c_b / wc.C, t17, t0, open_fraction_for(0.5, sigma, f17, c_b), open_fraction_for(1.0, sigma, f17, c_b),
                   1.0 - (1.0 - f17(1.0)(wc.KPC)))


if __name__ == "__main__":
    print(report())
