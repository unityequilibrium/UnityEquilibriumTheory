"""Wave SC1: what inflation scale, and what tensor-to-scalar ratio r, does the author's one-Planck-sphere seed set?

Question (topic 0.26, page R14). The author chose (chat 2026-12-04): the capacity of space is fixed
before mass; space starts as one Planck sphere; the seed is counted at the Hubble radius while the
author's horizon (the future event horizon) stays the capacity ceiling ("separate roles", as in CE1).
That is Padmanabhan's CosMIn postulate I_c = 4 pi (Padmanabhan & Padmanabhan 2013, 1302.3226, eqs. 2-4;
Padmanabhan 2016, 1603.08658, eqs. 57-62, read in passages). The field has already answered the main
number (V_inf^1/4 = 1.16e15 GeV in 1302.3226); this wave reproduces it inside UET's records and adds
three things he did not give: the effective-degrees-of-freedom correction, the reheating dependence
and the change made by UET's own thawing psi (C1), and converts each to r.

Derivation [AI derivation; the count is Padmanabhan's]
1. The comoving Hubble radius r_H = 1/(aH) falls during inflation, rises in the radiation and matter
   eras, and falls again once Lambda dominates. Its maximum r_max is at the turn from deceleration
   to acceleration. Modes with k > 1/r_max leave the Hubble radius during inflation and come back
   later; they carry the "cosmic information" I_c. They are the modes that leave between
   r_H = r_max and the end of inflation r_end = 1/(a_end H_inf).
2. Modes in a Hubble volume crossing the Hubble radius number dN = (2/3pi) |d ln r_H| (1603.08658
   eq. 57; also C_HORIZON_MODE_COUNT). Hence I_c = (2/3pi) ln(r_max / r_end).
3. The author's seed: I_c = 4 pi mu with mu = 1 (one Planck sphere, area 4 pi L_P^2). So
   ln(a_end H_inf r_max) = 6 pi^2 mu (Padmanabhan's N_e = 59).
4. After inflation (density rho_inf = 3 M_P^2 H_inf^2, M_P the reduced Planck mass) a reheating phase
   with constant w runs to rho_rh = x rho_inf, then radiation. With entropy conservation,
   rho_r = rho_r0 (g/g0)(gs0/gs)^(4/3) a^-4, so
       a_rh  = (rho_r0/rho_rh)^(1/4) G,   G = (g_rh/g0)^(1/4) (gs0/gs_rh)^(1/3),
       a_end = a_rh x^(1/(3(1+w))).
   Then a_end H_inf = rho_r0^(1/4) G x^e rho_inf^(1/4) / (sqrt3 M_P), e = 1/(3(1+w)) - 1/4, and
       ln rho_inf^(1/4) = 6 pi^2 mu - ln(R_max) - ln( rho_r0^(1/4) G x^e / (sqrt3 M_P H0) ),
   with R_max = max_a 1/(a E(a)), E = H/H0, so r_max = R_max/H0.
   Instant reheating is x = 1; w = 1/3 makes x drop out (radiation-like reheating = instant).
5. Matter + Lambda only (Omega_r -> 0 at the turn): a^3 = Omega_m/(2 Omega_L) and
   R_max^-2 = 3 2^(-2/3) Omega_m^(2/3) Omega_L^(1/3). With G = 1, x = 1 this gives back Padmanabhan's
   rho_L = (4/27) rho_in^(3/2) rho_eq^(-1/2) exp(-36 pi^2) with rho_eq the matter density at equality
   (checked in the tests).
6. Slow-roll inflation: V = (3 pi^2/2) A_s r M_P^4, so r = rho_inf / ((3 pi^2/2) A_s M_P^4).

Nearest known theory: Padmanabhan's CosMIn (above); standard reheating and slow-roll relations
(e.g. Liddle & Leach 2003, astro-ph/0305263 [AI recall, not read this wave]). Not UET-distinct: the
law is Padmanabhan's; the author's choices pick it, they do not change its numbers.
What it does NOT fix: why mu is exactly 1 at the Hubble radius; the reheating history (x, w); the
inflaton potential (r assumes single-field slow roll with V = rho_inf at CMB exit); the Planck mass
when F(psi) != 1 (psi runs use the ratio of R_max only).
AI inputs (Planck 2018 values from memory, not fitted): h = 0.674, Omega_m = 0.315,
Omega_r h^2 = 4.18e-5, A_s = 2.10e-9, M_P = 2.435e18 GeV, g = 106.75 (Standard Model) at reheating,
g0 = 3.363 and gs0 = 3.938 today. The psi runs use the T040 grid at Omega_m = 0.30 (CF1).

Results (report()):
- Instant reheating, no g correction (Padmanabhan's setting): V^1/4 = 1.15e15 GeV, r = 1.6e-6
  (he quotes 1.16e15 with his parameters).
- With the Standard-Model g correction: V^1/4 = 1.46e15 GeV, r = 4.2e-6.
- Reheating with w = 0 (matter-like): V^1/4 grows as x^(-1/12); r reaches today's bound 0.036
  [AI recall] only for x = rho_rh/rho_inf below 1.5e-12. Kination (w = 1) lowers V^1/4 as x^(+1/12).
- UET's thawing psi (200 T040-grid runs allowed by the solar-system tests): R_max is 0.867-1.000
  of LambdaCDM's with the same Omega_m, so V^1/4 rises by up to 15% and r by up to 1.77 times. The large
  shifts come from runs with w0 far from -1 (w0 about -0.3); the T040 best point (w0 = -0.90) gives
  0.981 (V^1/4 +2%, r +8%). Every run keeps r below 1e-5.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize_scalar

# --- AI inputs (Planck 2018 from memory; see docstring) --------------------------------------------
H_LITTLE = 0.674
OMEGA_M = 0.315
OMEGA_R = 4.18e-5 / H_LITTLE**2
A_S = 2.10e-9
M_P = 2.435e18                      # reduced Planck mass, GeV
H0_GEV = 2.1332e-42 * H_LITTLE      # 100 h km/s/Mpc in GeV
G_RH = 106.75
G0 = 3.363
GS0 = 3.938
R_BOUND = 0.036                     # tensor-to-scalar upper bound [AI recall]
MU = 1.0                            # author: one Planck sphere


def rmax_closed(om: float, ol: float) -> float:
    """max_a 1/(a E) for matter + Lambda only: R_max^-2 = 3 2^(-2/3) om^(2/3) ol^(1/3)."""
    return (3.0 * 2.0 ** (-2.0 / 3.0) * om ** (2.0 / 3.0) * ol ** (1.0 / 3.0)) ** -0.5


def rmax_numeric(om: float, orad: float, ol: float | None = None) -> float:
    """max_a 1/(a E) with E^2 = orad a^-4 + om a^-3 + ol (flat if ol is None), by bounded Brent in ln a."""
    if ol is None:
        ol = 1.0 - om - orad

    def a2e2(ln_a: float) -> float:
        a = math.exp(ln_a)
        return orad / a**2 + om / a + ol * a * a

    res = minimize_scalar(a2e2, bounds=(-12.0, 4.0), method="bounded",
                          options={"xatol": 1e-12, "maxiter": 2000})
    return 1.0 / math.sqrt(res.fun)


def rmax_grid(om: float, orad: float, n: int, ol: float | None = None) -> float:
    """Same maximum on a uniform ln a grid with a parabola through the top three points."""
    if ol is None:
        ol = 1.0 - om - orad
    x = np.linspace(-3.0, 1.0, n)
    a = np.exp(x)
    y = orad / a**2 + om / a + ol * a * a
    i = int(np.argmin(y))
    y0, y1, y2 = y[i - 1], y[i], y[i + 1]
    h = x[1] - x[0]
    ymin = y1 - (y2 - y0) ** 2 / (8.0 * (y2 - 2.0 * y1 + y0))
    return 1.0 / math.sqrt(ymin)


def g_factor(g_rh: float = G_RH, g0: float = G0, gs_rh: float | None = None, gs0: float = GS0) -> float:
    if gs_rh is None:
        gs_rh = g_rh
    return (g_rh / g0) ** 0.25 * (gs0 / gs_rh) ** (1.0 / 3.0)


def rho_r0(orad: float = OMEGA_R, h0: float = H0_GEV, mp: float = M_P) -> float:
    return 3.0 * orad * h0 * h0 * mp * mp


def inflation_scale(r_max: float, orad: float = OMEGA_R, mu: float = MU, gfac: float = 1.0,
                    x: float = 1.0, w: float = 1.0 / 3.0, h0: float = H0_GEV, mp: float = M_P) -> float:
    """rho_inf^(1/4) in GeV from ln(a_end H_inf r_max) = 6 pi^2 mu (step 4)."""
    e = 1.0 / (3.0 * (1.0 + w)) - 0.25
    ln_v = (6.0 * math.pi**2 * mu - math.log(r_max)
            - math.log(rho_r0(orad, h0, mp) ** 0.25 * gfac * x**e / (math.sqrt(3.0) * mp * h0)))
    return math.exp(ln_v)


def mode_count(v4: float, r_max: float, orad: float = OMEGA_R, gfac: float = 1.0, x: float = 1.0,
               w: float = 1.0 / 3.0, h0: float = H0_GEV, mp: float = M_P) -> float:
    """I_c = (2/3pi) ln(r_max/r_end) built forward from the history (second route to step 4)."""
    rho_inf = v4**4
    h_inf = math.sqrt(rho_inf / 3.0) / mp
    rho_rh = x * rho_inf
    a_rh = (rho_r0(orad, h0, mp) / rho_rh) ** 0.25 * gfac
    a_end = a_rh * x ** (1.0 / (3.0 * (1.0 + w)))
    r_end = 1.0 / (a_end * h_inf)
    return 2.0 / (3.0 * math.pi) * math.log((r_max / h0) / r_end)


def tensor_ratio(v4: float, a_s: float = A_S, mp: float = M_P) -> float:
    return v4**4 / (1.5 * math.pi**2 * a_s * mp**4)


def padmanabhan_rho_lambda(v4: float, om: float, orad: float, h0: float = H0_GEV, mp: float = M_P,
                           ic: float = 4.0 * math.pi) -> float:
    """1603.08658 eq. 59: rho_L = (4/27) rho_in^(3/2) rho_eq^(-1/2) exp(-9 pi I_c), rho_eq = rho_m(a_eq)."""
    rho_in = v4**4
    rho_eq = 3.0 * om * h0 * h0 * mp * mp * (om / orad) ** 3
    return 4.0 / 27.0 * rho_in**1.5 / math.sqrt(rho_eq) * math.exp(-9.0 * math.pi * ic)


def x_at_bound(w: float = 0.0, gfac: float | None = None, r_bound: float = R_BOUND) -> float:
    """Reheating ratio x at which r reaches r_bound for constant-w reheating."""
    if gfac is None:
        gfac = g_factor()
    rm = rmax_numeric(OMEGA_M, OMEGA_R)
    v1 = inflation_scale(rm, gfac=gfac)                       # x = 1
    v_b = (r_bound * 1.5 * math.pi**2 * A_S * M_P**4) ** 0.25
    e = 1.0 / (3.0 * (1.0 + w)) - 0.25
    return (v_b / v1) ** (-1.0 / e)


# --- UET's thawing psi (C1) ------------------------------------------------------------------------

frw = importlib.import_module("core.03_lanes.scalar_tensor.uet_frw_background")
cf1 = importlib.import_module("core.03_lanes.observation.uet_psi_future_ceiling")


def rmax_psi(bg, psi_i: float, steps_past: int = 1200, n_end: float = 1.0) -> float:
    """max over the run of H(today)/(a H) for a C1 background (no radiation; ratio use only)."""
    N, psi, pi = cf1.run(bg, psi_i, steps_past=steps_past, n_end=n_end)
    H = frw.hubble(bg, psi, pi, np.exp(-3.0 * N))
    i0 = int(np.argmin(np.abs(N)))
    h_today = float(np.interp(0.0, N, H)) if N[i0] != 0.0 else float(H[i0])
    y = np.exp(N) * H / h_today
    i = int(np.argmin(y))
    if 0 < i < len(y) - 1:                                     # parabola through the top three points
        h = N[1] - N[0]
        y0, y1, y2 = y[i - 1], y[i], y[i + 1]
        return 1.0 / (y1 - (y2 - y0) ** 2 / (8.0 * (y2 - 2.0 * y1 + y0)))
    return 1.0 / float(y[i])


@dataclass
class PsiShift:
    xi: float
    psi_i: float
    m_h: float
    ratio: float        # R_max(psi) / R_max(LambdaCDM, same Omega_m)
    w0: float


def psi_grid(om: float = cf1.OM) -> list[PsiShift]:
    ref = rmax_closed(om, 1.0 - om)
    out = []
    for xi in cf1.GRID_XI:
        for psi_i in cf1.GRID_PSI:
            if 1.0 + xi * psi_i * psi_i <= 0.3:
                continue
            for m_h in cf1.GRID_M:
                try:
                    bg, h = frw.calibrated(m_h, xi, psi_i, omega_m0=om, steps=1200)
                    if not frw.allowed_today(h, xi):
                        continue
                    rm = rmax_psi(bg, psi_i)
                    w0, _ = frw.cpl_fit(h)
                except (ValueError, OverflowError, ZeroDivisionError, FloatingPointError):
                    continue
                if math.isfinite(rm):
                    out.append(PsiShift(xi, psi_i, m_h, rm / ref, w0))
    return out


def report() -> dict:
    rm = rmax_numeric(OMEGA_M, OMEGA_R)
    gf = g_factor()
    v_plain = inflation_scale(rm)
    v_g = inflation_scale(rm, gfac=gf)
    shifts = psi_grid()
    ratios = np.array([s.ratio for s in shifts])
    best = [s for s in shifts if (s.psi_i, s.m_h, s.xi) == cf1.BEST][0]
    worst = shifts[int(np.argmin(ratios))]
    out = {
        "R_max": rm,
        "V14_plain_GeV": v_plain, "r_plain": tensor_ratio(v_plain),
        "V14_g_GeV": v_g, "r_g": tensor_ratio(v_g),
        "x_bound_w0": x_at_bound(0.0),
        "psi_runs": len(shifts),
        "psi_ratio_min": float(ratios.min()), "psi_ratio_max": float(ratios.max()),
        "psi_worst_w0": worst.w0, "psi_best_ratio": best.ratio, "psi_best_w0": best.w0,
        "r_max_over_psi_runs": tensor_ratio(v_g / float(ratios.min())),
    }
    for k, v in out.items():
        print(f"{k:16s} {v:.6g}" if isinstance(v, float) else f"{k:16s} {v}")
    return out


if __name__ == "__main__":
    report()
