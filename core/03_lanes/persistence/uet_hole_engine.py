"""Wave BH2 (topic 0.2): how does a spinning hole share usable energy with what orbits it?

Question (author 2026-11-17: what orbits a black hole uses energy together with it; topic 0.2). Wave BH1
(C_ORBIT_HOLE_EXCHANGE) found the gravitational channel tiny. The large channel is the hole's rotation, filled by a disc
and emptied through a magnetic load. The hole "scraping" space is a picture and is not modelled.

Field (it has answered each piece; abstracts read): Blandford-Znajek with a horizon resistance, torques and dissipation
confirmed in simulations, hole and load near impedance matching (Penna, Narayan and Sadowski 2013, arXiv 1307.4752);
more energy out than in at spin 0.99, about 140% (Tchekhovskoy, Narayan and McKinney 2011, 1108.0412); at most 9% of the
mass as Poynting flux (Lee, Wijers and Brown 1999, astro-ph/9906213); one half of the rotational work outward and one
half into the area at matching, 1 - exp(1/4)/sqrt 2 = 0.09206 (Ruffini and Sonnino 2026, 2609.01534); the membrane
picture of where the energy leaves is disputed (Komissarov 2004, astro-ph/0402403); thin-disc spin limit 0.998 (Kesden,
Lockhart and Phinney 2010, 1005.0627). Gain if the result only matches: the hole is read with the same three words as
every other system of UET (store, burn, trace), so it can be compared with them.

G = c = hbar = k = 1, hole mass M, spin chi, s = sqrt(1 - chi^2).

Results [AI derivation; checked in core/05_tests/physics/test_hole_engine.py]
1. Store. W = M - M_irr, M_irr = M sqrt((1 + s)/2); 29.3% of M at chi = 1. The trace that cannot be used again is the
   area: A/4 = 4 pi M_irr^2.
2. Load turning at Omega_F with a torque linear in the slip, Jdot = -g (Omega_H - Omega_F) (the horizon resistance):
       power to the load  g Omega_F (Omega_H - Omega_F),    burn in the hole  T_H d(A/4)/dt = g (Omega_H - Omega_F)^2,
   so P = T sigma and the burn is quadratic in the slip, the form of layer-2 friction. The load gets the fraction
   k = Omega_F / Omega_H of the rotational work; power is largest at k = 1/2, where the hole burns as much as it gives.
   A load that takes power makes the hole write area.
3. Emptying at fixed k is exact: d ln M = -(k/2) s ds / ((1 + s)(1 - k + k s)). From chi = 1 the load receives
   29.3% of M at k -> 1 (no burn, no power) and 1 - e^{1/4}/sqrt 2 = 9.2% of M at k = 1/2, 31.4% of the store.
4. Filling by matter from the last stable orbit (energy E, angular momentum L per rest mass): one unit of rest mass
   splits into
       1 - E radiated,   E - dM_irr into the store,   dM_irr locked, with T_H dS = E - Omega_H L >= 0 (zero at chi = 1).
   From chi = 0 to 1 a rest mass 1.846 M_i is needed (Bardeen 1970, from memory; here integrated). Of all rest mass
   that went in (2.846 M_i): 13.9% radiated by the disc, 25.2% kept as store, 60.9% locked in area. With a k = 1/2 load
   the usable total is 13.9% + 7.9% = 21.9%. Real holes stop near 0.998 or lower.
5. So what orbits the hole does use energy together with it: the hole stores part of what the infalling matter gives up
   and returns at most all of W, at matching a third of it. This does not lengthen the life of a free orbit (BH1).

Where it fails: a steady, axisymmetric hole; g and Omega_F are set by plasma that is not derived here; the linear torque
is the membrane result and its reading is disputed; capture of disc light is ignored (it sets 0.998); no jets, no
interior, no information problem, nothing about galaxies. Choice of channel: AI, from the sources. Not UET-distinct.
"""

from __future__ import annotations

from math import exp, log, pi, sqrt

from scipy.integrate import quad, solve_ivp


def root(chi: float) -> float:
    return sqrt(max(0.0, 1.0 - chi * chi))


def omega_h(chi: float, m: float = 1.0) -> float:
    return chi / (2.0 * m * (1.0 + root(chi)))


def temperature(chi: float, m: float = 1.0) -> float:
    return root(chi) / (4.0 * pi * m * (1.0 + root(chi)))


def entropy(m: float, j: float) -> float:
    return 2.0 * pi * m * m * (1.0 + root(j / (m * m)))


def irreducible(m: float, chi: float) -> float:
    return m * sqrt((1.0 + root(chi)) / 2.0)


def store_fraction(chi: float) -> float:
    return 1.0 - irreducible(1.0, chi)


# load -----------------------------------------------------------------------------------------------------------------
def load_power(g: float, chi: float, k: float, m: float = 1.0) -> float:
    w = omega_h(chi, m)
    return g * k * w * (w - k * w)


def horizon_burn(g: float, chi: float, k: float, m: float = 1.0) -> float:
    w = omega_h(chi, m)
    return g * (w - k * w) ** 2


def final_mass(chi: float, k: float) -> float:
    """M_final / M after emptying the spin at fixed k = Omega_F / Omega_H (result 3)."""
    s0 = root(chi)
    i = quad(lambda s: s / ((1 + s) * (1 - k + k * s)), s0, 1.0, epsabs=0, epsrel=1e-12, limit=400)[0]
    return exp(-0.5 * k * i)


def final_mass_matched(chi: float) -> float:
    s0 = root(chi)
    return exp(-0.5 * (log(2 / (1 + s0)) + 0.5 - 1 / (1 + s0)))


def emptying_ode(chi: float, k: float) -> tuple[float, float]:
    """(M, area entropy) at J = 0 from dM = k Omega_H dJ, integrated in J."""
    def rhs(j, y):
        return [k * omega_h(min(1.0, j / y[0] ** 2), y[0])]
    sol = solve_ivp(rhs, (chi, 0.0), [1.0], method="DOP853", rtol=1e-12, atol=1e-14)
    m = float(sol.y[0, -1])
    return m, entropy(m, 0.0)


# filling --------------------------------------------------------------------------------------------------------------
def isco(chi: float) -> float:
    z1 = 1 + (1 - chi**2) ** (1 / 3) * ((1 + chi) ** (1 / 3) + (1 - chi) ** (1 / 3))
    z2 = sqrt(3 * chi**2 + z1**2)
    return 3 + z2 - sqrt((3 - z1) * (3 + z1 + 2 * z2))


def orbit(r: float, chi: float) -> tuple[float, float]:
    """(E, L / M) per rest mass of the prograde circular orbit at radius r (M = 1)."""
    d = sqrt(1 - 3 / r + 2 * chi / r**1.5)
    return (1 - 2 / r + chi / r**1.5) / d, sqrt(r) * (1 - 2 * chi / r**1.5 + chi**2 / r**2) / d


def heat_per_rest_mass(chi: float) -> float:
    e, ell = orbit(isco(chi), chi)
    return e - omega_h(chi) * ell


def split(chi: float) -> tuple[float, float, float]:
    """(radiated, stored, locked) per unit of accreted rest mass."""
    e, _ = orbit(isco(chi), chi)
    locked = heat_per_rest_mass(chi) / temperature(chi) / (8 * pi * irreducible(1.0, chi))
    return 1 - e, e - locked, locked


def fill(chi_end: float) -> tuple[float, float]:
    """(M / M_i, accreted rest mass / M_i) when spun up from zero to chi_end: d ln M / d chi = E / (L - 2 chi E)."""
    def rhs(c, y):
        e, ell = orbit(isco(c), c)
        dlnm = e / (ell - 2 * c * e)
        return [dlnm, dlnm / e * exp(y[0])]
    sol = solve_ivp(rhs, (0.0, chi_end), [0.0, 0.0], method="DOP853", rtol=1e-10, atol=1e-12)
    return exp(float(sol.y[0, -1])), float(sol.y[1, -1])
