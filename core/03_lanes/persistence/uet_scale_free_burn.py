"""Wave AG1 (topics 0.10, 0.11, 0.24): one exponent for burns that have no scale of their own

Question (topic 0.10: does the energy-use principle help with turbulence; 0.11: coarsening; 0.24: do the laws of energy use and
selection say anything about learning curves; author 2026-11-17: one calculation for many systems). Layer 3 has tau = int dF/P. If
the burn is a power of the store, P = k F^m, what follows for every such system at once, and which m do they have?

Field (it has the pieces; abstracts read): decaying turbulence is close to the Saffman exponent 6/5 in wind tunnels and stirred tanks (Krogstad and Davidson
2011, arXiv 1104.1257; Gorce and Falcon 2024, 2406.11491) while the Kolmogorov one, 10/7, appears for other starts and the exponent is not universal
(John, Donzis and Sreenivasan 2022, 2106.15710; Rodhiya and Sreenivasan 2026, 2602.12501); coarsening laws from the balance of
energy and dissipation (Bray and Rutenberg 1994, cond-mat/9303011); cross-entropy loss = entropy + KL divergence (Henighan et al. 2020, 2010.14701)
and a power law in training time with exponent 1/3 for peaked distributions (Liu et al. 2026, 2602.03685). Gain if it only matches: four fields share
one exponent m, and two quantities measured separately (decay in time, abundance over the store) are tied.

Results [AI derivation; checked in core/05_tests/physics/test_scale_free_burn.py]
1. P = k F^m. m > 1: F ~ t^(-n), n = 1/(m - 1), and the life that is left, F / P, tends to t / n: it grows with age. m = 1: F / P is
   constant (exponential, LT1). m < 1: the store ends in the finite time F_0 / ((1 - m) P_0).
2. Same exponent in an ensemble: with steady births the number per unit ln F is b F / P ~ F^(1 - m) = F^(-1/n). So the decay in time of
   one system and the abundance of many are tied with no free number (the white-dwarf route of T008 and T043 is m = 7/2 if the
   luminosity is the burn).
3. The m of four systems:
       turbulence  P = u^3 / l with u^2 l^s kept:   m = 3/2 + 1/s, n = 2 s / (s + 2); Saffman s = 3 gives 6/5, Loitsyansky s = 5 gives 10/7
       coarsening  F ~ 1 / L, L ~ t^(1/z):          m = 1 + z; conserved z = 3 gives n = 1/3, not conserved z = 2 gives n = 1/2
                                                    (2-D field runs: m = 4.3 and 3.3 on 256^2, before the last transients)
       cooling     Mestel white dwarf:              m = 7/2, n = 2/5
       learning    excess loss D ~ t^(-1/3):        m = 4, n = 1/3 (the same exponent as conserved coarsening; a coincidence of numbers here, no mechanism)
   m is set in each case by what is kept (an invariant or a size law), not by UET.
4. Who wins a comparison of two burns from the same store: the one with the larger m keeps more at late times whatever k. The slow
   tail, not the starting burn, decides who lasts.

Where it fails: power laws only, after transients; turbulence exponents depend on the start and the box; the learning loss is a distance in nats
(EQ1), not energy, so its "burn" is a rate of distance and costs energy that is not counted here; no data were used. The
choice of systems is AI. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp


def store(t, f0: float, k: float, m: float):
    t = np.asarray(t, dtype=float)
    if m == 1:
        return f0 * np.exp(-k * t)
    base = f0 ** (1 - m) + (m - 1) * k * t
    return np.where(base > 0, np.maximum(base, 1e-300) ** (1 / (1 - m)), 0.0)


def life_left(f, k: float, m: float):
    return f / (k * f**m)


def end_time(f0: float, k: float, m: float) -> float:
    return f0 ** (1 - m) / ((1 - m) * k) if m < 1 else np.inf


def decay_exponent(m: float) -> float:
    return 1 / (m - 1)


def abundance_slope(m: float) -> float:
    return 1 - m


def m_turbulence(s: float) -> float:
    return 1.5 + 1 / s


def m_coarsening(z: float) -> float:
    return 1 + z


def turbulence(e0: float, l0: float, s: float, t_end: float, t_eval=None):
    """du2/dt = -2 u^3 / l and u^2 l^s kept, written as two equations (energy, size); returns t, F = u^2 / 2, P."""
    inv = 2 * e0 * l0**s

    def rhs(t, y):
        u2 = y[0]
        p = u2**1.5 / y[1]
        return [-2 * p, 2 * p * y[1] / (s * u2)]
    sol = solve_ivp(rhs, (0, t_end), [2 * e0, l0], method="DOP853", rtol=1e-11, atol=1e-30, t_eval=t_eval)
    f = sol.y[0] / 2
    return sol.t, f, sol.y[0] ** 1.5 / sol.y[1], sol.y[0] * sol.y[1] ** s / inv


def coarsening_2d(u, dt: float, steps: int, dx: float, conserved: bool, every: int):
    """Semi-implicit spectral step of the Allen-Cahn or Cahn-Hilliard equation on a 2-D periodic grid, free energy
    int (1/4)(u^2 - 1)^2 + (1/2)|grad u|^2. Returns times, free energy, dissipation."""
    n = u.shape[0]
    kx = 2 * np.pi * np.fft.fftfreq(n, dx)
    k2 = kx[:, None] ** 2 + kx[None, :] ** 2
    mob = k2 if conserved else np.ones_like(k2)
    a, rows = 2.0, []
    for i in range(steps + 1):
        uh = np.fft.fft2(u)
        mu = np.fft.ifft2(np.fft.fft2(u**3 - u) + k2 * uh).real
        if i % every == 0:
            grad = np.sum(k2 * np.abs(uh) ** 2) / n**2
            fe = float(np.sum(0.25 * (u * u - 1) ** 2) + 0.5 * grad) * dx * dx
            diss = float(np.sum(mob * np.abs(np.fft.fft2(mu)) ** 2) / n**2) * dx * dx
            rows.append((i * dt, fe, diss))
        nl = np.fft.fft2(u**3 - u - a * u)
        u = np.fft.ifft2((uh - dt * mob * nl) / (1 + dt * mob * (a + k2))).real
    return np.array(rows), u
