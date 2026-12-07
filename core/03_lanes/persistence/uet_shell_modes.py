"""Wave SH1 (topic 0.2): do wide shells or sheets, rather than small blobs, give the threshold t_cool/t_ff ~ 10?

Question (author 2026-12-07: "แบบจำลองเปลือก", then "คำนวณเลย"; the question is an AI choice following SC2). SC2 found
that the one-blob model with the physical mixing cutoff (beta = 1) reaches 10 only for a seed about half the release
radius, outside the blob model. This wave drops the blob and treats a perturbation of angular degree l (l = 0 a whole
shell, l = 1 a hemisphere, ...) and radial half-thickness Delta in the fluid equations themselves.
Field: global linear analysis gives about the same fastest-growing thermal-instability modes in spherical and Cartesian
atmospheres, nonlinear simulations show only minor differences with geometry, and condensation occurs below a
threshold close to 10 in both (Choudhury & Sharma 2016, 1512.01217 [abstract]); local stratified analysis and planar
simulations (McCourt et al. 2012 [recall]); conduction removes perturbations thinner than the Field length (Field 1965
[recall]). Not UET-distinct. Mapping (hot store -> cold income, as PT1): AI, from the field.

Model [AI derivation]: the SC1 hydrostatic power-law atmosphere (g = 2 r^-q, K ~ r^alpha_K, q = 1, alpha_K = 1.1,
free-free cooling, heating per volume fixed, so t_TI = t_cool / 0.9), low-frequency (anelastic, isobaric) perturbations
~ Y_lm(theta, phi) e^(s t), Lagrangian radial displacement xi, Eulerian entropy perturbation S, delta rho / rho = -3S/5.
Results [AI derivation; checked in core/05_tests/physics/test_shell_modes.py]
1. With div(rho0 u) = 0 a fluid element's density follows its pressure and entropy only, so the geometric compression
   term Singh & Sharma add for a blob (SC1) has no counterpart for any l: converging flow compresses the shell and the
   gas around it alike. l = 0 cannot sink at all (nothing to swap with); it cools in place.
2. With y = r^2 rho0 xi and L = l (l + 1) the modes obey
       r^2 y'' - L [1 + N^2 / (s (s - 1/t_TI))] y = 0,   N^2 = (3/5) alpha_K g / r,
   local limit s (s - 1/t_TI) = -N^2 k_h^2 / k^2, k_h^2 = L / r^2: every l grows at Re s >= 1/(2 t_TI); geometry only
   sets the buoyancy factor f = k_h^2 / k^2. Solved as a quadratic eigenproblem (finite differences, y = 0 at both
   ends); with constant N^2 and t_TI the exact Euler solutions y = r^(1/2) sin(n pi ln(r/r_in) / ln(r_out/r_in)) give
   s (s - 1/t_TI) = -L N^2 / (L + 1/4 + kappa_n^2), kappa_n = n pi / ln(r_out / r_in).
3. In the cluster atmosphere (r from 0.05 to 2) the fastest mode of every l sits at the grid scale near the inner edge
   and its rate rises toward 1/t_TI(r_in) as the grid is refined (l = 4, R0 = 10: 3.3, 3.6, 7.7, 10.7 for 100-800
   points; limit 12.6). Without conduction the thinnest sheets win: a physical minimum thickness is needed.
4. Nonlinear sheet (AI choice: the SC1 blob equations without the compression term and without drag, buoyancy scaled
   by f). Time rescaling gives exactly R_crit(f) = R_crit(1) / sqrt(f) (t_end scaled with it). R_crit(1) = 0.414, so
   t_cool/t_ff = 10 needs f = 1.7e-3: k_r / k_h = 24, i.e. a sheet 24 times wider than thick. At r = r0 the radial
   half-thickness is Delta = 0.092, 0.053, 0.029, 0.012 r0 for l = 1, 2, 4, 10.
   So in the fluid picture large size alone does not raise the threshold; flatness does: a wide, thin sheet sinks
   slowly because it must push gas sideways, and cooling wins before buoyancy turns it round.
Numbers: topics/0.2_Black_Hole_Physics/Result/sh1_shell_modes_2026-12-07.json (script
core/03_lanes/persistence/sh1_shell_modes_scan.py).

Where it fails: linear, anelastic, no conduction, rotation, magnetic fields or turbulence; the buoyancy factor of a
linear wave is carried into the nonlinear parcel (AI choice); power-law atmosphere; heating fixed per volume, so l = 0
is unstable in place (real heating responds to the whole core); the criteria are SC1's.
"""

from __future__ import annotations

from math import exp, expm1, log, sqrt

import numpy as np
import scipy.linalg as sl
from scipy.integrate import solve_ivp

import uet_spherical_compression as sc


def atmosphere(r, R0, q=1.0, alpha_k=sc.ALPHA_K):
    """N^2 and t_TI of the SC1 atmosphere (t_ff = 1 and g = 2 at r = 1)."""
    tau, p = sc.profile(q, alpha_k)
    g = 2.0 * r ** (-q)
    t_cool = R0 * r ** (0.5 * tau + p)
    rate = 0.6 * ((2.0 - sc.ALPHA) - sc.H)  # d ln(net cooling) per d sigma, isobaric
    return 0.6 * alpha_k * g / r, t_cool / rate


def global_modes(L, r_in, r_out, n, n2, t_ti):
    """Result 2: eigenvalues s of r^2 y'' - L [1 + N^2 / (s (s - 1/t_TI))] y = 0, y(r_in) = y(r_out) = 0.

    n2, t_ti: callables of r (arrays). Returns finite eigenvalues."""
    r = np.linspace(r_in, r_out, n + 2)[1:-1]
    h = r[1] - r[0]
    d2 = (np.diag(-2.0 * np.ones(n)) + np.diag(np.ones(n - 1), 1) + np.diag(np.ones(n - 1), -1)) / h**2
    a = np.diag(r**2) @ d2 - L * np.eye(n)
    m1, m0 = -np.diag(1.0 / t_ti(r)) @ a, -L * np.diag(n2(r))
    z, i = np.zeros((n, n)), np.eye(n)
    w = sl.eig(np.block([[z, i], [-m0, -m1]]), np.block([[i, z], [z, a]]), right=False)
    return w[np.isfinite(w)]


def euler_lambda(L, n2, k, r_in, r_out):
    """Exact s (s - 1/t_TI) for constant N^2 and t_TI, radial order k."""
    kap = k * np.pi / log(r_out / r_in)
    return -L * n2 / (L + 0.25 + kap**2)


def local_rate(f, n2, t_ti):
    """Growth rate (largest Re s) of s (s - 1/t_TI) + f N^2 = 0."""
    return float(max(np.roots([1.0, -1.0 / t_ti, f * n2]).real))


def sheet_rhs(t, y, R0, f, q, alpha_k):
    r, v, s = y
    _, p = sc.profile(q, alpha_k)
    tau = 1.0 - q
    d = exp(-0.6 * s)
    acc = -f * 2.0 * r ** (-q) * expm1(-0.6 * s) / d
    net = expm1(-0.6 * sc.H * s) - expm1(-0.6 * (2.0 - sc.ALPHA) * s)
    return [v, acc, net / (R0 * r ** (0.5 * tau + p)) - alpha_k * v / r]


def sheet_evolve(R0, f, q=1.0, alpha_k=sc.ALPHA_K, delta0=sc.DELTA0, r_end=sc.R_END, t_end=sc.T_END):
    """Result 4: a sheet released at rest at r = 1 with buoyancy factor f; t_end is in units of 1/sqrt(f) t_ff."""
    s0 = -(5.0 / 3.0) * log(1.0 + delta0)
    ev_c = lambda t, y, *a: y[2] + (5.0 / 3.0) * log(sc.D_COND)  # noqa: E731
    ev_c.terminal, ev_c.direction = True, -1
    ev_r = lambda t, y, *a: y[0] - r_end  # noqa: E731
    ev_r.terminal, ev_r.direction = True, -1
    ev_b = lambda t, y, *a: y[2]  # noqa: E731
    ev_b.terminal, ev_b.direction = True, 1
    sol = solve_ivp(sheet_rhs, (0.0, t_end / sqrt(f)), [1.0, 0.0, s0], args=(R0, f, q, alpha_k), method="LSODA",
                    rtol=1e-9, atol=1e-13, events=(ev_c, ev_r, ev_b))
    for k, name in enumerate(("condensed", "reached_centre", "lost_contrast")):
        if sol.t_events[k].size:
            return name, sol
    return "timeout", sol


def sheet_critical_ratio(f=1.0, lo=1e-2, hi=1e4, n_iter=30, **kw):
    """Largest t_cool/t_ff at release that still condenses."""
    ok = lambda lr: sheet_evolve(exp(lr), f, **kw)[0] == "condensed"  # noqa: E731
    a, b = log(lo), log(hi)
    if not ok(a) or ok(b):
        return None
    for _ in range(n_iter):
        m = 0.5 * (a + b)
        a, b = (m, b) if ok(m) else (a, m)
    return exp(0.5 * (a + b))


def sheet_shape_for_ratio(target, rcrit1, l_values=(1, 2, 4, 10), r=1.0):
    """f, k_r/k_h and radial half-thickness Delta (units of r0) that give R_crit = target."""
    f = (rcrit1 / target) ** 2
    ratio = sqrt(1.0 / f - 1.0)
    return f, ratio, {l: float(np.pi / (ratio * sqrt(l * (l + 1)) / r)) for l in l_values}
