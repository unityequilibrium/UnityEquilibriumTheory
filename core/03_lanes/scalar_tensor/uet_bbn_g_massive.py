"""Wave BG3 (core): the BBN window on xi_c for dark-matter psi at the masses the field still allows (1e-21 to 1e-18 eV).

Question: BG2 (uet_bbn_g_threshold) added the e+e- kick between BBN and the late frozen psi, but only for masses whose
oscillation starts after annihilation (m <~ 1e-21 eV). The field's lower limit for all of the dark matter is near
2e-20 eV (Lyman-alpha, Rogers & Peiris 2021 [recall]). Above 1e-21 eV psi starts to oscillate while the pairs are still
annihilating, so the kick and the mass term act together. What is the BBN window on xi_c there?

Physics in words (before the numbers): while H >> m nothing changes from BG2, so as long as psi is still frozen at
the weak freeze-out (m <~ 1e-17 eV; H at 0.67 MeV is about 2e-16 eV) the node of psi near xi_c ~ -2.3 should still
come before oscillation, and the negative edge should stay near -2 (guess, not a result). The dark-matter amount now
depends on xi_c too, because psi and psi_N at oscillation onset both carry the kick; the solve treats them together.

Field: Sibiryakov, Sorensen & Yu, arXiv:2006.04820 (text read): including the induced mass "strengthens" the bound at
m <~ 1e-22 eV, weakens it by up to two orders at m >~ 1e-18 eV and shows "non-trivial features" in between; numbers
in figures not read. Not UET-distinct.

[AI derivation; core/05_tests/physics/test_uet_bbn_g_massive.py]
1. Early part, 150 MeV to 2 keV, on the plasma of uet_xi_sign (e+-, mu+-, photons, neutrinos):
   psi_NN + (3 - 1.5 (1 + w)) psi_N + [(m / H)^2 - 3 xi_c Sigma] psi = 0, psi = 1, psi_N = 0 at the start.
   H(N) = H_end exp(-1.5 int_{N_end}^{N} (1 + w) dN'), with H_end from photons plus the plasma's own T_nu at 2 keV
   (the e+- remnant there is below 1e-30 of rho); checked against BG1's background (test).
2. Late part, from 2 keV: BG1's radiation + matter background (a = T0 / T after annihilation, T0 = 2.7255 K [recall]),
   psi_NN = -(3 + H_N / H) psi_N - (m / H)^2 psi from the early part's (psi, psi_N) until m / H = 3000, then rho a^3 is
   carried to today (BG1 step 2; the matter trace term after 2 keV is dropped as in BG1).
3. Linear, so psi_pre = sqrt(Omega_c / Omega_psi(psi_pre = 1)) and psi(T_BBN) = psi_pre g(T_BBN). The BBN shift is
   s = xi_c psi(T_BBN)^2 (1 + 2 psi_N / psi) (2006.04820 eq. 54 rate term, as BG2) at T_BBN = 0.67 MeV, with the
   2-sigma band -0.0476 <= s <= 0.0638 (Alvey et al. 2020).
Result (0.67 MeV, rate term included): negative edge of the allowed interval around 0 is -1.60 (1e-22 eV, BG2 -1.59),
-1.97 (1e-21), -2.26 (1e-20), -2.34 (2e-20), -2.58 (1e-19), -2.69 (1.5e-19), -2.85 (2e-19); then it jumps past -12:
at 3e-19 eV xi_c = -14 is the first excluded integer, at 1e-18 eV -31 (the mass term at onset damps the node). This
matches the field's text in direction (stronger at low m, weaker at m >~ 1e-18 eV, features in between).
What the action does not fix: xi_c, m_psi (route A is an AI working choice).
"""

from __future__ import annotations

import functools
import importlib
import math

import numpy as np
from scipy.integrate import cumulative_trapezoid, solve_ivp
from scipy.interpolate import CubicSpline

xs = importlib.import_module("core.03_lanes.scalar_tensor.uet_xi_sign")
bg = importlib.import_module("core.03_lanes.scalar_tensor.uet_bbn_g_misalignment")
b2 = importlib.import_module("core.03_lanes.scalar_tensor.uet_bbn_g_threshold")

M_EV = bg.M_REDUCED_GEV * 1e9
T0_EV = 2.7255 * 8.617333262e-5  # [recall] CMB temperature today, eV
T_HAND = 0.002  # MeV, hand-over to BG1's background


@functools.lru_cache(maxsize=4)
def history(t_start=150.0, t_end=T_HAND, n=1500):
    """(N, Sigma, w, T, ln H) on the plasma grid; H in eV."""
    n_grid, sigma, w, temps, t_nu = xs.plasma_species(xs.SPECIES_MU, t_start=t_start, t_end=t_end, n=n)
    rho_end = (np.pi**2 / 15.0 * temps[-1] ** 4 + xs.G_NU * np.pi**2 / 30.0 * t_nu[-1] ** 4) * 1e24  # eV^4
    ln_h_end = 0.5 * math.log(rho_end / 3.0) - math.log(M_EV)
    integ = cumulative_trapezoid(-1.5 * (1.0 + w), n_grid, initial=0.0)
    ln_h = ln_h_end + integ - integ[-1]
    return n_grid, sigma, w, temps, ln_h


def early(m_ev, xi_c, hist):
    n_grid, sigma, w, _, ln_h = hist
    s_fn, w_fn, lh_fn = CubicSpline(n_grid, sigma), CubicSpline(n_grid, w), CubicSpline(n_grid, ln_h)

    def rhs(n, y):
        mu2 = (m_ev * math.exp(-lh_fn(n))) ** 2
        return [y[1], -(3.0 - 1.5 * (1.0 + w_fn(n))) * y[1] - (mu2 - 3.0 * xi_c * s_fn(n)) * y[0]]

    return solve_ivp(rhs, [n_grid[0], n_grid[-1]], [1.0, 0.0], rtol=1e-10, atol=1e-13,
                     method="DOP853", dense_output=True)


def late_omega(m_ev, psi, psin, t_hand_mev=T_HAND, stop=3000.0):
    """Omega_psi today from (psi, psi_N) at the hand-over, on BG1's background (units of H_0 and reduced M)."""
    mu = m_ev / bg.H0_EV
    n0 = math.log(T0_EV / (t_hand_mev * 1e6))
    n1 = bg.n_at_mu_over_h(mu, stop)
    if n1 <= n0:
        raise ValueError("hand-over after m / H = stop")

    def rhs(n, y):
        hh = bg.h_of_n(n)
        return [y[1], -(3.0 + bg.hn_over_h(n)) * y[1] - (mu / hh) ** 2 * y[0]]

    sol = solve_ivp(rhs, (n0, n1), [psi, psin], method="DOP853", rtol=1e-10, atol=1e-14)
    p, pn = sol.y[:, -1]
    hh = bg.h_of_n(n1)
    rho = 0.5 * (hh * hh * pn * pn + mu * mu * p * p)
    return rho * math.exp(3 * n1) / 3.0


def bbn_shift(m_ev, xi_c, hist=None, t_bbn=b2.T_WEAK, rate=True):
    """s = xi_c psi(T_BBN)^2 (1 + 2 psi_N/psi if rate) for psi as all of the dark matter; also returns psi_pre."""
    hist = history() if hist is None else hist
    sol = early(m_ev, xi_c, hist)
    psi_h, psin_h = sol.y[:, -1]
    psi_pre = math.sqrt(bg.OMEGA_C / late_omega(m_ev, psi_h, psin_h, t_hand_mev=float(hist[3][-1])))
    g, gn = sol.sol(b2.n_at_t(hist[:4], t_bbn))
    fac = g * g + (2.0 * g * gn if rate else 0.0)
    return xi_c * psi_pre**2 * fac, psi_pre


def _allowed(m_ev, xi_c, hist):
    s, _ = bbn_shift(m_ev, xi_c, hist)
    return b2.S_LO <= s <= b2.S_HI


def negative_edge(m_ev, hist=None, step=0.1, xi_min=-12.0):
    """Edge of the connected allowed interval below 0 (grid, then bisection to 1e-3)."""
    hist = history() if hist is None else hist
    prev, x = 0.0, -step
    while x >= xi_min:
        if not _allowed(m_ev, x, hist):
            lo, hi = prev, x
            while abs(hi - lo) > 1e-3:
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if _allowed(m_ev, mid, hist) else (lo, mid)
            return lo
        prev, x = x, x - step
    return xi_min


def summary() -> dict:
    hist = history()
    rows = []
    for m in (1e-22, 1e-21, 1e-20, 2e-20, 1e-19, 1e-18):
        s0, p0 = bbn_shift(m, 0.0, hist)
        s1, _ = bbn_shift(m, 1.0, hist)
        rows.append({"m_eV": m, "psi_pre_xi0_M": p0, "bg1_psi_i_M": bg.psi_i(m) if m <= 1e-20 else None,
                     "s_at_xi_plus1": s1, "negative_edge": negative_edge(m, hist)})
    return {"rows": rows}


if __name__ == "__main__":
    for r in summary()["rows"]:
        print("m=%.3g eV psi_pre(xi=0)=%.5g M (BG1 %s) s(+1)=%.4g negative edge %.3f" % (
            r["m_eV"], r["psi_pre_xi0_M"], "%.5g" % r["bg1_psi_i_M"] if r["bg1_psi_i_M"] else "-",
            r["s_at_xi_plus1"], r["negative_edge"]))
