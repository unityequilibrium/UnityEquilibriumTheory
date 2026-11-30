"""Which entropy assumption gives an extra pull, and what does it cost? (wave EN1, topic 0.1)

Question (author's original picture of topic 0.1, "the halo is an information shadow"; GT1 excluded the shadow's own
energy): if space's entropy responds to matter, which assumption gives flat curves, and does it fit the principles UET
already uses (conservation, T_dS of wave D6, free fall is unforced, SYNTHESIS_AUDIT part 7)? Choosing these three
routes from the literature is an AI choice (AI_FROM_FIELD); the author did not propose them.

Scope: static, spherical, weak field, isolated mass, Planck 2018 values of wave D6. SI units.

Results [AI derivation; checked in core/05_tests/physics/test_entropy_extra_pull.py]:
0. Condition. For an extra pull g_x = K g_N^p r^q, a flat curve needs q = 2p - 1 and gives M ~ V^(2/p). The measured
   forward slope 3.72 +- 0.16 (arXiv:2608.03576, abstract) needs p = 0.538 +- 0.023: near 1/2 (q = 0, an
   acceleration scale), far from 1 (a length scale).
A. Entropy that depends on geometry only, S(A) (holographic screens, E = N k T/2, N ~ A): g = g_N * 4 l_P^2 dS/dA. Any
   S(A) gives p = 1. A volume term that equals the area term at the horizon L gives g = g_N (1 + 3r/(2L)): flat, but
   V^2 = 3 G M/(2L), wrong slope and about 600 to 1800 times too slow for 1e11 to 1e9 M_sun.
B. De Sitter plus Unruh temperature (Milgrom 1999, astro-ph/9805346, read): T = sqrt(a^2 + (c H_L)^2) hbar/(2 pi c k), excess
   over T_dS as inertia: g_N = sqrt(g^2 + b^2) - b, b = c H_L, so g = sqrt(g_N^2 + 2 b g_N). p = 1/2 comes out with no free
   parameter, but a0 = 2 c H_L is 9 (7) times the measured 1.19e-10 (1.50e-10), and at high g a CONSTANT extra pull b remains. Even with
   b fitted to galaxies (a0/2 = 6e-11 m/s^2) it exceeds the Saturn bound 1.1e-15 m/s^2 about 5e4 times (bound scaled from
   Banik and Kroupa 2020, arXiv:2006.06000, abstract: 7000 km drift at 4.8e-11 against a 160 m 5 sigma limit). It also needs
   a proper acceleration, which a freely falling star does not have, against the author's "free fall is unforced".
   The other natural combination, T^2 - T_dS^2, gives exactly g = g_N.
C. Verlinde 2016 (arXiv:1611.02269, read through a query): removed entropy 2 pi M r/hbar, volume entropy, strain at its
   maximum, eq. 7.40: g_D^2 = a_M (1/r^2) d(G M r)/dr with a_M = c H/6. p = 1/2; a_M = 1.09e-10 (H0) or 0.90e-10 (H_L). The
   square root comes only from taking the strain inequality as an equality, and for an extended mass g_D exceeds the MOND
   value by sqrt(1 + dlnM/dlnr) (2 inside a uniform sphere). Lelli et al. 2017 (arXiv:1702.04355) need M/L about 0.2
   instead of 0.5. Dai and Stojkovic 2017 (arXiv:1710.00946, abstract) find the strain step inconsistent (Newton returns);
   Milgrom and Sanders 2016 (arXiv:1612.09582, abstract) find it conflicts with solar-system bounds as it stands.
D. Who pays? If the apparent mass M_D is real gravitating energy drawn from the local Lambda energy, M_D(r) <= M_L(r) only for
   r >= r_pay = sqrt(2 sqrt(a_M G M))/H_L, megaparsecs. Inside, local Lambda energy cannot pay, so C must change the law of
   gravity (not only move energy), which Jacobson's equilibrium route with conserved T and constant entropy density does not
   allow (it returns GR + Lambda; SYNTHESIS_AUDIT P13).

None of the three fits all the principles. Nearest known theory: Verlinde 2010/2016, Milgrom 1999, Jacobson 1995. Not
UET-distinct. Other entropy assumptions are not excluded.
"""

from __future__ import annotations

import importlib
import math

from scipy import constants as k

_div = importlib.import_module("core.03_lanes.persistence.uet_cosmic_divider")
G, C = k.G, k.c
H0, H_L = _div.H0, _div.H_L
B_DS = C * H_L               # de Sitter acceleration
A_M_H0, A_M_HL = C * H0 / 6, C * H_L / 6
SLOPE, SLOPE_ERR = 3.72, 0.16          # arXiv:2608.03576 (abstract)
A0_SPARC, A0_MIGHTEE = 1.19e-10, 1.50e-10  # arXiv:2303.11314, arXiv:2608.03576 (abstracts)
SATURN_BOUND = 0.4 * 1.2e-10 * 160.0 / 7.0e6  # m/s^2, linear scaling of arXiv:2006.06000 (abstract)


def power_index(slope: float) -> float:
    """p of g_x = K g_N^p r^(2p-1) from the slope of M ~ V^slope."""
    return 2 / slope


def screen_factor(dS_dA) -> float:
    """g/g_N = 4 l_P^2 dS/dA (dS_dA in units of 1/l_P^2)."""
    return 4 * dS_dA


def volume_entropy_slope(r: float, L: float) -> float:
    """dS/dA (units 1/l_P^2) for S = A/4 + s V with s V(L) = A(L)/4."""
    return 0.25 + 3 / (4 * L) * (r / 2)


def flat_speed_volume(M: float, L: float = C / H_L) -> float:
    return math.sqrt(1.5 * G * M / L)


def ds_unruh(g_newton: float, b: float = B_DS) -> float:
    """Acceleration g with g_N = sqrt(g^2 + b^2) - b."""
    return math.sqrt(g_newton * (g_newton + 2 * b))


def verlinde(M, dM_dr, r: float, a_m: float = A_M_H0) -> float:
    """g_D from eq. 7.40 of arXiv:1611.02269 differentiated."""
    return math.sqrt(a_m * (G * M / r**2 + G * dM_dr / r))


def verlinde_integral(mass, r: float, a_m: float = A_M_H0, n: int = 4000, power: int = 4) -> float:
    """Left side of eq. 7.40, int G M_D^2/r'^2 dr', by the midpoint rule on a grid dense near 0."""
    total = 0.0
    for i in range(n):
        x = (i + 0.5) / n
        rr = r * x**power
        h = rr * 1e-5
        dm = (mass(rr + h) - mass(rr - h)) / (2 * h)
        md = verlinde(mass(rr), dm, rr, a_m) * rr * rr / G
        total += G * md * md / rr**2 * r * power * x ** (power - 1) / n
    return total


def lambda_mass(r: float) -> float:
    """Mass of the Lambda energy inside r (density only)."""
    return H_L**2 * r**3 / (2 * G)


def pay_radius(M: float, a_m: float = A_M_HL) -> float:
    """Radius beyond which the local Lambda energy exceeds the deep apparent mass sqrt(a_m M/G) r."""
    return math.sqrt(2 * math.sqrt(a_m * G * M)) / H_L
