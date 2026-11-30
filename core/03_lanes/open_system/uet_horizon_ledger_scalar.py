"""Wave KV1 (topics 0.13 and 0.19): does the horizon ledger survive in Card v1 and Card v2?

Question (SYNTHESIS_AUDIT 7.4, K2; AUTHOR_PROPOSITION items 2, 7): wave TB1 (C_HORIZON_LEDGER) wrote sigma = d/dt(S_sys +
A/4G) with pure Einstein gravity. The registered layer-1 cards have F(psi) R. Is the trunk compatible with them, what
replaces A, and what does psi do in the ledger?

Field (it has answered this; abstracts read): the area theorem fails in Brans-Dicke theory and phi A does not decrease
(Kang 1996, gr-qc/9606020); second law in the Jordan frame with a modified null energy condition (Chatterjee, Easson and
Parikh 2012, 1212.6430); thermodynamic variables are the same in both frames (Koga and Maeda 1998, gr-qc/9803086); but on
the FRW apparent horizon of scalar-tensor gravity the Clausius relation needs a non-equilibrium term (Cai and Cao 2006,
gr-qc/0611071). Gain if it only matches: it settles whether the author's trunk and the cards can be kept together.

Setup. Jordan metric g, action F(q) R / (2 kappa) - (1/2) (dq)^2 - V(q) + matter, kappa = 8 pi G, fields q^a. Along an affine
null generator (parameter lam, prime = d/dlam) the null-null field equation is
    F R_kk - F'' = kappa (T_kk + q'.q').

Results [AI derivation; checked in core/05_tests/physics/test_horizon_ledger_scalar.py]
1. With a the generator's area element, Theta = (ln F a)' = theta + F'/F obeys
       Theta' = -Theta^2/2 + Theta F'/F - shear^2 - (kappa/F)(T_kk + q'.q') - (3/2)(F'/F)^2.
   The term Theta F'/F is only the change of affine parameter d lam_E = F d lam. Every other term is <= 0 when T_kk >= 0,
   so F A never decreases on a horizon (A alone can).
2. To first order Delta(F A) / 4G = 2 pi int lam (T_kk + K_ab q'^a q'^b) dlam dA with K_ab = delta_ab + (3 / 2 kappa) F_a F_b / F,
   the card's Einstein-frame kinetic metric times F. The ledger of TB1 therefore holds with A -> F A, and psi (v1) or the
   dilaton and radial mode (v2) carry heat into the horizon exactly as matter does:
       sigma = d/dt ( S_sys + S_fields + F A / 4G ).
   The potential V and any cosmological constant, including the integration constant of the unimodular v2, do not enter:
   the ledger is blind to Lambda.
3. The temperature of a Killing horizon is the same for g and F g (F constant on the horizon, F -> 1 far away).
4. What the cards add. Nothing in 1-3 needs psi: the ledger is complete without it. If psi exists it is one more carrier
   of heat and one more store, and the space side counts F A. The author's item 2 (matter exchanges with the structure of
   space) is then served by the geometry itself; psi is an extra that T001, T005, T016 and T019 bound. Neither card is
   refuted, and neither is required. Whether to keep them is the author's decision.

Where it fails: first order in the heat and a nearly stationary horizon; one classical theory, no quantum corrections to
F A; event-type horizons only (the FRW apparent horizon needs the extra term of Cai and Cao); the area law itself is assumed.
Choice of this comparison: AI (audit K2). Not UET-distinct.
"""

from __future__ import annotations

from math import pi

import numpy as np
from scipy.integrate import solve_ivp


def rosen_ricci(a, a2, b, b2):
    """R_uu of ds^2 = -2 du dv + a(u)^2 dx^2 + b(u)^2 dy^2 (k = d/du is affine)."""
    return -(a2 / a + b2 / b)


def kinetic_flux(dq, dF, F, kappa):
    """K_ab q'^a q'^b = q'.q' + (3 / 2 kappa) F'^2 / F."""
    dq = np.atleast_1d(dq)
    return float(np.dot(dq, dq)) + 1.5 * dF * dF / (F * kappa)


def theta_rate(theta_f, dF, F, shear2, t_kk, dq, kappa):
    """Theta' of result 1."""
    return (-0.5 * theta_f**2 + theta_f * dF / F - shear2
            - (kappa / F) * (t_kk + kinetic_flux(dq, dF, F, kappa)))


def evolve(F_of, q_of, t_kk, shear2, kappa, lam_end):
    """Generators from lam = 0 to lam_end with Theta(lam_end) = 0 (event horizon of the final stationary state).

    F_of(lam) -> (F, F', F''), q_of(lam) -> q' vector. Returns (A_end / A_0, F_end A_end / F_0 A_0) from the Jordan-frame
    Raychaudhuri equation alone: theta' = -theta^2/2 - shear^2 - R_kk, F R_kk = F'' + kappa (T_kk + q'.q')."""
    F1, dF1, _ = F_of(lam_end)

    def rhs(lam, y):
        F, _, d2F = F_of(lam)
        dq = np.atleast_1d(q_of(lam))
        r_kk = (d2F + kappa * (t_kk(lam) + float(np.dot(dq, dq)))) / F
        return [-0.5 * y[0] ** 2 - shear2(lam) - r_kk, y[0]]
    sol = solve_ivp(rhs, (lam_end, 0.0), [-dF1 / F1, 0.0], method="DOP853", rtol=1e-11, atol=1e-16, max_step=lam_end / 800)
    area = float(np.exp(-sol.y[1, -1]))
    return area, area * F1 / F_of(0.0)[0]


def ledger_growth(F_of, q_of, t_kk, shear2, kappa, lam_end, n=20001):
    """First-order Delta(F A) / (F A) = int lam (kappa/F)(T_kk + K q'q') + lam shear^2 dlam (result 2 with Einstein affine weight)."""
    lam = np.linspace(0, lam_end, n)
    F = np.array([F_of(x)[0] for x in lam])
    lam_e = np.concatenate([[0.0], np.cumsum(0.5 * (F[1:] + F[:-1]) * np.diff(lam))])
    y = np.array([(kappa / F[i] * (t_kk(x) + kinetic_flux(q_of(x), F_of(x)[1], F[i], kappa)) + shear2(x)) * lam_e[i] / F[i]
                  for i, x in enumerate(lam)])
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(lam)))


def surface_gravity(f, omega2, r_h, h=1e-5):
    """Surface gravity of ds^2 = W(r) (-f dt^2 + dr^2 / f + ...), from |d|xi|| at r -> r_h: kappa^2 = lim (d|xi|/dl)^2."""
    norm = lambda r: np.sqrt(omega2(r) * f(r))  # noqa: E731
    r1, r2 = r_h * (1 + h), r_h * (1 + 4 * h)
    # proper radial distance from the horizon: dl = sqrt(W / f) dr, with r - r_h = x^2
    x1, x2 = np.sqrt(r1 - r_h), np.sqrt(r2 - r_h)
    x = np.linspace(x1, x2, 401)
    r = r_h + x**2
    dl = np.trapezoid(np.sqrt(omega2(r) / f(r)) * 2 * x, x)
    return float((norm(r2) - norm(r1)) / dl)


def area_entropy_quantum(delta_fa, newton_g):
    return delta_fa / (4 * newton_g)


TWO_PI = 2 * pi
