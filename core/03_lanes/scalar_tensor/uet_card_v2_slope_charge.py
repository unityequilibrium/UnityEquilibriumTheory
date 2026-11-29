"""Card v2 option (b): the dark-energy slope and the fifth-force charge of a fixed mass are one number (wave V2-SC)

Question (topic 0.3, follow-up D2 of topics/0.3_Cosmology_Hubble_Tension/Doc/PROPOSAL_V2_DARK_ENERGY_SCREEN_2026-11-29.md):
the screen found that v2 dark energy (exponential quintessence, slope lam) fits DESI DR2 only if every mass comes
from the fields, because a fixed mass would bring back the Cassini bound. Is that link exact, and how strong is it?

Setup [AI derivation; checked in core/05_tests/physics/test_card_v2_slope_charge.py]. Einstein frame of wave V2-EF
(units M = 1): fields q = (phi, chi_1, chi_2), metric K_ab, F = xi_phi phi^2 + xi_chi X (degree 2),
J = (1 + 6 xi_phi) phi^2 + (1 + 6 xi_chi) X. The dilaton orbit q(s) = e^s q has |dq/ds|_K = sqrt(J / F), so the
canonical length is d sigma = sqrt(J / F) ds and d ln F / d sigma = 2 sqrt(F / J) at every field point.
1. Dark-energy slope (wave V2-UM). Unimodular gravity adds Lambda0 to the Jordan potential, so along the orbit the
   Einstein potential carries Lambda0 / F^2 and
       lam = - d ln(Lambda0 / F^2) / d sigma = 2 d ln F / d sigma = 4 sqrt(F / J).
2. Charge of a fixed Jordan mass m (degree 0, i.e. a dimensionful parameter in the matter sector): m_E = m / sqrt(F),
   so d ln m_E / d sigma = -(1/2) d ln F / d sigma and, with the DEF normalisation alpha_DEF = sqrt(2) d ln m_E / d sigma,
       |alpha_DEF| = (1 / sqrt(2)) d ln F / d sigma = sqrt(2 F / J).
3. Hence, at every field point, for every xi_phi, xi_chi and X:
       lam^2 = 8 alpha_DEF^2          (lam = 2 sqrt(2) |alpha_DEF|).
   Both numbers are the logarithmic rate of change of the one function F along the dilaton orbit. A degree-1 mass has
   alpha_DEF = 0 exactly (V2-EF result 2) while lam is unchanged: decoupling matter does not remove dark energy.
4. Consequence. Cassini, |gamma - 1| = 2 alpha^2 / (1 + alpha^2) <= 2.3e-5 (Bertotti et al. 2003), gives
   alpha_DEF^2 <= 1.15e-5 and so lam <= 0.0096 for any species that keeps a fixed mass. The published exponential
   quintessence fit to DESI DR2 (Akrami, Alestas & Nesseris 2025, arXiv 2504.04226: lam = 0.698 +0.173 / -0.202,
   flat) sits 3.4 sigma of its lower error above that bound; its central value would need |gamma - 1| = 0.11, about
   4.6e3 times the Cassini width. So in v2 a dark-energy slope at the published value requires that no species with a
   fixed mass exists, which is the QCD mass condition the author stated (Card v2 section 1 and section 11 item 5).
   The 3.4 sigma uses one asymmetric error bar of a published fit; it is not a likelihood computed here.
5. Partly fixed masses. If a body's mass is m_J = m0 + m1(q) with m1 of degree 1, then d ln m_E / ds =
   m1 / m_J - 1 = -f, where f = m0 / m_J is the fixed fraction, so
       alpha_DEF = -(lam / (2 sqrt(2))) f,
   the charge is the slope times the fixed fraction. Cassini then bounds f lam <= 0.0096: at lam = 0.698 at most
   f = 1.4 % of the mass of the Sun's matter may be fixed (AI inference; it treats f as the same for the Sun's matter
   and the Cassini signal path, and ignores composition dependence).
Nearest known theory: exponential quintessence of the unimodular Higgs-dilaton model (Garcia-Bellido, Rubio,
Shaposhnikov & Zenhausern 2011); a scalar that drives dark energy and couples universally to matter is bounded by
solar-system tests in the same way in extended quintessence. Not UET-distinct.
Not done here: the quantum (trace-anomaly) coupling, which the dilaton loop map assigns to the choice of subtraction
scale; any likelihood of our own (the screen ruled out a Test Card under STANDARD section 16 B1 and B3).
"""

from __future__ import annotations

import importlib
import math

import numpy as np

ef = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_einstein")

LAMBDA_AKRAMI_2025 = 0.698          # arXiv 2504.04226, flat, 68.3 %
LAMBDA_AKRAMI_2025_LOWER = 0.202    # lower 1 sigma error of the same fit


def _F(card, q) -> float:
    return card.F(q[0], q[1] * q[1] + q[2] * q[2])


def _orbit_derivative(fun, card, q, h: float = 1e-3) -> float:
    """d fun / d sigma along q(s) = e^s q, fourth-order central difference in s, divided by sqrt(J / F)."""
    q = np.asarray(q, dtype=float)
    f = lambda s: fun(q * math.exp(s))  # noqa: E731
    d_ds = (-f(2 * h) + 8 * f(h) - 8 * f(-h) + f(-2 * h)) / (12 * h)
    return d_ds / math.sqrt(ef.J_of(card, q) / _F(card, q))


def slope_along_orbit(card, q, h: float = 1e-3) -> float:
    """lam = - d ln(Lambda0 / F^2) / d sigma (result 1), numerically along the orbit; Lambda0 cancels."""
    return -_orbit_derivative(lambda x: -2.0 * math.log(_F(card, x)), card, q, h)


def slope_analytic(card, q) -> float:
    return 4.0 * math.sqrt(_F(card, q) / ef.J_of(card, q))


def charge_def(card, m_jordan, q, h: float = 1e-3) -> float:
    """alpha_DEF = sqrt(2) d ln m_E / d sigma (result 2) for a Jordan mass function m_jordan(q)."""
    return math.sqrt(2.0) * _orbit_derivative(lambda x: math.log(ef.einstein_mass(card, m_jordan, x)), card, q, h)


def fixed_mass(m: float = 1.0):
    return lambda q: m


def slope_bound_fixed_mass(gamma_bound: float = ef.CASSINI_GAMMA) -> float:
    """Largest lam allowed when some species keeps a fixed mass: lam = 2 sqrt(2) alpha, alpha^2 from |gamma - 1|."""
    a2 = gamma_bound / (2.0 - gamma_bound)
    return 2.0 * math.sqrt(2.0) * math.sqrt(a2)


def mixed_mass(m0: float, y: float):
    """m_J = m0 + y phi: a fixed part m0 plus a field-made part of degree 1 (result 5)."""
    return lambda q: m0 + y * q[0]


def fixed_fraction_bound(lam: float = LAMBDA_AKRAMI_2025) -> float:
    return slope_bound_fixed_mass() / lam


def gamma_needed(lam: float) -> float:
    """|gamma - 1| a fixed-mass species would show if the slope were lam (inverse of result 3)."""
    return abs(ef.gamma_minus_1(lam / (2.0 * math.sqrt(2.0))))


def tension_sigma(lam: float = LAMBDA_AKRAMI_2025, lower: float = LAMBDA_AKRAMI_2025_LOWER) -> float:
    return (lam - slope_bound_fixed_mass()) / lower


if __name__ == "__main__":
    print(f"lam_max (fixed mass, Cassini) = {slope_bound_fixed_mass():.5f}")
    print(f"distance of lam = 0.698 above it = {tension_sigma():.2f} sigma (lower error 0.202)")
    print(f"largest fixed mass fraction at lam = 0.698: {fixed_fraction_bound():.4f}")
    print(f"|gamma - 1| needed at lam = 0.698: {gamma_needed(LAMBDA_AKRAMI_2025):.4f}"
          f" = {gamma_needed(LAMBDA_AKRAMI_2025) / ef.CASSINI_GAMMA:.0f} x Cassini")
