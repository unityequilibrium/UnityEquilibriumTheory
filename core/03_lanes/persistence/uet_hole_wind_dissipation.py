"""Wave WD1 (topic 0.2): does the field of a magnetically launched black-hole wind dissipate before r_h, and how much of
the released energy is burned?

Question (author 2026-12-05, "คำนวณเลย" after "Field dissipation"): WM1 (`C_HOLE_WIND_MAGNETIZATION`) found that a
Michel radial wind (sigma_w = B^2/(4 pi rho v^2) = 1) arrives fast-magnetosonic, is not shock-heated, and keeps its
energy in the field. That energy is burned only if the field dissipates. This wave sizes the two dissipation routes
the field uses for Poynting-dominated outflows, and the share of the released energy that goes straight to electrons.

Field (how each source was read):
- Striped ("AC") flows: a non-axisymmetric rotator makes "a striped outflow ... with reconnectable changes of
  direction of the field", energy release "independent of the opening angle" (Giannios & Spruit 2006,
  astro-ph/0601172, sec. 1.1, passages read); Coroniti 1990, Lyubarsky & Kirk 2001, Drenkhahn & Spruit 2002 [recall].
- Kink ("DC") flows: growth time t_k = r theta gamma / v_A,phi (GS06 eq. 1, "fast kink", passages read) and the field
  sink d(beta r B_phi)/dr = - r B_phi / (c t_k) (GS06 eq. 14, after Drenkhahn 2002, passages read). GS06 state the
  non-linear rate "is not settled" and also run a slower case (eq. 2) reduced by exp(B_p/B_phi); far from the
  Alfven radius B_p/B_phi -> 0 and the two agree. Launch (fast point) at r0 ~ 100 r_g (GS06 sec. 3.4, read).
- Reconnection rate ~0.1 v_A in collisionless plasma, at most ~0.2 (Liu et al. 2017, arXiv 1611.07859, abstract only);
  eps is kept as a parameter.
- Electron share of reconnection heating: Rowan, Sironi & Narayan 2017 (arXiv 1708.04627) eq. 34 (passages read)
      q_e = (1/2) exp[ -(1 - beta_i/beta_max)^3.3 / (1 + 1.2 s_w^0.7) ],  beta_max = 1/(4 s_w),
  with s_w = B^2/(4 pi w) normalized to the enthalpy (~ rho c^2 at low beta); "in the non-relativistic limit ...
  q_e -> 0.18". For this wind s_w = sigma_w v^2/c^2 (AI step: w ~ rho c^2 for a cold wind).
Mapping (AI): "burned" = energy that electrons radiate (inverse Compton on the quasar light) faster than the flow
time, as in WC1/WC2. Whether the black hole's disc field flips polarity, and how often, is not known: t_flip is a
research question, not an input.

Derivation [AI derivation; checked in core/05_tests/physics/test_hole_wind_dissipation.py]
1. Striped wind, non-relativistic, coasting at v: B ~ 1/r and rho ~ 1/r^2, so v_A = v sqrt(sigma_w) is constant and a
   stripe keeps its radial width w = v t_flip (t_flip = time between polarity reversals). Each current sheet eats
   field at eps v_A from both sides, so a stripe is gone after w / (2 eps v_A):
       R_diss = v^2 t_flip / (2 eps v_A) = v t_flip / (2 eps sqrt(sigma_w)).
   Condition to finish inside R:  t_flip < 2 eps sqrt(sigma_w) R / v.  Only the alternating part of the field can
   annihilate: for a square wave of duty D the dissipable share of the Poynting flux is 1 - <B>^2/<B^2> = 1-(2D-1)^2.
2. Kink in a coasting cone of half-angle theta (gamma = 1): with y = r B_phi / (r B_phi)_0, GS06 eq. 14 becomes
   dy/dln r = -(v_A/(v theta)) y = -(sqrt(sigma0)/theta) y^2, since v_A ~ r B_phi. Hence
       y = 1 / (1 + sqrt(sigma0) ln(r/r0) / theta),   remaining Poynting share F = y^2.
   The decay is logarithmic in r: the number of growth times per e-fold of radius is v_A/(v theta), not r-dependent.
3. Electrons radiate on the quasar light in t_e = 3 m_e c / (8 sigma_T U_ph) (non-relativistic inverse Compton,
   energy (3/2) k T over power 4 sigma_T c U kT/(m_e c^2)), independent of T_e. Since U_ph ~ 1/r^2, t_e ~ r^2 while
   the free wind's flow time is r/v: electrons keep up only inside
       R_e = R (R/v) / t_e(R)   (any reference radius R).
   Energy released inside R_e: the electron share q_e is burned at once; released outside R_e it is kept (carried
   out as heat). The proton share goes back to WC2's coupling question either way.
4. Numbers (report(), sigma = 200 km/s, M = M_sigma, L = L_Edd, v = 0.1c, sigma_w = 1, eps = 0.1, r_h = 34 pc):
       electrons in the free wind: t_e / (r_h/v) = 39, so R_e = 0.86 pc. My rough guess before computing (that
         electrons cool at once everywhere inside r_h) was wrong: the fast free wind outruns its own cooling.
       striped: dissipation inside r_h needs t_flip < 2.2e2 yr (~7e2 orbits at r0 = 100 r_g); inside R_e, where
         electrons burn it, t_flip < 5.6 yr (~18 orbits)
       kink (theta = 1 rad): remaining Poynting share 0.82% at r_h and 1.9% at R_e (log decay: ln(R_e/r0) = 6.4);
         theta = pi/2: 1.8% at r_h
       electrons: q_e = 0.19 (s_w = 0.01), so the share burned directly is 0.19 of the wind's Poynting flux under
         fast kink; the other ~0.79 heats protons
   Reading (AI inference): if the fast-kink rate holds for a wide wind, the field is released within about a parsec
   and about a fifth of the wind's energy is burned there by electrons; the rest heats protons, which the fast wind
   carries out, so it is burned only as fast as WC2's coupling allows once the flow slows. A striped wind burns only
   if the disc flips polarity within a few years.

Where it fails: linear kink rates are derived for jets (cylinders); applying t_k = r theta / v_A to a wide wind is
an assumption. The flow is held at constant v (GS06 show dissipation also accelerates it, which lowers sigma_w).
Rowan et al. simulate antiparallel reconnection without guide field and count heating only (not bulk outflow).
Kink turbulence may split heat differently from reconnection (Kawazura et al. 2019 via WC2 is the other bracket).
Not UET-distinct; no data.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import exp, log, pi, sqrt

wc = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_cooling")

EPS_REC = 0.1  # Liu et al. 2017 (abstract): collisionless rate ~0.1, max ~0.2
R0_RG = 100.0  # GS06 sec. 3.4: fast point r0 ~ 100 r_g


def v_alfven(v: float, sigma_w: float) -> float:
    return v * sqrt(sigma_w)


def striped_dissipation_radius(v: float, t_flip: float, sigma_w: float, eps: float = EPS_REC) -> float:
    return v**2 * t_flip / (2.0 * eps * v_alfven(v, sigma_w))


def t_flip_max(r: float, v: float, sigma_w: float, eps: float = EPS_REC) -> float:
    return 2.0 * eps * v_alfven(v, sigma_w) * r / v**2


def ac_share(duty: float) -> float:
    return 1.0 - (2.0 * duty - 1.0) ** 2


def kink_remaining(sigma0: float, theta: float, ln_r: float) -> float:
    return 1.0 / (1.0 + sqrt(sigma0) * ln_r / theta) ** 2


def kink_rhs(ln_r: float, y, sigma0: float, theta: float):
    """GS06 eq. 14 with gamma = 1, v constant, written for y = r B_phi / (r B_phi)_0."""
    return [-(sqrt(sigma0) * y[0] / theta) * y[0]]


def launch_radius(m: float) -> float:
    return R0_RG * wc.G * m / wc.C**2


def rowan_qe(beta_i: float, s_w: float) -> float:
    beta_max = 1.0 / (4.0 * s_w)
    return 0.5 * exp(-(1.0 - beta_i / beta_max) ** 3.3 / (1.0 + 1.2 * s_w**0.7))


def s_w_of_wind(sigma_w: float, v: float) -> float:
    return sigma_w * v**2 / wc.C**2


def t_electron_compton(lum: float, r: float) -> float:
    return 3.0 * wc.M_E * wc.C / (8.0 * wc.SIGMA_T * wc.u_photon(lum, r))


def electron_burn_radius(lum: float, v: float, r_ref: float) -> float:
    """Radius where t_e equals the free-wind flow time r/v (t_e ~ r^2)."""
    return r_ref * (r_ref / v) / t_electron_compton(lum, r_ref)


@dataclass
class Numbers:
    r_h_pc: float
    ln_rh_over_r0: float
    t_flip_max_yr: float
    t_flip_max_over_orbit: float
    kink_remaining_theta1: float
    kink_remaining_theta_half_pi: float
    s_w: float
    q_e: float
    t_e_over_flow: float
    r_e_pc: float
    t_flip_max_burn_yr: float
    t_flip_max_burn_over_orbit: float
    kink_remaining_at_r_e: float
    burned_direct_kink_theta1: float


def report(sigma_kms: float = 200.0, v_over_c: float = 0.1, sigma_w: float = 1.0) -> Numbers:
    s = sigma_kms * wc.KM
    m = wc.m_sigma(s)
    lum = wc.luminosity(m)
    rh = wc.r_influence(m, s)
    v = v_over_c * wc.C
    r0 = launch_radius(m)
    ln_r = log(rh / r0)
    tf = t_flip_max(rh, v, sigma_w)
    t_orb = 2.0 * pi * sqrt(r0**3 / (wc.G * m))
    k1 = kink_remaining(sigma_w, 1.0, ln_r)
    sw = s_w_of_wind(sigma_w, v)
    qe = rowan_qe(0.0, sw)
    re = electron_burn_radius(lum, v, rh)
    tfb = t_flip_max(re, v, sigma_w)
    ke = kink_remaining(sigma_w, 1.0, log(re / r0))
    return Numbers(rh / wc.PC, ln_r, tf / wc.YR, tf / t_orb, k1, kink_remaining(sigma_w, pi / 2, ln_r), sw, qe,
                   t_electron_compton(lum, rh) / (rh / v), re / wc.PC, tfb / wc.YR, tfb / t_orb, ke,
                   (1.0 - ke) * qe)


if __name__ == "__main__":
    print(report())
