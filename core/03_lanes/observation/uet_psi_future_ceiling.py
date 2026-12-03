"""Wave CF1: does UET's own thawing psi return to Lambda fast enough for the author's horizon ceiling?

Question (topic 0.26, page R14; author chose "look for the law" in chat 2026-12-03): wave CE1 found that the
future event horizon R_E, used only as a ceiling (no overfill, no area loss), allows a dark-energy past only if
the future becomes Lambda, and that the verdict depends on how fast it does so - which CE1 had to choose by hand.
The parent action already fixes the future: the thawing psi of wave C1 (uet_frw_background.py), confronted in
T040 with DESI DR2 BAO + Pantheon+ (L2 PASS), keeps obeying the same equations after today. Run it forward and
apply the two inequalities, with no chosen future.

Derivation [AI derivation]
1. Same field equations as C1 (Boisseau et al. 2000 eqs. 2.4-2.6), integrated from z = 99 (psi at rest) through
   today to N = ln a = N_end (default 60), same RK4 step. Beyond N_end, H is taken constant (psi has decayed).
2. Comoving event horizon chi(N) = int_N^inf e^-N'/H dN' (trapezoid on the step grid plus the constant-H tail);
   physical R_E = e^N chi, so dR_E/dt = H R_E - 1 and the area rule is H R_E >= 1.
3. Ceiling: energy counted inside R_E <= R_E/(2G) with G = 1/(8 pi F(psi)) (kappa = 1), i.e.
   fill = rho_count R_E^2 / (3 F) <= 1. What counts is open (HC1 counts vacuum only; the author put vacuum in
   "space, kind 1" and matter in "kind 2"; nobody has said which kind a rolling psi is), so three countings:
     'vac'      rho_count = Lambda_eff (the constant part of W: rho* plus Lambda);
     'field'    rho_count = pi^2/2 + W(psi) (all of psi's energy, Lambda_eff included);
     'apparent' rho_count = 3 F0 H^2 - rho_m with F0 today (what a GR observer calls dark energy; CE1's count).
4. Expected [AI, before running]: once psi oscillates its energy dilutes like matter (a^-3); a light psi
   (m < 1.5 H) is overdamped and decays only as a^-(3/2 - sqrt(9/4 - m^2/H^2)).

Nearest known theory: thawing and extended quintessence (Scherrer and Sen 2008; Perrotta, Baccigalupi, Matarrese
1999) run to late times; event-horizon bounds as in CE1. Not UET-distinct: any thawing quintessence with a
positive constant term behaves the same way.
What it does NOT fix: which energy counts (three countings reported); Omega_m (0.30, T040's best); the T040 grid
is reused as an AI grid; radiation is neglected as in C1.

Results (numbers in docs/standard/results/R_CF1_PSI_FUTURE_CEILING.json)
    a. The area never falls on any of the 200 T040-grid points allowed today (min H R_E = 1 within 1e-11).
    b. 'vac' (psi is not counted, like matter): all 200 pass; fill today 0.68 to 0.91, and the fill tends to 1
       from below. T040's best point (w0 = -0.902): 0.874 today.
    c. 'field' (psi counted with the vacuum): 93 of 200 pass. Two ways to fail:
       - future: an overdamped psi (m below critical damping, 1.5 H_inf = 1.255 H0 at Omega_m = 0.3) decays
         slower than matter and overfills for ever after (by 4e-5 at psi_i = 0.1, m = H0); an oscillating psi
         dilutes like matter and approaches 1 from below;
       - today: a large displacement overfills now (T040's best point, psi_i = 0.6, m = 2 H0: 1.013 today).
       Passing runs reach 1 + w0 = 0.19; nearby w0 = -0.90 points pass (psi_i 0.4, m 3: 0.942) or fail
       (psi_i 0.6, m 2: 1.018), so the cut is on (psi_i, m), not on w0.
    d. 'apparent' (CE1's count, what a GR observer calls dark energy) behaves like 'field' (91 of 200 pass).
    So UET's own law makes the future Lambda without a chosen rate: psi rolls to the bottom of U and rho*
    remains. Whether the ceiling then cuts the T040 family depends only on whether a rolling psi counts as space
    (kind 1) or as stuff (kind 2): the author's question. Not UET-distinct.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass

import numpy as np
from scipy.integrate import cumulative_simpson

frw = importlib.import_module("core.03_lanes.scalar_tensor.uet_frw_background")

OM = 0.30
GRID_XI = (0.0, -0.01, -0.003, 0.003, 0.01, 0.02, 0.03, 0.05)   # T040 grid
GRID_PSI = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2)
GRID_M = (0.5, 1.0, 2.0, 3.0, 4.0)
BEST = (0.6, 2.0, -0.003)  # T040 best (psi_i, m/H0, xi_c) at Omega_m = 0.30
TOL = 1e-7  # numerical tolerance; fills tend to 1 only asymptotically (convergence shown in the tests)


def run(bg, psi_i: float, z_i: float = 99.0, steps_past: int = 1200, n_end: float = 60.0):
    """RK4 in N from ln(1/(1+z_i)) to n_end with the past step of frw.integrate; returns N, psi, pi."""
    n0 = -math.log1p(z_i)
    h = -n0 / steps_past
    n_steps = steps_past + int(round(n_end / h))
    N = n0 + h * np.arange(n_steps + 1)
    y = np.empty((n_steps + 1, 2))
    psi, pi = psi_i, 0.0
    y[0] = (psi, pi)
    for k in range(n_steps):
        n = N[k]
        a1, b1 = frw._rhs(bg, n, psi, pi)
        a2, b2 = frw._rhs(bg, n + h / 2, psi + h / 2 * a1, pi + h / 2 * b1)
        a3, b3 = frw._rhs(bg, n + h / 2, psi + h / 2 * a2, pi + h / 2 * b2)
        a4, b4 = frw._rhs(bg, n + h, psi + h * a3, pi + h * b3)
        psi += h / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        pi += h / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        y[k + 1] = (psi, pi)
    return N, y[:, 0], y[:, 1]


@dataclass
class Ceiling:
    N: np.ndarray
    HR: np.ndarray
    fill: dict
    today: int
    w0: float
    wa: float

    def worst(self, key: str, past: bool) -> float:
        sel = self.N <= 0.0 if past else self.N > 0.0
        sel = sel & (self.N <= self.N[-1] - 5.0)  # keep away from the tail
        return float(self.fill[key][sel].max())

    def min_hr(self, past: bool) -> float:
        sel = (self.N <= 0.0) if past else (self.N > 0.0) & (self.N <= self.N[-1] - 5.0)
        return float(self.HR[sel].min())

    def passes(self, key: str) -> bool:
        return (min(self.min_hr(True), self.min_hr(False)) >= 1.0 - TOL
                and max(self.worst(key, True), self.worst(key, False)) <= 1.0 + TOL)


def ceiling(bg, psi_i: float, steps_past: int = 1200, n_end: float = 60.0) -> Ceiling:
    N, psi, pi = run(bg, psi_i, steps_past=steps_past, n_end=n_end)
    rho_m = np.exp(-3.0 * N)
    H = frw.hubble(bg, psi, pi, rho_m)
    integrand = np.exp(-N) / H
    # Simpson from the far end backwards; tail beyond n_end is e^-N/H at constant H
    back = cumulative_simpson(integrand[::-1], x=-N[::-1], initial=0.0)[::-1]
    chi = back + integrand[-1]
    R = np.exp(N) * chi
    HR = H * R
    F = bg.F(psi)
    today = int(np.argmin(np.abs(N)))
    F0 = float(F[today])
    fill = {
        "vac": bg.lambda_eff * R**2 / (3.0 * F),
        "field": (0.5 * pi**2 + bg.W(psi)) * R**2 / (3.0 * F),
        "apparent": (3.0 * F0 * H**2 - rho_m) * R**2 / (3.0 * F0),
    }
    hist = frw.history(bg, psi_i, steps=steps_past)
    w0, wa = frw.cpl_fit(hist)
    return Ceiling(N, HR, fill, today, w0, wa)


def grid(om: float = OM):
    """All T040-grid points allowed today (Cassini, LLR, T001), with their ceilings."""
    out = []
    for xi in GRID_XI:
        for psi_i in GRID_PSI:
            if 1.0 + xi * psi_i * psi_i <= 0.3:
                continue
            for m_h in GRID_M:
                try:
                    bg, h = frw.calibrated(m_h, xi, psi_i, omega_m0=om, steps=1200)
                    if not frw.allowed_today(h, xi):
                        continue
                    c = ceiling(bg, psi_i)
                except (ValueError, OverflowError, ZeroDivisionError, FloatingPointError):
                    continue
                if not np.all(np.isfinite(c.HR)):
                    continue
                out.append((xi, psi_i, m_h, c))
    return out


def report() -> None:
    bg, _ = frw.calibrated(BEST[1], BEST[2], BEST[0], omega_m0=OM, steps=1200)
    c = ceiling(bg, BEST[0])
    print(f"T040 best (psi_i, m/H0, xi) = {BEST}: w0 {c.w0:.3f} wa {c.wa:.3f}  H R_E today {c.HR[c.today]:.4f}")
    for k in ("vac", "field", "apparent"):
        print(f"  {k:8s} fill today {c.fill[k][c.today]:.4f} max past {c.worst(k, True):.4f} "
              f"max future {c.worst(k, False):.6f} pass {c.passes(k)}")
    print(f"  min H R_E past {c.min_hr(True):.6f} future {c.min_hr(False):.9f}")
    rows = grid()
    print(f"allowed grid points: {len(rows)}")
    for k in ("vac", "field", "apparent"):
        worst = [max(r.worst(k, True), r.worst(k, False)) for *_, r in rows]
        today = [r.fill[k][r.today] for *_, r in rows]
        n_pass = sum(r.passes(k) for *_, r in rows)
        print(f"  {k:8s} pass {n_pass}/{len(rows)}; worst fill {min(worst):.6f} .. {max(worst):.4f}; "
              f"today {min(today):.4f} .. {max(today):.4f}; over 1 today: {sum(t > 1 for t in today)}")
    hr = [min(r.min_hr(True), r.min_hr(False)) for *_, r in rows]
    print(f"  min H R_E over all points {min(hr):.9f}")
    w0s = [r.w0 for *_, r in rows]
    print(f"  w0 range on allowed grid {min(w0s):.3f} .. {max(w0s):.3f}")

if __name__ == "__main__":
    report()
