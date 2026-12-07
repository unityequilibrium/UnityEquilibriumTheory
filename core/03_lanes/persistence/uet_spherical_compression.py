"""Wave SC1 (topic 0.2): does spherical compression give t_cool/t_ff ~ 10 without a tuned parameter?

Question (author 2026-12-07: "Spherical compression", then "คำนวณเลย"; the question is an AI choice following PT1).
PT1 found that a blob in a plane-parallel atmosphere condenses from tiny amplitude only for t_cool/t_ff <~ 1. The field
gets ~10 by adding the compression a blob feels as it falls toward the centre of a sphere, cut off by a phenomenological
factor exp(-beta M_encr / M) once the blob has met beta^-1 of its own mass. Singh & Sharma 2015 (1409.1220, eqs. 22-24
and Table 1 [full text]) chose beta = 0.0244 so that tiny blobs condense only inside t_cool/t_ff = 10, while their own
motivation is that compression stops "once the mass encountered is of order the blob mass", i.e. beta ~ 1. This wave
asks what threshold each beta gives, and so whether 10 follows from the compression physics or from the fitted beta.
Not UET-distinct. Mapping (hot store -> cold income, as PT1): AI, from the field.

Model [PT1 blob equations plus Singh & Sharma's compression term; AI choices marked]. Power-law hydrostatic atmosphere
with g = 2 r^-q, entropy K ~ r^alpha_K: T ~ r^(1-q), n ~ r^-p, p = 3 (alpha_K - 1 + q) / 2 (needs p > 1 - q),
free-free cooling, so t_cool = R0 r^((1-q)/2 + p) with r = 1, t_ff = sqrt(2r/g) = 1 at the release radius (q = 1 and 0.5:
AI choices for a cluster core; q = 0, uniform g, has no hydrostatic power law with alpha_K = 1.1). sigma = ln(K_b/K),
D = exp(-3 sigma / 5), mu = M_encr / M:
    dr/dt = v,   dv/dt = -g delta / D - sign(v) (3C / 8a) v^2 / D,
    dsigma/dt = (D^h - D^(2-alpha)) / t_cool(r) - alpha_K v / r + (10/3) (v / r) exp(-beta mu),
    dmu/dt = (3/4) |v| / (a D),   a = a0 (D0 / D)^(1/3) r^(p/3)   (mass fixed).
The last sigma term is Singh & Sharma's d delta/dt = -2 (1 + delta) v / r exp(-beta mu) written for sigma.
Criterion (Singh & Sharma's): condensed if delta >= 1e4 before the blob reaches r_end = 0.05 (their 1 kpc from tens
of kpc; AI value); not condensed if it reaches r_end first, if the contrast returns to zero, or at t_end = 50 t_ff.
Fixed: alpha = 1/2, h = 0, alpha_K = 1.1, C = 0.75, delta0 = 1e-5, a0 = 5e-3 (50 pc at 10 kpc, their Fig. 2).

Results [AI derivation; checked in core/05_tests/physics/test_spherical_compression.py]
1. Linear (no cutoff): s^2 - s / t_TI - (3/5)(10/3 - alpha_K) g / r = 0, i.e. N_eff^2 = g (alpha_K / gamma - 2) / r
   (Singh & Sharma eq. 24). For alpha_K < 2 gamma = 10/3, which holds in every cluster core, the blob grows at any
   t_cool/t_ff: at r = 1, g = 2, alpha_K = 1.1 it e-folds every 0.61 t_ff with no cooling at all. So compression alone
   has no threshold; any threshold comes from where it is cut off.
2. Geometry alone caps the contrast at (r0 / r)^2 = 400 by r_end, far below 1e4, so "condensed" still needs thermal
   runaway; with beta = 0 that runaway happens at every R0 tried up to ~1e3.
3. Threshold R_crit(beta) (largest R0 that condenses), base case: beta = 0.0244 (Singh & Sharma's fit) gives 10.9, so
   the model reproduces their 10; beta = 0.1, 0.3, 1, 3 give 3.0, 1.6, 0.99, 0.73. Plane-parallel reference (no
   compression, same criterion): 0.44. Across the variants (q = 0.5; a0 = 1e-3, 2e-2; r_end = 0.025, 0.1; t_end = 200;
   delta0 = 1e-3) beta = 1 gives 0.97-1.08.
4. The beta that puts the threshold at 10 is 0.026 (base), 0.012-0.064 over the variants (smaller blobs need smaller
   beta, as in Singh & Sharma's Table 1). Compression must therefore act until the blob has met 1/beta = 16-86 times
   its own mass, while the cutoff the source motivates ("of order the blob mass", beta ~ 1; a cloud of contrast ~1 is
   mixed after crossing about its own size, Klein, McKee & Colella 1994 [recall]) gives a threshold near 1, the
   plane-parallel value. So in this model the 10 comes from the fitted beta, not from geometric compression.
   Inference (not computed): whatever makes the simulations reach 10 must keep a falling over-density coherent over
   tens of its own masses, e.g. compression of whole shells rather than isolated blobs, or magnetic tension that
   suppresses mixing (Ji, Oh, McCourt 2018 [abstract]).
Numbers: topics/0.2_Black_Hole_Physics/Result/sc1_spherical_compression_2026-12-07.json (script
core/03_lanes/persistence/sc1_spherical_compression_scan.py).

Where it fails: a one-blob phenomenological model like the source's; free-free cooling down to delta = 1e4 (real
cooling is faster below 1e7 K, which only helps runaway); power-law atmosphere instead of NFW with a core; the
criteria (delta >= 1e4 before r_end, lost contrast, t_end) and q, a0, r_end are AI choices, varied one at a time; the
exp(-beta mu) form itself is the source's assumption; no conduction, magnetic fields or turbulence.
"""

from __future__ import annotations

from math import exp, expm1, log

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ALPHA, H, ALPHA_K = 0.5, 0.0, 1.1
C_DRAG, A0, DELTA0 = 0.75, 5e-3, 1e-5
D_COND, R_END, T_END = 1e4, 0.05, 50.0
BETA_SS15 = 0.0244


def profile(q: float, alpha_k: float = ALPHA_K) -> tuple[float, float]:
    """Temperature and density exponents (T ~ r^tau, n ~ r^-p) of the hydrostatic power-law atmosphere."""
    tau = 1.0 - q
    p = 1.5 * (alpha_k - tau)
    if p <= tau:
        raise ValueError("no hydrostatic power law for this q and alpha_K")
    return tau, p


def n2_eff(r: float = 1.0, q: float = 1.0, alpha_k: float = ALPHA_K, sph: float = 1.0) -> float:
    """Result 1: effective buoyancy frequency squared, compression weight sph (negative = unstable)."""
    return 2.0 * r ** (-q) * (0.6 * alpha_k - 2.0 * sph) / r


def linear_rate(R0: float, q: float = 1.0, alpha_k: float = ALPHA_K, sph: float = 1.0) -> float:
    """Result 1: real part of the fastest linear root (1/t_ff) at r = 1."""
    t_ti = 5.0 * R0 / (3.0 * (2.0 - ALPHA - H))
    return float(max(np.roots([1.0, -1.0 / t_ti, n2_eff(1.0, q, alpha_k, sph)]).real))


def rhs(t, y, R0, q, alpha_k, beta, sph, c, a0, d0):
    r, v, s, mu = y
    tau, p = profile(q, alpha_k)
    g = 2.0 * r ** (-q)
    t_cool = R0 * r ** (0.5 * tau + p)
    d = exp(-0.6 * s)
    acc = -g * expm1(-0.6 * s) / d
    a = a0 * (d0 / d) ** (1.0 / 3.0) * r ** (p / 3.0)
    if c > 0.0:
        acc -= np.sign(v) * 3.0 * c / (8.0 * a) * v * v / d
    net = expm1(-0.6 * H * s) - expm1(-0.6 * (2.0 - ALPHA) * s)
    ds = net / t_cool - alpha_k * v / r + sph * (10.0 / 3.0) * v / r * exp(-beta * mu)
    return [v, acc, ds, 0.75 * abs(v) / (a * d)]


def evolve(R0, beta, q=1.0, alpha_k=ALPHA_K, sph=1.0, c=C_DRAG, a0=A0, delta0=DELTA0, r_end=R_END, t_end=T_END,
           d_cond=D_COND):
    """Release a blob at rest at r = 1. Returns (outcome, solution)."""
    s0 = -(5.0 / 3.0) * log(1.0 + delta0)
    ev_c = lambda t, y, *a: y[2] + (5.0 / 3.0) * log(d_cond)  # noqa: E731
    ev_c.terminal, ev_c.direction = True, -1
    ev_r = lambda t, y, *a: y[0] - r_end  # noqa: E731
    ev_r.terminal, ev_r.direction = True, -1
    ev_b = lambda t, y, *a: y[2]  # noqa: E731
    ev_b.terminal, ev_b.direction = True, 1
    sol = solve_ivp(rhs, (0.0, t_end), [1.0, 0.0, s0, 0.0], args=(R0, q, alpha_k, beta, sph, c, a0, 1.0 + delta0),
                    method="LSODA", rtol=1e-9, atol=1e-13, events=(ev_c, ev_r, ev_b))
    for k, name in enumerate(("condensed", "reached_centre", "lost_contrast")):
        if sol.t_events[k].size:
            return name, sol
    return "timeout", sol


def critical_ratio(beta, lo=1e-2, hi=1e3, n_iter=30, **kw):
    """Largest t_cool/t_ff at release that still condenses (bisection in log R0); None if not bracketed."""
    ok = lambda lr: evolve(exp(lr), beta, **kw)[0] == "condensed"  # noqa: E731
    a, b = log(lo), log(hi)
    if not ok(a) or ok(b):
        return None
    for _ in range(n_iter):
        m = 0.5 * (a + b)
        a, b = (m, b) if ok(m) else (a, m)
    return exp(0.5 * (a + b))


def beta_for_ratio(target=10.0, **kw):
    """The cutoff beta that puts the threshold at `target`."""
    g = lambda lb: log(critical_ratio(exp(lb), **kw) or 1e3) - log(target)  # noqa: E731
    return exp(brentq(g, log(1e-3), log(1.0), xtol=1e-3))
