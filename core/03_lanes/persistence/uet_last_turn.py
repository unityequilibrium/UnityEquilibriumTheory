"""Wave LM1 (core): when does 'very hard to turn back' become 'cannot be turned back from our side'?

Question (left open by wave WB1, C_BACK_NEEDS_ALL_IT_TOUCHED: no gravity, no horizon; author: the region we cannot return to is a real position
in the universe, and the Earth would have to come back too, 2026-12-24). Used energy comes back only if everything it touched is turned round.
What if a part of that has gone into a black hole, or has been carried off by space?

Physics in words, written before the calculation. Light that has left can only be turned by a mirror that already stands in its way; nobody
can run after it. In space that expands ever faster there should be a last place for that mirror. Beyond it the way back is not hard, it is
shut. A mirror does not undo the growth of space either, so what returns should be redder and carry less. Guess for the last moment: some ten
billion years. Not sure beforehand: whether the shut door is the work of the expansion as such or of dark energy.
Extremes: no dark energy, no last mirror; a thing right at a hole, half or more of its light is gone at once.

Field. Answered in its main point. Bousso and Susskind 2011 (1105.3796, passages read): what has left our view at a finite time can still be sent
back by mirrors as long as it is inside our causal diamond; what crosses the outer horizon cannot, and this is what makes the loss real; for a
hole they expect the return in its radiation. Zurek 2022 (passage read): escaped photons are gone for good, by causality. Danielson,
Satishchandran and Wald 2023 (2301.00026, passages read): a horizon takes a record even of a charge or mass that is only held in two places.
Light cone near a hole: Synge 1966 [recall]. In our records: light passes the edge ln2/H after it leaves, in space with dark energy only
(C_L3_EVAPORATION_RECORD), used here as the limit. Gain if it only matches: premise 1 gets the place where its fall is final, and it gets dates.

Results [AI derivation; checked in core/05_tests/physics/test_last_turn.py]
1. What is out of reach is a definite amount. Split all that was touched into ours (A) and beyond (L):
       F_all = F_A + F_L + T I(A:L).
   By anything done on our side the thing can hold at most F_A + W, W the work brought in from elsewhere. So F_L + T I(A:L) is gone for
   us while nothing is gone from the whole. If a share h of the pushed energy is beyond, turning all of ours round brings back (1 - h)^2
   and the best that can be done with it is 1 - h (linear model, for a door much thinner than what passes it).
2. The last mirror. Light that leaves at conformal time e and is turned at m is home at 2 m - e. It gets home only if
       m < (e + end)/2,   end = conformal time of the endless future.
   So the last turn is half way through all the conformal time that is left. With dark energy only it is ln2/H after leaving.
   For light leaving now (Planck 2018): 11.9 billion years from now, at a place 8.3 billion light years away now. Light that left this
   place (floating with space) more than 10.3 billion years ago is already past turning. The first light of the Sun is not; it has 7.0
   billion years left.
3. A mirror does not turn the growth of space. Of the energy sent, a(leaving)/a(home) is home again: 93 % if turned after half a billion years,
   half after 4.6 and nothing at the last turn. To have it all, the expansion must be turned round too.
4. Dark energy shuts the door, not expansion as such. Without it there is no last mirror; only the share in 3 falls, slowly.
5. At a hole. Of light sent out evenly by a thing held at r (in units of its gravitational radius G M/c^2) the share that falls in is 1/2 at
   3, 15 % at 6, 5.7 % at 10, and about 27/(4 r^2) far away. Whether a hole gives it back later is open in the field; not needed for 2.

What it says for the core: 'used up' has two depths. Not yet past the last mirror: out of reach by care and number (WB1). Past it: out of reach
for good from our side, though still there for whoever is on the other side. The place of no return moves outward from every place at every moment.
Where it fails: 2 holds for ever only if dark energy stays constant for ever; if it fades the door may open again. This is not where the direction
of time comes from: the same laws allow a shrinking space with the door the other way, so the growth is part of the start that is taken as
given. Light only, free path (dust and gas on the way absorb some, and what they absorb stays ours longer). A bound group of
galaxies does not expand, so 3 applies to what leaves it. 1 is for parts that touch loosely. Not UET-distinct.
"""

from __future__ import annotations

from math import acos, asin, cos, inf, log, pi, sqrt

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

GYR_KM_S_MPC = 977.792221  # 1/(km/s/Mpc) in Gyr


# ---- 1. what is beyond ------------------------------------------------------------------------------------------------------------

def usable(rho, energies, temp):
    """T D(rho || Gibbs state of a diagonal Hamiltonian)."""
    e = np.asarray(energies, float)
    p = np.linalg.eigvalsh(rho)
    p = p[p > 1e-15]
    log_z = np.log(np.sum(np.exp(-e / temp)))
    return float(temp * (np.sum(p * np.log(p)) + np.sum(np.diag(rho).real * e) / temp + log_z))


def disorder(rho):
    p = np.linalg.eigvalsh(rho)
    p = p[p > 1e-15]
    return float(-np.sum(p * np.log(p)))


def keep_first(rho, d1, d2):
    return np.einsum("ikjk->ij", rho.reshape(d1, d2, d1, d2))


def keep_second(rho, d1, d2):
    return np.einsum("kikj->ij", rho.reshape(d1, d2, d1, d2))


def split(rho, e_ours, e_beyond, temp):
    """F of all, F of ours, F of what is beyond, T I between them."""
    d1, d2 = len(e_ours), len(e_beyond)
    a, b = keep_first(rho, d1, d2), keep_second(rho, d1, d2)
    e = np.add.outer(np.asarray(e_ours, float), np.asarray(e_beyond, float)).ravel()
    tie = temp * (disorder(a) + disorder(b) - disorder(rho))
    return usable(rho, e, temp), usable(a, e_ours, temp), usable(b, e_beyond, temp), tie


class Line:
    """A thing at the end of a long line; what it gives off runs outward and passes a door at site `door`."""

    def __init__(self, sites=600, touch=0.35, door=100):
        self.sites, self.door = sites, door
        h = np.diag(np.ones(sites - 1), 1)
        h[0, 1] = touch
        self._e, self._v = np.linalg.eigh(h + h.T)

    def move(self, m, t):
        return self._v @ (np.exp(-1j * self._e * t) * (self._v.T @ m))

    def back(self, t):
        """Share beyond the door at t; share home at 2t when all on our side is turned; the most our side can bring together."""
        m = np.zeros(self.sites, complex)
        m[0] = 1.0
        m = self.move(m, t)
        beyond = float(np.sum(np.abs(m[self.door:]) ** 2))
        turned = m.copy()
        # on this line (energies symmetric about zero) motion is turned by m -> conj(m), as in wave WB1
        turned[: self.door] = m[: self.door].conj()
        home = float(abs(self.move(turned, t)[0]) ** 2)
        return beyond, home, float(np.sum(np.abs(m[: self.door]) ** 2))


# ---- 2 to 4. the last mirror ------------------------------------------------------------------------------------------------------

class Space:
    """Flat expanding space; times in Gyr, a = 1 now. Default Planck 2018 (H0 67.4, matter 0.315, light 9.1e-5) [recall]."""

    def __init__(self, h0=67.4, matter=0.315, light=9.1e-5, dark=None):
        self.h0 = h0 / GYR_KM_S_MPC
        self.matter, self.light = matter, light
        self.dark = 1.0 - matter - light if dark is None else dark

    def rate(self, a):
        return self.h0 * sqrt(self.matter / a**3 + self.light / a**4 + self.dark)

    def age(self, a):
        """Time since the beginning at size a."""
        return quad(lambda x: 1.0 / (x * self.rate(x)) if x > 0 else 0.0, 0.0, a, epsrel=1e-11, limit=400)[0]

    def reach(self, a1, a2):
        """How far light gets between sizes a1 and a2, as a distance now (billion light years) = conformal time."""
        if a2 == inf:
            if self.dark <= 0.0:
                return inf
            # x = 1/a
            return quad(lambda x: 1.0 / self.rate(1.0 / x) if x > 0 else 1.0 / (self.h0 * sqrt(self.dark)), 0.0, 1.0 / a1, epsrel=1e-11, limit=400)[0]
        return quad(lambda x: 1.0 / (x * x * self.rate(x)) if x > 0 else 0.0, a1, a2, epsrel=1e-11, limit=400)[0]

    def last_turn(self, a_leave):
        """Size of space at the last mirror for light that leaves at a_leave; inf if there is none."""
        whole = self.reach(a_leave, inf)
        if whole == inf:
            return inf
        return brentq(lambda a: self.reach(a, inf) - whole / 2.0, a_leave, 1e4 * max(a_leave, 1.0), xtol=1e-13, rtol=1e-13)

    def home(self, a_leave, a_turn):
        """Size of space when light turned at a_turn is home; inf if never."""
        d = self.reach(a_leave, a_turn)
        if self.dark > 0.0 and self.reach(a_turn, inf) <= d:
            return inf
        hi = 2.0 * a_turn
        while self.reach(a_turn, hi) < d:
            hi *= 2.0
        return brentq(lambda a: self.reach(a_turn, a) - d, a_turn, hi, xtol=1e-13, rtol=1e-13)

    def share_home(self, a_leave, a_turn):
        """Share of the energy sent that is home again after a mirror at rest in space."""
        a = self.home(a_leave, a_turn)
        return 0.0 if a == inf else a_leave / a

    def size_after(self, gyr, a=1.0):
        """Size of space gyr after (before, if negative) size a."""
        t = self.age(a) + gyr
        return brentq(lambda x: self.age(x) - t, 1e-6, 1e4, xtol=1e-13, rtol=1e-13)

    def oldest_still_turnable(self):
        """Size of space when the light left that reaches its last mirror now."""
        left = self.reach(1.0, inf)
        return brentq(lambda a: self.reach(a, 1.0) - left, 1e-6, 1.0, xtol=1e-13)


# ---- 5. at a hole -----------------------------------------------------------------------------------------------------------------

def share_into_hole(r):
    """Share of evenly sent light that falls in, sender held at r (units G M/c^2), r > 2."""
    s = min(1.0, 3.0 * sqrt(3.0) / r * sqrt(1.0 - 2.0 / r))
    c = cos(asin(s))
    return (1.0 - c) / 2.0 if r >= 3.0 else (1.0 + c) / 2.0


if __name__ == "__main__":
    s = Space()
    now = s.age(1.0)
    print("age", now, "whole reach left", s.reach(1.0, inf), "reach so far", s.reach(0.0, 1.0))
    a = s.last_turn(1.0)
    print("last turn: size", a, "Gyr from now", s.age(a) - now, "distance now", s.reach(1.0, a), "proper then", a * s.reach(1.0, a))
    o = s.oldest_still_turnable()
    print("oldest: Gyr ago", now - s.age(o), "z", 1 / o - 1)
    for t in (0.1, 0.5, 1, 2, 3, 5, 8, 10):
        at = s.size_after(t)
        print("turned after", t, "share", s.share_home(1.0, at), "home after", s.age(s.home(1.0, at)) - now)
    half = brentq(lambda t: s.share_home(1.0, s.size_after(t)) - 0.5, 0.5, 9.0)
    print("half share at", half)
    sun = s.size_after(-4.57)
    print("first sunlight: last turn, Gyr from now", s.age(s.last_turn(sun)) - now)
    d = Space(matter=1e-9, light=0.0)
    print("dark only", (d.age(d.last_turn(1.0)) - d.age(1.0)) * d.h0, log(2.0))
    m = Space(matter=1.0, light=0.0, dark=0.0)
    print("matter only", m.last_turn(1.0), [m.share_home(1.0, m.size_after(t)) for t in (1, 10, 100)])
    for r in (2.5, 3, 4, 6, 10, 100, 1000):
        print("hole", r, share_into_hole(r), 6.75 / r**2)
    l = Line()
    for t in (20, 40, 50, 55, 60, 70, 90, 120, 160):
        b, h, best = l.back(t)
        print("line", t, round(b, 4), round(h, 4), round((1 - b) ** 2, 4), round(best, 4))
