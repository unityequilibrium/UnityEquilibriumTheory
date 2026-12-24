"""Wave RT1 (topic 0.26, page R24): can a lone body still get back to a place it sees?

Question (author, 2026-12-24: what goes is the region we cannot return to, meaning the real place in the universe, and it is tied to what can
be observed). What fixes whether a body that nothing feeds can still get home, once space expands?

Physics first. What the body sends out takes mass away and pushes it; the push is never more than the energy sent. So all the turning,
stopping and coming back it can still do is fixed by what it can still burn. In space that expands at a constant rate, motion against the
background dies out by itself, so stopping is free, but home drifts off and its light reddens with the distance.

Field (it has the pieces): rocket equation (Ackeret 1946); least fuel in curved spacetime, burn - fall freely - burn (Henriques and Natario
2011, arXiv 1105.5235, first and sixth to seventh parts read); farthest reach with unlimited fuel (Heyl 2005, astro-ph/0509268; Ord 2021,
2104.01191); an exact radiating, accelerating body with Lambda (Podolsky 2008, 0806.2966). The short forms below were not found in what was
read; the search is not complete. Gain if it only matches: two numbers, F/M0 and z, answer it without a trajectory.

Units c = H = 1. M rest energy now, M0 what cannot be burnt, F = M - M0 what can (an upper bound on usable energy).

Results [AI derivation; checked in core/05_tests/physics/test_still_returnable.py]
1. The law D p/d tau = -k (k what is sent out) is not a separate premise: Einstein's equation with Lambda, for the metric of a body of mass
   m(u) accelerating at alpha(u), demands light that carries off energy -dm/du and momentum alpha m.
2. Hence integral of |acceleration| <= ln(M/M0), reached when all is light and all goes one way.
3. From rest, constant expansion: farthest place still reachable, as a distance now, is tanh(y/2), y the rapidity to be had.
     alone, light only                y = ln(M/M0)           q = F/(F + 2 M0)
     pushing on a partner far heavier cosh y = 1 + F/M0      sqrt(q)
     any partner mu that starts alongside lies between; light itself reaches 1, the event horizon.
4. Burning all at once is best: V = x + tanh((y + Y)/2)/a, Y the rapidity still to be had, never grows, since tanh y <= tanh(y + Y).
5. Home at distance d is seen with redshift z = d. So a lone body can still return if and only if z < q, with a huge partner if z < sqrt(q).
   Between that and z = 1 it still can send a message; beyond, it only sees old light.
6. Waiting loses it too: at rest at distance d the time left is ln(reach/d).

Where it fails. One body with nothing coming in: energy from others widens the reach again, up to the horizon (author, 2026-12-24: energy is
passed on). Home means something that floats with space, not an absolute place, and not the old time. The present universe still has
matter, so 3 and 5 are its late limit (use `reach_in`). Near a black hole a detour through the depth is cheaper; not done. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


def budget(F, M0):
    """Rapidity a lone body can still gather, sending out light only."""
    return np.log1p(np.asarray(F, float) / M0)


def energy_to_stop(M0, mu, y):
    """Energy needed to change the rapidity of M0 by y with a partner mu that starts alongside (mu = 0: light only)."""
    k = M0 * (np.cosh(y) - 1)
    p = M0 * np.sinh(y)
    return k + p * p / (np.sqrt(mu * mu + p * p) + mu) if y != 0 else 0.0


def rapidity_with(F, M0, mu):
    """Rapidity to be had from F with a partner mu."""
    return brentq(lambda y: energy_to_stop(M0, mu, y) - F, 0.0, 2 * np.log1p(F / M0) + 2 * np.sqrt(2 * F / M0) + 1e-9, xtol=1e-14)


def reach(y):
    """Farthest comoving distance from rest with rapidity y at a = 1, constant expansion."""
    return np.tanh(np.asarray(y, float) / 2)


def share(F, M0):
    """q = F/(F + 2 M0): reach of a lone body; its root is the reach with a huge partner."""
    return F / (F + 2 * M0)


def reach_in(y, expansion):
    """The same for any expansion(a) = H(a)/H(now) (comoving distance, units c/H now)."""
    s = np.sinh(y)
    return quad(lambda b: s * b / (expansion(1 / b) * np.sqrt(1 + (s * b) ** 2)), 0, 1, epsabs=0, epsrel=1e-10, limit=400)[0]


def still_returnable(z, F, M0, partner=0.0):
    """Can the body still get back to what it sees at redshift z (constant expansion, from rest)?"""
    y = budget(F, M0) if partner == 0 else rapidity_with(F, M0, partner)
    return bool(z < reach(y))


def time_left(d, F, M0):
    """Time until home at distance d is out of reach of a lone body that burns nothing (units 1/H)."""
    return np.log(share(F, M0) / d)
