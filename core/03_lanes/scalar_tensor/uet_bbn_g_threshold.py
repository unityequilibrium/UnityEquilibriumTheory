"""Wave BG2 (core): the e+e- kick between BBN and the late frozen value of dark-matter psi corrects BG1's window.

Question: BG1 (uet_bbn_g_misalignment) took psi at BBN equal to psi_i, the frozen value that sets the dark-matter
amount. But e+e- pairs annihilate during and after BBN (T ~ 0.5 MeV to 20 keV). While they do, the plasma trace
rho - 3p is not zero, so R is not zero and the xi_c R psi term moves the frozen psi. How large is psi at BBN compared
with psi_i, and what does that do to BG1's window on xi_c?

Physics in words (written before the numbers): for xi_c > 0 the kick is tachyonic and psi grows after BBN, so psi at
BBN was smaller than psi_i and the window widens on the + side. For xi_c < 0 the kick is restoring: psi is pushed
toward zero and can pass through it, so psi at BBN was larger than psi_i, possibly much larger near a node, and the
window shrinks on the - side. The size is set by 3 |xi_c| times the integral of Sigma = (rho - 3p)/rho (peak about
0.07 for e+e-), so of order one effect for |xi_c| of a few.

Field: Sibiryakov, Sorensen & Yu, arXiv:2006.04820 (read 2026-12-13, text only, figures not read): they evolve phi
with the SM trace Theta_SM = Theta_b + Theta_e (their eqs. 18-19, Sigma < 0.1 during BBN) and state that an analysis
that neglects the induced mass gives a different bound (their fig. 3, orange dashed line). Their positive coupling
alpha = +phi^2/Lambda^2 is the stable branch, xi_c < 0 here (addendum 3). So BG1 omitted an effect the field already
includes; this wave reproduces it. Not UET-distinct.

[AI derivation; core/05_tests/physics/test_uet_bbn_g_threshold.py]
1. While H >> m, psi_NN + (3 - 1.5 (1 + w)) psi_N - 3 xi_c Sigma psi = 0 (uet_xi_sign), linear in psi for
   |xi_c| psi^2 << 1. Plasma: photons, three neutrinos (coupled above 2 MeV), ideal e+- and mu+- from 150 MeV
   (uet_xi_sign.plasma_species; AI choices: ideal gases, no QCD trace above 150 MeV, baryon trace dropped, since
   rho_b / rho_r < 1e-4 before onset for the masses here).
2. After annihilation Sigma -> 0 and w = 1/3, so psi_NN + psi_N = 0: psi tends to g_inf = psi + psi_N. That
   asymptote is BG1's frozen psi_i (BG1 starts at m / H = 1e-3, after annihilation for m <~ 1e-21 eV).
3. So psi(T_BBN) = psi_i g(T_BBN) / g_inf and the BBN shift is s = xi_c psi_i^2 c(xi_c, T_BBN) with
   c = (g(T_BBN) / g_inf)^2. Window: -0.0476 <= s <= 0.0638 (Alvey et al. 2020, 2 sigma, as BG1).
4. T_BBN (AI choice): 0.67 MeV, the weak freeze-out a_W = 10^-9.6 that 2006.04820 uses for helium-4, and 0.07 MeV
   (deuterium) as a second column. A constant-G bound is only approximate when psi moves during BBN.
Result (T_BBN = 0.67 MeV; 0.07 MeV in brackets): c = 3.58 [1.70] at xi_c = -1, 33.0 [6.15] at -2, 0.386 [0.730] at +1.
The negative edge of the BBN window moves from BG1's -15.5 to -1.56 [-2.08] at 1e-22 eV and from -49.1 to -1.92 [-2.34]
at 1e-21 eV; it hardly depends on m, because psi passes through zero after BBN near xi_c ~ -2.3. Narrow allowed islands
further out (near -5.4 and -31.8) need psi at a node during BBN: fine-tuned. The positive side widens past +80 at
0.67 MeV, so neutron stars (about +2.0) and pulsar timing stay the tighter handles there. BG1's statement that BBN
reproduces 2006.04820's |xi_c| ~ 12 at 1e-22 eV rested on a recalled number and on omitting this kick.
Rate term (added 2026-12-13): 2006.04820 eq. 54 feeds BBN the Jordan-frame dark density 6 M^2 H^2 alpha (1 + d ln alpha
/ d ln a); the derivative is the psi motion. With it the 0.67 MeV edge moves only from -1.56 to -1.59 (1e-22 eV) and
-1.92 to -1.96 (1e-21 eV); at 0.07 MeV it moves to -2.31 and -2.44. The field states (text) that including the induced
mass strengthens its bound at m <~ 1e-22 eV; its numbers are in figures not read.
What the action does not fix: xi_c, m_psi and psi_i (route A is an AI working choice, not the author's).
"""

from __future__ import annotations

import functools
import importlib

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline

xs = importlib.import_module("core.03_lanes.scalar_tensor.uet_xi_sign")
bg = importlib.import_module("core.03_lanes.scalar_tensor.uet_bbn_g_misalignment")

S_LO, S_HI = 1.0 / bg.G_RATIO_HI - 1.0, 1.0 / bg.G_RATIO_LO - 1.0  # BBN band on s = xi_c psi^2
T_WEAK, T_DEUTERIUM = 0.67, 0.07  # MeV, AI choice (see step 4)


@functools.lru_cache(maxsize=4)
def history(t_start=150.0, t_end=0.002, n=1500):
    """(N, Sigma, w, T) on a falling-T grid (MeV), e+- and mu+- plus photons and neutrinos."""
    n_grid, sigma, w, temps, _ = xs.plasma_species(xs.SPECIES_MU, t_start=t_start, t_end=t_end, n=n)
    return n_grid, sigma, w, temps


def kick(xi_c, hist):
    """Dense solution of the frozen-psi equation with psi = 1, psi_N = 0 at the start of hist."""
    n_grid, sigma, w, _ = hist
    s_fn, w_fn = CubicSpline(n_grid, sigma), CubicSpline(n_grid, w)

    def rhs(n, y):
        return [y[1], -(3.0 - 1.5 * (1.0 + w_fn(n))) * y[1] + 3.0 * xi_c * s_fn(n) * y[0]]

    return solve_ivp(rhs, [n_grid[0], n_grid[-1]], [1.0, 0.0], rtol=1e-11, atol=1e-14,
                     method="DOP853", dense_output=True)


def n_at_t(hist, t_mev):
    n_grid, _, _, temps = hist
    return float(CubicSpline(np.log(temps[::-1]), n_grid[::-1])(np.log(t_mev)))


def g_inf(sol, n_stop):
    """Radiation-era asymptote psi + psi_N (exact when Sigma = 0 and w = 1/3 after n_stop)."""
    psi, psin = sol.sol(n_stop)
    return psi + psin


def bbn_factor(xi_c, t_bbn=T_WEAK, hist=None, t_stop=0.005):
    """c = (psi(T_BBN) / psi_i)^2, psi_i being the late frozen value that BG1 fixes from the dark-matter amount."""
    hist = history() if hist is None else hist
    sol = kick(xi_c, hist)
    g_b = sol.sol(n_at_t(hist, t_bbn))[0]
    return (g_b / g_inf(sol, n_at_t(hist, t_stop))) ** 2


@functools.lru_cache(maxsize=None)
def factors_default(xi_c):
    """(c_weak, c_D, cd_weak, cd_D) on the default history, cached (none depends on m_psi). c = (psi/psi_i)^2;
    cd = c (1 + d ln psi^2 / d ln a) = (g^2 + 2 g g_N) / g_inf^2, the factor of 2006.04820 eq. 54 (Jordan-frame dark
    density 6 M^2 H^2 alpha (1 + d ln alpha / d ln a), alpha = -xi_c psi^2 / 2), finite at nodes of psi."""
    hist = history()
    sol = kick(xi_c, hist)
    gi = g_inf(sol, n_at_t(hist, 0.005))
    out_c, out_cd = [], []
    for t in (T_WEAK, T_DEUTERIUM):
        g, gn = sol.sol(n_at_t(hist, t))
        out_c.append((g / gi) ** 2)
        out_cd.append((g * g + 2.0 * g * gn) / gi ** 2)
    return out_c[0], out_c[1], out_cd[0], out_cd[1]


def rate_factor(xi_c, t_bbn=T_WEAK, hist=None, t_stop=0.005):
    """cd = c (1 + 2 psi_N / psi) at T_BBN on any history (general path used by the tests)."""
    hist = history() if hist is None else hist
    sol = kick(xi_c, hist)
    g, gn = sol.sol(n_at_t(hist, t_bbn))
    return (g * g + 2.0 * g * gn) / g_inf(sol, n_at_t(hist, t_stop)) ** 2


def _c(xi_c, t_bbn, dark=False):
    return factors_default(float(xi_c))[(0 if t_bbn == T_WEAK else 1) + (2 if dark else 0)]


def _allowed(xi_c, p2, t_bbn, dark=False):
    s = xi_c * p2 * _c(xi_c, t_bbn, dark)
    return S_LO <= s <= S_HI


NEG_GRID = tuple(np.round(np.arange(-0.05, -60.0001, -0.05), 4))
POS_GRID = tuple(np.round(np.arange(0.25, 80.0001, 0.25), 4))


def window_around_zero(m_ev, t_bbn=T_WEAK, dark=False):
    """Connected allowed interval of xi_c containing 0, on the default history (grid, then bisection to 1e-4).
    An edge at the grid end (-60 or +80) means the interval reaches past it."""
    p2 = bg.psi_i(m_ev) ** 2
    edges = []
    for grid in (NEG_GRID, POS_GRID):
        prev = 0.0
        for x in grid:
            if not _allowed(x, p2, t_bbn, dark):
                lo, hi = prev, x
                while abs(hi - lo) > 1e-4:
                    mid = 0.5 * (lo + hi)
                    lo, hi = (mid, hi) if _allowed(mid, p2, t_bbn, dark) else (lo, mid)
                edges.append(lo)
                break
            prev = x
        else:
            edges.append(grid[-1])
    return edges[0], edges[1]


def islands(m_ev, t_bbn=T_WEAK, dark=False):
    """Allowed runs of grid points on the negative side beyond the central interval (psi near a node at BBN)."""
    p2 = bg.psi_i(m_ev) ** 2
    c_lo, _ = window_around_zero(m_ev, t_bbn, dark)
    runs, cur = [], None
    for x in NEG_GRID:
        if x >= c_lo:
            continue
        if _allowed(x, p2, t_bbn, dark):
            cur = [x, x] if cur is None else [cur[0], x]
        elif cur is not None:
            runs.append((cur[1], cur[0])); cur = None
    if cur is not None:
        runs.append((cur[1], cur[0]))
    return runs


def summary() -> dict:
    rows = []
    for m in (1e-24, 10 ** -23.5, 1e-23, 1e-22, 1e-21):
        row = {"m_eV": m, "bg1_window": bg.xi_c_bbn_window(m)}
        for name, t in (("T_weak", T_WEAK), ("T_D", T_DEUTERIUM)):
            row[name + "_window"] = window_around_zero(m, t)
            row[name + "_rate_window"] = window_around_zero(m, t, dark=True)
        row["islands_T_weak"] = islands(m, T_WEAK)
        row["islands_T_weak_rate"] = islands(m, T_WEAK, dark=True)
        rows.append(row)
    factors = {xi: factors_default(xi)
               for xi in (-5.0, -2.0, -1.0, -0.5, 0.5, 1.0, 2.0)}
    return {"rows": rows, "c(xi_c) at (T_weak, T_D)": factors}


if __name__ == "__main__":
    out = summary()
    for k, (a, b, ad, bd) in out["c(xi_c) at (T_weak, T_D)"].items():
        print("c(xi_c=%g) = %.4g (0.67 MeV), %.4g (0.07 MeV); with rate term %.4g, %.4g" % (k, a, b, ad, bd))
    for r in out["rows"]:
        print("m=%.3g eV BG1 %.2f..%.2f | T_weak %.3f..%.2f | T_D %.3f..%.2f | islands %s" % (
            r["m_eV"], *r["bg1_window"], *r["T_weak_window"], *r["T_D_window"],
            [("%.2f" % a, "%.2f" % b) for a, b in r["islands_T_weak"]]))
        print("    with rate term: T_weak %.3f..%.2f | T_D %.3f..%.2f | islands %s" % (
            *r["T_weak_rate_window"], *r["T_D_rate_window"],
            [("%.2f" % a, "%.2f" % b) for a, b in r["islands_T_weak_rate"]]))
