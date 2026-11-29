"""DRAFT Card v2, option (c) global O(2): does a small lambda_chi save the invisible Higgs width? (wave V2-GB; card not approved)

Question: the author chose (2026-11-29) a global O(2) chi with O(2)-neutral visible matter whose masses are degree-1
functions of the fields (option (c) of topics/0.23_Unity_Scale_Link/Doc/STRESS_15_CARD_V2_DIFFERENCE_HUNT.md).
The radial mode r of chi is read as the 125 GeV Higgs. STRESS_15 section 2.2 estimated that lambda_chi < 2e-4
(rho0 > 6.3 TeV) brings BR(r -> Goldstones) under the ATLAS limit 0.107. Does that hold once the visible couplings
of r are taken from the same action instead of being assumed SM-like?

Setup [AI derivation; checked in core/05_tests/physics/test_card_v2_goldstone.py]. Einstein frame of wave V2-EF:
fields q = (phi, chi_1, chi_2), metric K_ab = delta_ab / F + (3/2) F_a F_b / F^2, potential U = V / F^2.
1. Goldstone kinetic coefficient. The O(2) generator t = (0, -chi_2, chi_1) has t . grad F = 0, so
       K_tt = t^a K_ab t^b = X / F   exactly,
   and the canonical Goldstone is theta = f vartheta with f^2 = X0 / F0 at the vacuum.
2. Radial-Goldstone vertex. With e_r the heavy eigenvector of K^-1 Hess U at the vacuum (e_r^T K e_r = 1), the
   kinetic term gives L > g r (d theta)^2 with
       g = (1/2) e_r . grad ln(X / F),
   and the tree-level width to two identical massless Goldstones is Gamma(r -> theta theta) = g^2 m_r^3 / (32 pi).
   Decoupling limit (X0 << F0): g f -> 1, the flat result m_r^3 / (32 pi rho0^2) of STRESS_15.
   The same route gives r -> sigma sigma (sigma the dilaton): g_sigma = (1/2) e_r . grad ln(J / F); it is
   suppressed by X0 / F0 (rho0^2 / M_P^2 ~ 1e-32 for a Higgs-like chi) and is dropped below.
3. Visible couplings from the action. An O(2)-neutral visible mass of degree 1 in q that depends on chi only
   through X is m_J = y phi^(1-n) X^(n/2) (n = 0: no chi dependence). Its Einstein mass m_E = m_J / sqrt(F) has
   degree 0, and the canonical r couples with g_f = e_r . grad m_E. Define
       R = (e_r . grad ln m_E) / g          (decoupling limit: R -> n).
   R is a ratio of two degree-0 quantities, so it does not depend on phi0, rho0 or lambda_chi separately.
4. Branching ratio. With kappa = g_f v / m_f (v = 246.22 GeV, the SM normalisation measured at the LHC), all visible
   rates scale as kappa^2 (AI assumption: one n for every visible channel; Card v2 has no SU(2) x U(1) gauge sector,
   so the W and Z couplings of r are not defined by the card at all). Then
       Gamma_inv / Gamma_vis = (g^2 m^3 / 32 pi) / (kappa^2 Gamma_SM) = 1 / (R^2 c),   c = 32 pi v^2 Gamma_SM / m^3,
       BR_inv = 1 / (1 + R^2 c),
   with no dependence on lambda_chi or rho0: lowering lambda_chi raises rho0, which weakens the Goldstone vertex and
   every visible vertex by the same factor 1 / rho0. The LHC also measures kappa ~ 1, which fixes rho0 = R v.
   Numbers (m = 125.1 GeV, Gamma_SM = 4.1 MeV): c = 0.01276; R = 1 gives BR_inv = 0.987; BR_inv < 0.107 needs
   R > 25.6, i.e. m_J ~ phi^-25 X^13 and rho0 = 26 v = 6.3 TeV.
Conclusion: STRESS_15's "lambda_chi < 2e-4 is enough" holds only if the visible couplings of r stay SM-sized while
rho0 grows, which in option (c) requires visible masses proportional to rho^26 or more. With any modest power the
global Goldstone dominates the 125 GeV width whatever lambda_chi is.
Nearest known theory: Higgs portal to a hidden global U(1) (Weinberg 2013, "Goldstone bosons as fractional cosmic
neutrinos"), where r is a separate scalar that mixes with the Higgs; there BR_inv is set by the mixing angle, not by
n. Not UET-distinct.
Not done here: the Goldstone decoupling temperature and Delta N_eff (they depend on which of the routes above the
author keeps); loop corrections; the electroweak gauge sector the card lacks.
"""

from __future__ import annotations

import importlib
import math

import numpy as np

ef = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_einstein")

V_EW_GEV = 246.22            # SM Higgs vacuum value, from G_F
M_H_GEV = 125.1              # measured Higgs mass (the card's "Higgs-like" radial mode)
GAMMA_SM_GEV = 4.1e-3        # SM width of a 125 GeV Higgs (value used in STRESS_15)
BR_INV_LIMIT = 0.107         # ATLAS 2023, arXiv 2301.10731, 95% CL


def _X(q) -> float:
    return float(q[1] * q[1] + q[2] * q[2])


def generator(q) -> np.ndarray:
    return np.array([0.0, -q[2], q[1]])


def goldstone_kinetic(card, q) -> float:
    """K_tt = t^T K t from the full field-space metric (result 1 says it equals X / F)."""
    t = generator(q)
    return float(t @ ef.field_metric(card, q) @ t)


def radial_direction(card, phi0: float) -> np.ndarray:
    """Heavy eigenvector of K^-1 Hess U at the vacuum, normalised so that e^T K e = 1."""
    q = ef.vacuum(card, phi0)
    K = ef.field_metric(card, q)
    u = lambda x: ef.U(card, x)  # noqa: E731
    h = 1e-3 * phi0
    hess = (4.0 * ef.hessian(u, q, h=0.5 * h) - ef.hessian(u, q, h=h)) / 3.0     # Richardson: fourth order
    M2 = np.linalg.solve(K, hess)
    w, vecs = np.linalg.eig(M2)
    e = vecs[:, int(np.argmax(w.real))].real
    e = e / math.sqrt(float(e @ K @ e))
    return e if e[1] >= 0 else -e


def _dline(fun, q, e, h: float) -> float:
    """Fourth-order central difference of fun along q + s e at s = 0."""
    f = lambda s: fun(q + s * e)  # noqa: E731
    return (-f(2 * h) + 8 * f(h) - 8 * f(-h) + f(-2 * h)) / (12 * h)


def step(q) -> float:
    return 2e-4 * math.sqrt(_X(q))


def goldstone_coupling(card, phi0: float) -> float:
    """g of result 2, from the numerical metric along the radial direction (general code path)."""
    q = ef.vacuum(card, phi0)
    e = radial_direction(card, phi0)
    return 0.5 * _dline(lambda x: math.log(goldstone_kinetic(card, x)), q, e, step(q))


def dilaton_pair_coupling(card, phi0: float) -> float:
    q = ef.vacuum(card, phi0)
    e = radial_direction(card, phi0)
    kss = lambda x: float(x @ ef.field_metric(card, x) @ x)  # noqa: E731  (= J / F, V2-EF result 1)
    return 0.5 * _dline(lambda x: math.log(kss(x)), q, e, step(q))


def decay_constant(card, phi0: float) -> float:
    return math.sqrt(goldstone_kinetic(card, ef.vacuum(card, phi0)))


def visible_mass_jordan(n: float, y: float = 1.0):
    """Degree-1, O(2)-neutral visible mass m_J = y phi^(1-n) X^(n/2)."""
    return lambda q: y * q[0] ** (1.0 - n) * _X(q) ** (0.5 * n)


def visible_ratio(card, phi0: float, n: float) -> float:
    """R = (e_r . grad ln m_E) / g of result 3."""
    q = ef.vacuum(card, phi0)
    e = radial_direction(card, phi0)
    mJ = visible_mass_jordan(n)
    dlnm = _dline(lambda x: math.log(ef.einstein_mass(card, mJ, x)), q, e, step(q))
    return dlnm / goldstone_coupling(card, phi0)


def width_to_goldstones(g: float, m: float) -> float:
    return g * g * m**3 / (32.0 * math.pi)


def c_constant(m: float = M_H_GEV, v: float = V_EW_GEV, gamma_sm: float = GAMMA_SM_GEV) -> float:
    return 32.0 * math.pi * v * v * gamma_sm / m**3


def br_invisible(R: float, m: float = M_H_GEV, v: float = V_EW_GEV, gamma_sm: float = GAMMA_SM_GEV) -> float:
    return 1.0 / (1.0 + R * R * c_constant(m, v, gamma_sm))


def br_invisible_physical(R: float, rho0: float, m: float = M_H_GEV, v: float = V_EW_GEV,
                          gamma_sm: float = GAMMA_SM_GEV) -> float:
    """Same quantity from the two widths in GeV, with g = 1 / rho0 and kappa = R v / rho0 (decoupling limit)."""
    g_inv = width_to_goldstones(1.0 / rho0, m)
    g_vis = (R * v / rho0) ** 2 * gamma_sm
    return g_inv / (g_inv + g_vis)


def minimum_ratio(limit: float = BR_INV_LIMIT) -> float:
    return math.sqrt((1.0 / limit - 1.0) / c_constant())


if __name__ == "__main__":
    print(f"c = {c_constant():.5f}")
    print(f"BR_inv(R=1) = {br_invisible(1.0):.4f}")
    print(f"R_min = {minimum_ratio():.2f}, rho0 = R_min v = {minimum_ratio() * V_EW_GEV / 1e3:.2f} TeV")
