"""Wave HN1 (core): is a black hole the place to stop for a thing that has no cold rest?

Question (left open by wave NR1, C_TOO_HEAVY_TO_REST): a ball too heavy to lie cold ends behind a horizon. A hole is dark and very cold. Has the thing come to rest there, or is the hole one more step?

Physics in words, written before the calculation. A stone that gains heat gets warmer and gives more, so it is pushed back to where it was: a rest. A hole that gains gets colder and takes more; one that loses
gets hotter and gives more. So equal temperature should be the top of a hill for it, not the bottom of a valley. If the surroundings are shut in and small, what the hole takes cools them too, and that may
stop it. Not sure beforehand: which of stone, hole and empty space comes last. Extremes: endless surroundings, no rest; hardly any surroundings, a rest.

Field. A hole with radiation in a closed box: Hawking 1976, Gibbons and Perry 1978 (known from textbooks, not opened); Page 1981 (abstract); it stays in its state until very near the point where that state is
gone: Parentani, Katz and Okamoto 1994 (gr-qc/9410015, abstract). Hole and outer horizon with dark energy: Gibbons and Hawking 1977, Ginsparg and Perry 1983 (not opened); the weight of a hole there is the
sum of both horizon entropies: Morvan, van der Schaar and Visser 2022 (2203.06155, abstract). The field has answered the question; we reproduce it. Gain if it only matches: 'rest', 'step' and 'last end' are
told apart by one test, joined to premise 1 and to waves KL1 and NR1. In our records: C_L3_BLACK_HOLE_DIVIDER (colder as it takes in, today's crossing mass, its lifetime), used here and not repeated.

Results [AI derivation; checked in core/05_tests/physics/test_hole_no_rest.py]
1. In endless surroundings at one temperature T0 the usable energy of a hole, M c^2 - T0 S, has a top where the hole is as warm as they are, and no floor above it. Lighter holes go to nothing, heavier ones
   take without end. So 'the usable energy falls until it reaches a floor' (premise 1) needs surroundings that can run out; endless ones and a hole have no common end.
2. Shut in with radiation, a hole rests if and only if the radiation holds at most a quarter of the hole's energy; there is then a second place to stop, no hole at all, and the hole is the better of the two
   when it holds more than 97.7 % of everything. For a hole of one sun the largest such box is 1e14 light years in radius: the box need not be small (I had expected that), it only has to be shut and not grow.
3. Our space grows and has dark energy. There a hole is always warmer than the outer horizon, at every mass a hole can have, so once the sky has cooled it gives and never stops. Total entropy orders the three:
   stone < hole < empty space, at every mass. In units of the entropy of empty space, a mass takes away r_b r_c/L^2 as a hole and one minus r_c^2/L^2 as a stone.
4. So a hole is a step, not a rest, and the last end is the same for the stone and for the hole. A stone waits because the way is shut (C_KEPT_UNTIL_A_FORM_COMES); a hole lets out by itself.
5. A cold hole gives worth to heat that had none. Heat at the same temperature everywhere can do no work; with a hole of one sun near, all but 3e-8 of the energy of the sky's radiation could. So 'used up' is
   said relative to the coldest thing within reach, and it is not made anew: the entropy of the sky goes into the hole and the total never falls.

Where it fails: that a hole gives off heat is Hawking's calculation; nobody has seen it from a real hole. No turning, no charge; the last stage of a hole, when it is as small as a Planck length, is not known; what becomes of the record of what fell in is not touched. Only light in the box, whose own
weight and the wall are left out. Result 3 takes the entropy of the outer horizon as real and dark energy as constant, and says what is favoured, not when: for a stone nobody has seen such a passage. Work from
the sky's heat is a bound for a perfect engine, not a machine. 'Step' against 'rest' is an AI reading. Not UET-distinct.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_black_hole_divider as bh  # noqa: E402
from uet_black_hole_divider import C_LIGHT, HBAR, K_B, M_SUN, T_CMB, YEAR  # noqa: E402

A_RAD = np.pi**2 * K_B**4 / (15 * (HBAR * C_LIGHT) ** 3)  # energy density of light = A_RAD T^4
LIGHT_YEAR = C_LIGHT * YEAR


# ---- endless surroundings --------------------------------------------------------------------------------------------------------------

def usable(mass, around):
    """Usable energy (J) of a hole in endless surroundings at that temperature; no hole counts as zero."""
    return mass * C_LIGHT**2 - around * bh.entropy(mass)


def net_intake(mass, around):
    """W of light taken in minus W given out, with the catching area of a hole much wider than the light's wavelength. For smaller holes only the sign is right."""
    catch = 27 * np.pi * (bh.G_NEWTON * mass / C_LIGHT**2) ** 2
    return catch * C_LIGHT * A_RAD * (around**4 - bh.hawking_temperature(mass) ** 4)


# ---- shut in with light ----------------------------------------------------------------------------------------------------------------

def total_entropy(mass, energy, volume):
    """Entropy (J/K) of a hole and light that share an energy (J) in a closed box (m^3)."""
    light = energy - mass * C_LIGHT**2
    return bh.entropy(mass) + 4 / 3 * (A_RAD * volume) ** 0.25 * light**0.75


def equal_warmth(share):
    """Where the hole holds that share of the energy and both are equally warm, this is proportional to (V / E^5)^(1/4)."""
    return share * (1 - share) ** 0.25


def places_to_stop(energy, volume):
    """Shares of the energy in the hole at which both are equally warm: (top of the hill, rest); None if the box is too large."""
    # 1/T_H = 8 pi G M k/(hbar c^3); light: 1/T = (A V / light)^(1/4)
    per_mass = 1 / (bh.hawking_temperature(1.0))
    asked = (A_RAD * volume) ** 0.25 * energy**-0.25 / (per_mass * energy / C_LIGHT**2)
    if asked >= equal_warmth(0.8):
        return None
    f = lambda s: equal_warmth(s) - asked
    return brentq(f, 0.0, 0.8, xtol=1e-15), brentq(f, 0.8, 1.0, xtol=1e-15)


def share_where_hole_is_best():
    """Share above which the resting hole has more entropy than the same energy as light alone."""
    return brentq(lambda s: s + 8 / 3 * (1 - s) - 8 / 3 * (1 - s) ** 0.25, 0.8, 0.9999, xtol=1e-15)


def largest_box(mass):
    """Volume (m^3) of the largest closed box in which a hole of that mass rests."""
    return mass * C_LIGHT**2 / (4 * A_RAD * bh.hawking_temperature(mass) ** 4)


# ---- space with constant dark energy, lengths in units of L = (3 / Lambda)^(1/2), mass as G M / c^2 ------------------------------------------

GREATEST = 1 / np.sqrt(27)  # above this mass the two horizons are gone


def horizons(m):
    """(hole's, outer) horizon radii: 1 - 2m/r - r^2 = 0."""
    third = np.arccos(-m / GREATEST) / 3
    outer = 2 / np.sqrt(3) * np.cos(third)
    return 2 / np.sqrt(3) * np.cos(third - 2 * np.pi / 3) if m > 1e-3 else brentq(lambda r: r - 2 * m - r**3, 0, 3 * m, xtol=1e-18, rtol=1e-14), outer


def slope(r, m):
    """|surface gravity| of a horizon; its temperature is this over 2 pi."""
    return abs(m / r**2 - r)


def entropies(m):
    """Total entropy with the mass as (stone, hole), in units of that of empty space. The stone's own is left out: it is tiny beside a horizon's."""
    inner, outer = horizons(m)
    return outer**2, outer**2 + inner**2


# ---- heat that had no worth ------------------------------------------------------------------------------------------------------------

def worth_with_hole(mass, warmth, volume):
    """Share of the energy of light at that temperature that a perfect engine can turn into work if a hole takes the entropy."""
    energy = A_RAD * warmth**4 * volume
    given = 4 / 3 * energy / warmth
    s0 = bh.entropy(mass)
    # hole must end with entropy s0 + given; its growth without losing digits
    grown = mass * (given / s0) / (np.sqrt(1 + given / s0) + 1)
    return 1 - grown * C_LIGHT**2 / energy


def main():
    m0 = bh.crossover_mass()
    print("top of the hill today, kg", m0, "usable there / M c^2", usable(m0, T_CMB) / (m0 * C_LIGHT**2))
    print("a sun-mass hole: takes", net_intake(M_SUN, T_CMB), "W; T", bh.hawking_temperature(M_SUN))
    print("hole best above share", share_where_hole_is_best())
    v = largest_box(M_SUN)
    print("largest box, ly", (3 * v / (4 * np.pi)) ** (1 / 3) / LIGHT_YEAR)
    for m in (1e-6, 1e-3, 0.05, 0.15, GREATEST * 0.999999):
        a, b = horizons(m)
        print(m, a, b, "slopes", slope(a, m), slope(b, m), "stone, hole", entropies(m))
    print("worth", 1 - worth_with_hole(M_SUN, T_CMB, 1.0))


if __name__ == "__main__":
    main()
