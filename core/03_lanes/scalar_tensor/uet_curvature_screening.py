"""Wave SC1 (topic 0.3): can the parent action's own xi_c psi^2 R term screen psi in the solar system?

Question
    Ye 2026 (Thawing Gravity, arXiv:2411.11743v3 [read in full]) fits CMB + BAO + SN with UET's xi_c < 0 branch at
    xi = -xi_c ~ 1.6e-3 and early gravity 5 percent stronger. There psi stays of order 5 (reduced Planck units)
    until today, so the Sun's light deflection would give |gamma - 1| ~ 3e-4, 15 times the Cassini bound; Ye adds a
    kinetic term X^2/(M_p^2 mu^2) to screen it. The parent action has no such term. Inside matter, though, its
    curvature coupling gives psi a density-dependent mass that pulls psi toward zero when xi_c < 0. Is that enough to
    screen the Sun?

Field (B1): this is the thin-shell question of chameleon and symmetron models (Khoury and Weltman 2004; Hinterbichler
and Khoury 2010 [memory]): a body is screened when the field inside can relax to the in-medium minimum within the
body, which needs the coupling times the Newtonian potential depth to be of order one or larger. Not UET-distinct.

[AI derivation] steps
    1. Static, weak field, no potential (m_psi = lambda_psi = 0 as in QH3), field gradient energy neglected in the
       trace. Combining the scalar equation with the trace of the metric equation (as in Ye's eq. 5) gives
           (F + (3/2) F'^2) lap psi = -(F'/2) kappa rho = -xi_c kappa rho psi,   F = 1 + xi_c psi^2, F' = 2 xi_c psi.
       With xi_c < 0 this is lap psi = k^2(r) psi: dense matter pulls psi toward 0, mass^2 = |xi_c| kappa rho / D.
    2. Uniform sphere of radius R, vacuum outside (the Compton length in interplanetary or galactic matter is much
       longer than an AU at the xi of interest), psi -> psi_inf far away. With D fixed at its far value the equation
       is linear: inside psi = A sinh(x r/R)/(x r/R), outside psi = psi_inf - Q/r, x^2 = |xi_c| kappa rho R^2 / D
       = 6 |xi_c| (GM/Rc^2) / D. The charge relative to the unscreened one (Q0 = psi_inf x^2 R / 3) is
           S(x) = 3 (1 - tanh x / x) / x^2  ->  1 - 2x^2/5 (x << 1),   3/x^2 (1 - 1/x) (x >> 1).
    3. Any profile, first order in xi_c: the field drop at the centre is psi_inf |xi_c| kappa int rho r dr / D
       = psi_inf |xi_c| 2|Phi_c| / (c^2 D), with Phi_c the Newtonian potential at the centre. Screening needs
       |xi_c| |Phi_c|/c^2 of order one: the chameleon thin-shell condition with this action's coupling.
    4. gamma - 1 of the Sun's light deflection scales with the Sun's scalar charge: (gamma - 1)_screened =
       S (gamma - 1)_unscreened, with (gamma - 1)_unscreened = -F'^2/(F + 2F'^2) at psi_inf.
    5. Raising |xi_c| does not help without limit: D = F + 6 xi_c^2 psi^2 grows too, and F + 6 xi_c^2 psi^2 >=
       2 sqrt(6 F) |xi_c| psi gives, for any xi_c < 0,  x^2 <= sqrt(6/F) (GM/Rc^2) / (2 psi_inf).
       So a body is screened (x of a few) only if the background field is psi_inf <~ GM/(Rc^2) in reduced Planck
       units, whatever xi_c is.
    The general code path (charge()) shoots the full nonlinear equation (F and F' follow psi) from the centre.

Results (numbers in docs/standard/results/R_SC1_CURVATURE_SCREENING.json)
    a. At Ye's point QH3's cosmology leaves psi_today = 5.48, so the unscreened Sun gives |gamma - 1| = 3.2e-4,
       14 times the Cassini bound. Inside the Sun x = 1.5e-4 (Compton length about 33 AU against a radius of
       0.005 AU): 1 - S = 8.5e-9, no screening. The full nonlinear solution agrees (1 - S = 9.3e-9).
    b. Cassini needs S <= 0.073, i.e. x >= 5.8. At psi_today = 5.48 no xi_c < 0 gives more than x = 7.0e-4 for the
       Sun (3.5e-4 for the Milky Way with Phi = (220 km/s)^2, 1.3e-5 for the Earth). Some xi_c could screen the
       Sun only if psi_today < 7.6e-8.
    So the parent action's own terms cannot screen psi: the xi_c psi^2 R term that would do it is the same term that
    sets the strength of the coupling, and making it stronger also makes the scalar-graviton mixing D larger. Ye's
    region (slow decay, 5 percent stronger early gravity) stays closed to UET unless a new term is added, which is
    the author's decision. Same conclusion as Ye's own appendix for the model without X^2.

What the action does NOT fix: xi_c, psi_inf (taken from QH3's cosmology at Ye's xi and s = -0.05, without Ye's
exponential potential: AI choice). The Sun is a uniform sphere in step 2 (AI approximation; step 3 covers any profile
to first order). The portal h delta |chi|^2 is linear in psi: it shifts psi by a fixed amount rather than pulling it
to zero, and its size is bounded far below this effect (C_T005_PORTAL_G_C, C_J1_PORTAL_IN_COSMOLOGY); not modelled.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

qh3 = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_negative_xi_early_gravity")

C_LIGHT = 299792458.0
GM_SUN = 1.32712440018e20       # m^3 s^-2 (IAU)
R_SUN = 6.957e8                 # m (IAU nominal)
PHI_SUN = GM_SUN / (R_SUN * C_LIGHT ** 2)   # GM/(R c^2) at the surface, 2.12e-6
CASSINI_GAMMA = qh3.CASSINI_GAMMA
YE_XI = -10.0 ** -2.8           # Ye 2026 posterior centre, log10 xi = -2.8 (xi_c = -xi)
YE_S = -0.05                    # xi_c psi_i^2 for 5 percent stronger early gravity


def F(xi: float, psi: float) -> float:
    return 1.0 + xi * psi * psi


def dF(xi: float, psi: float) -> float:
    return 2.0 * xi * psi


def D(xi: float, psi: float) -> float:
    return F(xi, psi) + 1.5 * dF(xi, psi) ** 2


def x_param(xi: float, psi_inf: float, phi_s: float = PHI_SUN) -> float:
    """x = R / Compton length inside a uniform body with surface potential phi_s = GM/(R c^2)."""
    return math.sqrt(-6.0 * xi * phi_s / D(xi, psi_inf))


def s_linear(x: float) -> float:
    """Screening factor Q/Q0 of a uniform sphere (step 2)."""
    if x < 1e-3:
        x2 = x * x
        return 1.0 - 0.4 * x2 + 17.0 / 105.0 * x2 * x2
    return 3.0 * (1.0 - math.tanh(x) / x) / (x * x)


def gamma_minus_1(xi: float, psi: float) -> float:
    f1 = dF(xi, psi)
    return -f1 * f1 / (F(xi, psi) + 2.0 * f1 * f1)


@dataclass(frozen=True)
class Charge:
    S: float                 # Q / Q0
    psi_centre: float
    psi_surface: float


def _profile_uniform(r):
    return 1.0


def charge(xi: float, psi_inf: float, phi_s: float = PHI_SUN, profile=_profile_uniform,
           rtol: float = 1e-12) -> Charge:
    """Full nonlinear static equation lap psi = -xi kappa rho(r) psi / D(psi) in r/R units, shot from the centre.

    kappa rho R^2 = 6 phi_s rho(r)/rho_mean; profile(r) is rho up to a constant, its volume mean is 3 int p r^2 dr.
    Outside the body psi = psi_inf - Q/r, so the matching condition at r = 1 is psi + psi' = psi_inf.
    """
    mean = mean_weight(profile)
    k2 = -6.0 * xi * phi_s / mean

    def shoot(pc):
        # integrate u = psi / pc (u(0) = 1), so the tolerances do not depend on how small pc is
        def rhs(r, y):
            u, du = y
            return [du, k2 * profile(r) * u / D(xi, pc * u) - 2.0 * du / r]

        r0 = 1e-6
        a2 = k2 * profile(0.0) / D(xi, pc) / 6.0
        sol = solve_ivp(rhs, (r0, 1.0), [1.0 + a2 * r0 * r0, 2.0 * a2 * r0], rtol=rtol, atol=1e-14,
                        method="DOP853")
        if not sol.success:
            raise RuntimeError(sol.message)
        return pc * sol.y[0, -1], pc * sol.y[1, -1]

    def g(pc):
        ps, dps = shoot(pc)
        return ps + dps - psi_inf

    pc = brentq(g, 0.0, psi_inf, xtol=1e-300, rtol=1e-15, maxiter=500)
    ps, dps = shoot(pc)
    q = dps                                   # Q = r^2 psi'(1) in units of R
    q0 = psi_inf * k2 * mean / (3.0 * D(xi, psi_inf))
    return Charge(q / q0, pc, ps)


def mean_weight(profile, n: int = 2001) -> float:
    """3 int_0^1 profile(r) r^2 dr (Simpson)."""
    r = np.linspace(0.0, 1.0, n)
    y = np.array([profile(t) for t in r]) * r * r
    h = r[1] - r[0]
    return float(h * (y[0] + y[-1] + 4.0 * y[1:-1:2].sum() + 2.0 * y[2:-1:2].sum()))


def first_order_drop(xi: float, psi_inf: float, phi_s: float, profile, n: int = 2001) -> float:
    """(psi_inf - psi_centre)/psi_inf to first order in xi: |xi| kappa int rho r dr / D (step 3)."""
    mean = mean_weight(profile, n)
    r = np.linspace(0.0, 1.0, n)
    y = np.array([profile(t) for t in r]) * r
    h = r[1] - r[0]
    integ = h / 3.0 * (y[0] + y[-1] + 4.0 * y[1:-1:2].sum() + 2.0 * y[2:-1:2].sum())
    return float(-6.0 * xi * phi_s / mean * integ / D(xi, psi_inf))


@dataclass(frozen=True)
class SunCase:
    xi: float
    s: float
    psi_today: float
    gamma_unscreened: float
    x_sun: float
    S: float
    gamma_screened: float
    S_needed: float
    x_needed: float               # x that gives S_needed (uniform Sun)
    x_max_any_xi: float           # largest x any xi_c < 0 can give at this psi_today (step 5)
    psi_max_for_cassini: float    # psi_inf below which some xi_c could reach x_needed (step 5, F -> 1)


def sun_case(xi: float = YE_XI, s: float = YE_S, steps: int = 4000) -> SunCase:
    md, rn = qh3.model(xi, s, qh3.OM_REF, steps)
    psi0 = float(rn.psi[-1])
    g_un = gamma_minus_1(xi, psi0)
    x = x_param(xi, psi0)
    S = s_linear(x)
    need = CASSINI_GAMMA / abs(g_un)
    x_need = brentq(lambda t: s_linear(t) - need, 1e-6, 1e6) if need < 1.0 else 0.0
    return SunCase(xi, s, psi0, g_un, x, S, S * g_un, need, x_need, x_max(psi0, F(xi, psi0)),
                   math.sqrt(6.0) * PHI_SUN / (2.0 * x_need ** 2))


def x_max(psi_inf: float, F_inf: float = 1.0, phi_s: float = PHI_SUN) -> float:
    """Upper bound on x over all xi_c < 0 at fixed psi_inf (step 5)."""
    return math.sqrt(math.sqrt(6.0 / F_inf) * phi_s / (2.0 * psi_inf))


def report(steps: int = 4000) -> dict:
    c = sun_case(steps=steps)
    full = charge(c.xi, c.psi_today)
    return {"sun_case": c.__dict__, "nonlinear_S": full.S, "phi_sun": PHI_SUN}
