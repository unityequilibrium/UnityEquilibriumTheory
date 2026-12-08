"""Wave LS1 (topic 0.2): can a gas disc inside the hole's sphere of influence carry the cold feeding inward?

Question (author 2026-12-07: "Last 50 pc step", then "คำนวณเลย"; the question is an AI choice following CD1). CD1 found
clouds reach the ~50 pc sphere of influence easily but keep spin, so they settle into a disc. Gas in a disc flows in only
as fast as it passes angular momentum outward. How fast can a disc do that before its own gravity breaks it into stars,
and is that enough for the rates CF1 found each hole needs?

Field: steady alpha discs (Shakura & Sunyaev 1973; Mdot = 3 pi nu Sigma) [recall]; self-gravity sets a ceiling on
viscous inflow and turns gas into stars (Shlosman & Begelman 1989; Goodman 2003) [recall]; global gravitational torques
(bars within bars, then an m = 1 eccentric mode at 1-10 pc) carry 1-10 M_sun/yr in gas-rich nuclei (Hopkins & Quataert
2010, 0912.3257 [abstract]); with global torques a starburst can eat the gas before it reaches the hole (Thompson,
Quataert, Murray 2005, astro-ph/0503027 [abstract]). The ceiling is textbook; the wave derives it for any rotation law
and applies it per system to the CF1 rates. Not UET-distinct. Mapping (income passing a store-limited channel): AI.

Results [AI derivation; checked in core/05_tests/physics/test_last_step.py]
1. Rotation Omega ~ r^-q. Far from the inner edge a steady disc carries Mdot = 2 pi q nu Sigma (angular momentum flux;
   3 pi nu Sigma for Kepler, q = 3/2). With nu = alpha c_s H, H = c_s / Omega and the Toomre limit
   Q = c_s kappa / (pi G Sigma) >= Q_c, kappa^2 = 2 (2 - q) Omega^2, the largest steady inflow is
       Mdot_max = 2 q sqrt(2 (2 - q)) alpha c_s^3 / (G Q_c)      (= 3 alpha c_s^3 / G for Kepler, Q_c = 1),
   independent of radius and hole mass. At c_s = 10 km/s, alpha = 0.01: 0.0070 M_sun/yr.
2. Viscous inflow time t_visc = r^2 / nu = (v_K / c_s)^2 / (alpha Omega): 6.4 Gyr at 10 pc around 1e9 M_sun for
   c_s = 10 km/s, alpha = 0.01 (AI round values).
3. The alpha a stable disc needs to carry Mdot: alpha_need = G Q_c Mdot / (3 c_s^3). Applied to the CF1 hole rates
   (20 Rafferty et al. 2006 systems): topics/0.2_Black_Hole_Physics/Result/ls1_last_step_2026-12-07.json (script
   core/03_lanes/persistence/ls1_last_step_rafferty.py).
4. Per system at c_s = 10 km/s and eta = 0.1: median alpha_need 0.037; 8 of 20 above 0.1; MS 0735.6+7421 and Zw 3146
   above 1 (max 1.7). At c_s = 5 km/s: median 0.30, 6 above 1 (also A133, Cygnus A, PKS 0745-191, Sersic 159/03).
   With a MAD jet (eta = 1.4) at 10 km/s: median 0.0027, max 0.12, none above 1. So a stable disc can feed most holes
   with a modest alpha; the strongest jets need either a MAD efficiency, global gravitational torques, or the spin
   store (JL1). Since t_visc grows as r^(1/2), the disc must be fed close in (a few pc) to answer within ~1 Gyr.

Where it fails: thin, steady, locally viscous disc with one effective sound speed (thermal plus turbulent, AI range
5-20 km/s); Q_c = 1; alpha above ~1 is not a local viscosity, so alpha_need > 1 means only global torques, clumpy
infall or a higher jet efficiency can do it; no star formation losses, winds or disc mass budget.
"""

from __future__ import annotations

from math import pi, sqrt

G_CGS = 6.674e-8
M_SUN = 1.989e33
YR = 3.156e7
KM = 1e5
PC = 3.0857e18


def mdot_max(alpha: float, c_s_kms: float, q: float = 1.5, q_c: float = 1.0) -> float:
    """Result 1, g/s."""
    c = c_s_kms * KM
    return 2.0 * q * sqrt(2.0 * (2.0 - q)) * alpha * c**3 / (G_CGS * q_c)


def msun_per_yr(rate: float) -> float:
    return rate * YR / M_SUN


def alpha_needed(mdot_msun_yr: float, c_s_kms: float, q: float = 1.5, q_c: float = 1.0) -> float:
    """Result 3."""
    return mdot_msun_yr * M_SUN / YR / mdot_max(1.0, c_s_kms, q, q_c)


def viscous_time_yr(r_pc: float, m_sun: float, c_s_kms: float, alpha: float) -> float:
    """Result 2 for a Keplerian disc."""
    r = r_pc * PC
    omega = sqrt(G_CGS * m_sun * M_SUN / r**3)
    v_k = omega * r
    return (v_k / (c_s_kms * KM)) ** 2 / (alpha * omega) / YR


def sigma_toomre(c_s_kms: float, omega: float, q: float = 1.5, q_c: float = 1.0) -> float:
    kappa = sqrt(2.0 * (2.0 - q)) * omega
    return c_s_kms * KM * kappa / (pi * G_CGS * q_c)


if __name__ == "__main__":
    print(msun_per_yr(mdot_max(0.01, 10.0)), viscous_time_yr(10.0, 1e9, 10.0, 0.01) / 1e9)
