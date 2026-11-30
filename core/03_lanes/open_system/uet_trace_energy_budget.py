"""Can the energy a galaxy writes into its surroundings supply the missing gravity? (wave GT1, topic 0.1)

Question (author's original picture of topic 0.1, "the halo is the galaxy's information shadow"; proposition items 7
and 9): if the trace gravitates through its energy, how much extra pull can it give? Reading the shadow as energy is
an AI choice; a shadow made of entropy without energy is not covered.

Scope: GR, spherical, weak field far from horizons, trace energy taken from the galaxy's own matter, no energy taken
from Lambda or from outside. SI units in the functions; G = c = 1 in the symbolic part.

Results [AI derivation; checked in core/05_tests/physics/test_trace_energy_budget.py]:
1. A steady outflow of power L carried outward at speed v (radial pressure rho v^2) has rho c^2 = L / (4 pi r^2 v) and
   active density rho (1 + v^2/c^2), so the extra acceleration is G L (1 + v^2/c^2) / (c^2 v r): a FLAT curve,
       V^2 = G L (1 + v^2/c^2) / (c^2 v),   V^2 = 2 G L / c^3 for light.
   For light the exact Vaidya metric gives the same: static observers feel m/r^2 + L/r to leading order with
   m(u) = m(t) + L r. The 1/r acceleration is already in Kutschera and Jalocha 2004 (astro-ph/0407447, abstract).
2. Size, with no free parameter: to keep V the galaxy would use up the mass-energy M_dyn c^2 = V^2 R c^2 / G in
       t = (R / v) (1 + v^2/c^2) ,   t = 2 R / c for light,
   the time the carrier needs to cross the halo (times 1 to 2). Any carrier faster than the orbital speed empties the
   galaxy in less than one orbit, 2 pi R / V.
3. A trace that stays. If a fraction eps of the initial matter energy is turned into trace kept inside R, the ratio of
   active mass to remaining matter is at most 1 + k eps / (1 - eps), k = 2 for radiation and 4 for any stress obeying
   the dominant energy condition. Writing energy moves gravity; it does not create it.
4. Scaling: V^2 proportional to L, i.e. slope 2 in log(power) against log V if power follows baryonic mass, while the
   measured baryonic Tully-Fisher forward slope is 3.72 +- 0.16 (arXiv:2608.03576, abstract).

So an energy trace has the right radial shape and fails in size and scaling; a "shadow" that works must not be the
trace's own energy (for example an entropy effect as in Verlinde 2016, arXiv:1611.02269), or must draw energy from
elsewhere. Nearest known theory: Vaidya 1951, null dust. Not UET-distinct.
"""

from __future__ import annotations

import math

from scipy import constants as k

G, C = k.G, k.c
L_SUN = 3.828e26        # W, IAU 2015 nominal value (exact by definition)
M_SUN = 1.32712440e20 / G  # kg, from the IAU 2015 nominal solar mass parameter
KPC = 1e3 * k.parsec


def active_factor(beta: float) -> float:
    """(rho + p_r/c^2)/rho of a cold radial stream of speed beta c."""
    return 1 + beta * beta


def flat_speed(power: float, beta: float = 1.0) -> float:
    """Flat circular speed supplied by the outflowing trace alone."""
    return math.sqrt(G * power * active_factor(beta) / (C**3 * beta))


def required_power(V: float, beta: float = 1.0) -> float:
    return V * V * C**3 * beta / (G * active_factor(beta))


def exhaustion_time(V: float, R: float, beta: float = 1.0) -> float:
    """Time to spend the dynamical mass-energy V^2 R c^2 / G at the required power."""
    return V * V * R / G * C * C / required_power(V, beta)


def orbits_before_exhaustion(V: float, beta: float = 1.0) -> float:
    """Exhaustion time over the orbital period 2 pi R / V (independent of R)."""
    return V / (2 * math.pi * C) * active_factor(beta) / beta


def shell_acceleration(power: float, r: float, beta: float, shells: int, r_in: float) -> float:
    """Second route: midpoint sum of G m / r^2 over outflow shells between r_in and r."""
    dr = (r - r_in) / shells
    total = 0.0
    for i in range(shells):
        x = r_in + (i + 0.5) * dr
        rho = power / (4 * math.pi * x * x * beta * C**3)
        total += 4 * math.pi * x * x * rho * active_factor(beta) * dr
    return G * total / (r * r)


def max_mass_ratio(eps: float, kfac: float = 2.0) -> float:
    """Largest (active mass)/(remaining matter) when a fraction eps became trace kept inside R."""
    return 1 + kfac * eps / (1 - eps)


def required_fraction(ratio: float, kfac: float = 2.0) -> float:
    """Fraction eps of the matter that must have become trace to reach a mass ratio."""
    x = (ratio - 1) / kfac
    return x / (1 + x)


def hydrogen_to_helium_fraction() -> float:
    """Energy fraction released by 4 H -> He (CODATA masses, atoms without electron binding)."""
    h = k.m_p + k.m_e
    he = k.value("alpha particle mass") + 2 * k.m_e
    return 1 - he / (4 * h)


# SPARC Table 1 (Lelli, McGaugh & Schombert 2016), read on the SPARC web page 2026-11-30; a few large and small
# galaxies chosen by the AI to show scale only: L[3.6] (1e9 L_sun), M_HI (1e9 M_sun), R_HI (kpc), V_flat (km/s)
SPARC_SCALE = {
    "NGC2841": (188.121, 9.775, 45.12, 284.8),
    "NGC3198": (38.279, 10.869, 35.66, 150.1),
    "UGC00128": (12.020, 7.431, 31.27, 129.3),
    "NGC6503": (12.845, 1.744, 14.05, 116.3),
    "DDO154": (0.053, 0.275, 4.96, 47.0),
}


def scale_row(name: str, ml: float, gas: float):
    """(light-carried flat speed if the bolometric power were L[3.6], required/L[3.6] power, exhaustion time, M_dyn/M_b).

    ml: assumed stellar mass-to-light ratio, gas: M_gas/M_HI; both are scanned, not known.
    """
    lum, hi, r, v = SPARC_SCALE[name]
    power, V, R = lum * 1e9 * L_SUN, v * 1e3, r * KPC
    baryons = (ml * lum + gas * hi) * 1e9 * M_SUN
    return flat_speed(power), required_power(V) / power, exhaustion_time(V, R), V * V * R / G / baryons
