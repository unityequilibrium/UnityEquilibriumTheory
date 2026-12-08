"""Wave SY1 (topic 0.3): can UET's own potential make psi a symmetron that screens the Sun and still changes G?

Question
    SC1 (uet_curvature_screening.py) found that the xi_c psi^2 R term alone cannot screen the Sun at Ye's point. The
    parent action also has U = rho_star + mu2 delta^2/2 + lambda delta^4/4. With mu2 < 0 and xi_c < 0 this is the
    symmetron (Hinterbichler and Khoury 2010 [memory]): in empty space psi sits at a vev psi_v != 0; where matter is
    dense the term |xi_c| kappa rho psi^2 / 2 restores psi = 0, so dense bodies are screened. Can a screened symmetron
    built from the parent action change cosmological gravity by an amount Ye's fit needs (about 5 percent)?

Field (B1): Wang, Hui and Khoury 2012 (PRL 109, 241301 [memory]) prove for chameleon and symmetron screening that the
Compton length today is at most about a Mpc and that the field cannot drive cosmic acceleration; the effect on
cosmological G was not stated in that form. This wave writes the same thin-shell argument for UET's F(psi) and turns
it into a bound on the change of G. Not UET-distinct.

[AI derivation] steps
    1. Static field equation with a potential, from the scalar equation and the trace of the metric equation
       (gradient energy neglected, T_psi -> -4V):  D lap psi = F V' - 2 F' V - (F'/2) kappa rho,
       D = F + (3/2) F'^2, F = 1 + xi_c psi^2. In vacuum psi sits where F V' = 2 F' V, i.e. d(V/F^2)/dpsi = 0.
    2. Einstein frame: sigma(psi) = int_0^psi sqrt(D)/F dpsi is the canonical field and matter couples with
       beta = -F'/(2 sqrt(D)); |beta| <= 1/sqrt(6) for every xi_c and psi (the conformal-coupling ceiling).
    3. Thin shell (Khoury and Weltman 2004 [memory]): a body screened to psi = 0 inside keeps a fraction S = 3 eps of
       its scalar charge, eps = (sigma_v - sigma_in) / (6 |beta_v| Phi_N), Phi_N = GM/(Rc^2). For a uniform sphere in
       SC1's linear regime eps = 1/x^2 and S -> 3/x^2, the same limit as SC1's formula.
    4. Bound: sqrt(D) >= sqrt(3/2) |F'| gives sigma_v >= sqrt(3/2) |ln F_v|, and |beta| <= 1/sqrt(6), so
           |ln (F_v / F_in)| <= 2 eps Phi_N.
       Gravity inside a screened body and in the vacuum around it can differ by at most 2 eps Phi_N in ln G, for any
       potential. Cassini needs S <= CASSINI / |gamma - 1|_unscreened; with S = 3 eps the Sun allows
       |Delta ln G| <= 2 Phi_sun S / 3, about 1e-7.
    5. Early universe. Laboratory G is G inside screened bodies (psi = 0, F = 1), and step 4 makes cosmic G today
       equal to it within 1e-7. An early change would need psi displaced at BBN and recombination. But screening the
       Sun needs x >= 5.8, and since D >= F ~ 1 that means |xi_c| >= x^2/(6 Phi_sun) ~ 2.7e6. The same term gives
       psi a cosmological mass m^2 = |xi_c| kappa rho_m / D = 3 |xi_c| Omega_m(a) H^2, so m > H once
       a/a_eq > 1/(3 |xi_c|): 1 + z_heavy ~ 3 |xi_c| (1 + z_eq) ~ 3e10, before BBN (z ~ 4e8). From then on psi
       oscillates about 0 with an envelope falling as a^(-3/4) (WKB with m proportional to a^(-3/2)); its residue at
       BBN changes F by about 1e-4 of xi_c psi_i^2. So a screened symmetron leaves G_BBN, G_rec and G_today equal to
       the laboratory G; Ye's 5 percent needs |xi_c| ~ 1e-3, nine orders of magnitude below the screening value.
       The potential (mu2, lambda) does not enter steps 4 and 5 as long as it is small against |xi_c| kappa rho inside
       the body, which a symmetron needs.

Results (numbers in docs/standard/results/R_SY1_SYMMETRON_SCREENING.json)
    a. Inside the Sun the symmetron equation with its potential gives the same charge as SC1's formula (the
       potential is negligible against |xi_c| kappa rho there), and deep screening follows S = 3 eps (1 - 1/x).
    b. Grid of 114 (xi_c, psi_v) points (xi_c from -1e-3 to -1e9, psi_v from 1e-10 to 10, F_v > 0.05): 6 pass
       Cassini because the Sun is screened (S < 0.5), all with |ln F_v| <= 1e-11, under the 1e-7 bound of step 4.
       63 pass unscreened, with a small F' (|ln F_v| up to 1e-3): that is QH3's light-field branch, not screening.
    c. Screening the Sun needs |xi_c| >= 2.7e6; psi is then heavy from z ~ 2.7e10, before BBN.
    So UET's own potential can make psi a symmetron that screens the Sun, but then gravity at BBN, at recombination and
    today equals the laboratory value to about 1e-7; it cannot give Ye's 5 percent. With SC1, the parent action has
    no way to screen psi and still change cosmological G. The field's no-go (Wang, Hui and Khoury 2012) says the same
    for the cosmic expansion.

What the action does NOT fix: mu2, lambda, xi_c (scan values are AI choices). The Sun is a uniform sphere; the
exterior mass of psi (sqrt(-2 mu2)) is neglected inside the AU (needs sqrt(-2 mu2) R << 1). Natural units with the
reduced Planck mass = 1; lengths in units of the body radius R.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

sc1 = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_curvature_screening")

PHI_SUN = sc1.PHI_SUN
CASSINI_GAMMA = sc1.CASSINI_GAMMA
F, dF, D = sc1.F, sc1.dF, sc1.D


def V(psi: float, mu2: float, lam: float, V0: float = 0.0) -> float:
    return V0 + 0.5 * mu2 * psi * psi + 0.25 * lam * psi ** 4


def dV(psi: float, mu2: float, lam: float) -> float:
    return mu2 * psi + lam * psi ** 3


def source(psi: float, xi: float, mu2: float, lam: float, V0: float, krho: float) -> float:
    """lap psi = [F V' - 2 F' V - (F'/2) kappa rho] / D (step 1)."""
    return (F(xi, psi) * dV(psi, mu2, lam) - 2.0 * dF(xi, psi) * V(psi, mu2, lam, V0)
            - 0.5 * dF(xi, psi) * krho) / D(xi, psi)


def vacuum_vev(xi: float, mu2: float, lam: float, V0: float = 0.0) -> float:
    """psi_v > 0 where F V' = 2 F' V (d(V/F^2)/dpsi = 0) in empty space."""
    g = lambda p: F(xi, p) * dV(p, mu2, lam) - 2.0 * dF(xi, p) * V(p, mu2, lam, V0)
    p0 = math.sqrt(-mu2 / lam)
    hi = min(4.0 * p0, 0.999 / math.sqrt(-xi)) if xi < 0 else 4.0 * p0
    return brentq(g, 1e-6 * p0, hi, xtol=1e-300, rtol=1e-15)


def sigma(xi: float, psi: float) -> float:
    """Einstein-frame canonical field, sigma(0) = 0."""
    return quad(lambda p: math.sqrt(D(xi, p)) / F(xi, p), 0.0, psi, epsabs=0.0, epsrel=1e-13, limit=200)[0]


def beta(xi: float, psi: float) -> float:
    return -dF(xi, psi) / (2.0 * math.sqrt(D(xi, psi)))


def eps_thin(xi: float, psi_v: float, phi_s: float = PHI_SUN) -> float:
    """Thin-shell parameter for a body screened to psi = 0 inside (step 3)."""
    return sigma(xi, psi_v) / (6.0 * abs(beta(xi, psi_v)) * phi_s)


def dlnG_bound(eps: float, phi_s: float = PHI_SUN) -> float:
    """|ln(F_v/F_in)| <= 2 eps Phi_N (step 4)."""
    return 2.0 * eps * phi_s


@dataclass(frozen=True)
class SymCharge:
    S: float
    psi_centre: float
    psi_v: float


def charge(xi: float, mu2: float, lam: float, V0: float = 0.0, phi_s: float = PHI_SUN,
           rtol: float = 1e-12) -> SymCharge:
    """Uniform sphere (kappa rho R^2 = 6 phi_s), psi -> psi_v outside, full equation of step 1, shot from the centre.

    mu2, lam, V0 are in units of 1/R^2 (reduced Planck mass = 1). The exterior is massless on the scale of R, so
    psi + psi' = psi_v at r = 1. S is Q over the unscreened charge of the same body at psi_v.
    """
    psi_v = vacuum_vev(xi, mu2, lam, V0)
    krho = 6.0 * phi_s

    def shoot(pc):
        def rhs(r, y):
            u, du = y
            return [du, source(pc * u, xi, mu2, lam, V0, krho) / pc - 2.0 * du / r]

        r0 = 1e-6
        a2 = source(pc, xi, mu2, lam, V0, krho) / pc / 6.0
        sol = solve_ivp(rhs, (r0, 1.0), [1.0 + a2 * r0 * r0, 2.0 * a2 * r0], rtol=rtol, atol=1e-14,
                        method="DOP853")
        if not sol.success:
            raise RuntimeError(sol.message)
        return pc * sol.y[0, -1], pc * sol.y[1, -1]

    pc = brentq(lambda p: sum(shoot(p)) - psi_v, 1e-300, psi_v, xtol=1e-300, rtol=1e-15, maxiter=500)
    q = shoot(pc)[1]
    q0 = source(psi_v, xi, 0.0, 0.0, 0.0, krho) / 3.0    # unscreened: lap psi = matter term at psi_v, R^3/3
    return SymCharge(q / q0, pc, psi_v)


def scan(n_xi: int = 13, n_psi: int = 12) -> list[dict]:
    """(xi, psi_v) grid with F_v > 0.05: Sun's S (SC1 uniform-sphere formula), |ln F_v|, and Cassini."""
    out = []
    for xi in -np.logspace(-3, 9, n_xi):
        for psi in np.logspace(-10, 1, n_psi):
            if 1.0 + xi * psi * psi <= 0.05:
                continue
            S = sc1.s_linear(sc1.x_param(xi, psi))
            g = abs(sc1.gamma_minus_1(xi, psi)) * S
            out.append({"xi": float(xi), "psi_v": float(psi), "S": S, "abs_lnF": abs(math.log(F(xi, psi))),
                        "eps": eps_thin(xi, psi), "cassini_ok": g < CASSINI_GAMMA})
    return out


def xi_min_screen(x_needed: float, F_v: float = 1.0, phi_s: float = PHI_SUN) -> float:
    """Smallest |xi_c| that reaches x_needed for a uniform body (x^2 = 6 |xi| phi_s / D, D >= F)."""
    return x_needed ** 2 * F_v / (6.0 * phi_s)


def z_heavy(xi: float, z_eq: float = 3400.0) -> float:
    """Redshift after which the cosmological mass 3 |xi| Omega_m(a) H^2 exceeds H^2 (Omega_m = a/(a + a_eq))."""
    k = 3.0 * abs(xi)
    return (1.0 + z_eq) * (k - 1.0) - 1.0


def report() -> dict:
    pts = scan()
    scr = [p for p in pts if p["cassini_ok"] and p["S"] < 0.5]
    uns = [p for p in pts if p["cassini_ok"] and p["S"] >= 0.5]
    need = sc1.sun_case().x_needed
    xm = xi_min_screen(need)
    return {
        "grid_points": len(pts),
        "cassini_ok_screened": len(scr),
        "cassini_ok_unscreened": len(uns),
        "max_abs_lnF_screened": max(p["abs_lnF"] for p in scr),
        "max_abs_lnF_unscreened": max(p["abs_lnF"] for p in uns),
        "bound_2_eps_phi_at_S_0.073": dlnG_bound(0.073 / 3.0),
        "xi_min_screen_sun": xm,
        "z_heavy_at_xi_min": z_heavy(xm),
    }
