"""Wave HP1 (topic 0.26, page R25): how much place does a body hold, and where does it go when the body sends energy away?

Question (author, 2026-12-24): Einstein lets the missing mass become energy; what goes for the body is place. And (same day, correcting the
first page): energy only changes, and those who come later still use it. Does the place go out of the universe, or to someone?

Physics first. Space with a constant dark energy pushes everything apart; a body pulls. Inside an edge the pull wins and what is let go at rest
comes to the body; outside it is carried off. What lies inside is the place the body holds, by all its energy, burnable or not. Energy that
leaves takes its hold with it, and whoever takes the energy up gets the hold.

Field: zero-gravity radius (Chernin and others; mean density inside it 2 rho_L, Bisnovatyi-Kogan and Chernin 2012, 1206.1433), largest
turnaround radius (Pavlidou and Tomaras 2013, 1310.1920), horizon heat (Gibbons and Hawking 1977); its place in our records:
core/03_lanes/persistence/uet_free_fall_freedom.py; light around a source: uet_burn_gravity.py. Mapping 'place that goes' = held volume: AI,
read back to the author. Gain if it only matches: one number of energy gives mass, place and horizon in one language.

Units G = c = 1, dark energy density rho_L, H^2 = 8 pi rho_L/3.

Results [AI derivation; checked in core/05_tests/physics/test_held_place.py]
1. A lone body of energy M holds V = M/(2 rho_L): every joule the same volume (0.95 cubic km with the Planck 2018 dark energy).
2. Let go at rest between the new edge and the old one, a thing that would have come back is carried off once the light has passed.
3. Passing on, for energy E sent at a = 1 and taken up when space has grown a times: the sender loses E/(2 rho_L); the light on its way holds
   2 E/(2 rho_L a); the receiver gains E/(2 rho_L a). Taken up soon, the place changes hands; late, or never, it fades with the light.
4. Summed over the universe, with phi = (rho_m + 2 rho_r)/(2 rho_L): a''/a = H^2 (1 - phi). Space speeds up by the share nobody holds.
5. Energy E lost through the cosmic horizon by a body small beside it raises the horizon's area by 8 pi E/H, worth E/T of entropy, T = H/2 pi.

Where it fails: no constant dark energy, no edge. 1 and 2 are for a lone body; near other bodies the larger holds the smaller. The edge is for
things let go at rest. Sizes far too small to measure (the Sun: 0.07 % in ten billion years). 4 is the Friedmann equation in other words.
Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq


def rate(rho):
    """Final expansion rate H for dark energy density rho."""
    return np.sqrt(8 * np.pi * rho / 3)


def held_volume(M, rho):
    return M / (2 * rho)


def edge(M, rho):
    """Radius where the pull of M and the push of space are equal."""
    return (3 * held_volume(M, rho) / (4 * np.pi)) ** (1 / 3)


def radial_pull(r, M, rho):
    """d^2 r/d tau^2 of a thing that moves along a radius (exact in Schwarzschild-de Sitter)."""
    return -M / r ** 2 + rate(rho) ** 2 * r


def passed_on(E, rho, a_taken):
    """(lost by the sender, held by the light just before it is taken up, gained by the receiver) in volume."""
    v = E / (2 * rho)
    return v, 2 * v / a_taken, v / a_taken


def held_share(rho_m, rho_r, rho):
    return (rho_m + 2 * rho_r) / (2 * rho)


def speeding_up(rho_m, rho_r, rho):
    """a''/a."""
    return rate(rho) ** 2 * (1 - held_share(rho_m, rho_r, rho))


def cosmic_horizon(M, rho):
    """Radius of the cosmic horizon with a body M inside, in units 1/H, as 1 - x, x solved for directly."""
    m = M * rate(rho)
    return 1 - brentq(lambda x: (1 - x) * (2 * x - x * x) - 2 * m, 0, 0.42, xtol=1e-300, rtol=1e-15)
