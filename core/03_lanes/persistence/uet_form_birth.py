"""Wave FB1 (core): how does a form that must burn come to be?

Question (author, 2026-12-26: "how does form arise"). The six premises start from things that already have a form and say how long they last.
HB1 (C_HOUSE_BIRTH) has one birth, rolls in heated water, in a three-mode model that was never joined to the premises. Can a thing under
premise 2 (it burns at least p > 0) begin from nothing, and what does it need?

Physics in words, written before the calculation. A form catches usable energy from a difference through itself: a roll must already turn to
carry warm water up. With no form nothing is caught. If the burn fades with the form, a ripple may catch faster than it burns and grow. If the
burn has a floor, a very small one burns more than it catches and dies. Guess: the second kind never begins by itself; something that
exists already must lift it over a least size. Extremes: no difference, no birth; no burn, a crystal, which is another kind (premise 2).

Field. Rayleigh 1916: rolls begin at Ra_c = 27 pi^4/4 between free walls (through Alboussiere and Ricard, 1607.02193, abstract). At that point the
work of buoyancy equals the viscous burn (Chandrasekhar 1961, textbook), and below it the energy method shows that no disturbance of any size
survives (Joseph 1965, textbook). Births with and without a push are super- and subcritical bifurcations; dissipative structures
are Prigogine's. In chemistry, networks that food can keep but not start need a seed, and a lower tier can give it (Peng, Linderoth and Baum
2022, PMC9491600): the nearest to results 1 and 6. No general rule says which form wins or that the most-burning one does (R13). All parts are known.
Gain if it only matches: birth, lasting and end in the one balance of premise 1.

Results [AI derivation; checked in core/05_tests/physics/test_form_birth.py]
1. Under premises 1 and 2, let a thing catch c(F) with c(0) = 0 and burn at least p > 0. Then for small F it always runs down: it cannot begin from
   nothing, however large the difference. It lives only from a least size F_min on, where c(F) = P(F). What lifts it there must be something else.
2. If the burn fades with the form, P = b F, and c = g F^a near zero: a = 1 gives a threshold, g > b; a > 1 always needs a push; a < 1 begins by itself at any
   difference. So a birth from nothing with a threshold needs a catch in proportion to the form: a loop.
3. Real case, the full equations of a layer heated from below (Boussinesq, free walls), not a model of them. The energy of the motion obeys premise 1:
   dK/dt = (work of buoyancy) - (burn by friction). The best form catches sqrt(Ra/Ra_c) times what it burns, in the measure of the energy method;
   below 1 every form of any size dies, above 1 a ripple grows by itself.
4. The size of the form comes from the same balance: small rolls burn too fast, wide ones catch too slowly; the best has a width sqrt 2 times the depth.
5. A form may live where it could not have begun: with catch per store g + h F - q F^2 it begins by itself for b < g and lives for b < g + h^2/(4q).
   In between it needs a push of a definite size, and once it is gone it does not come back by itself.
6. So must-burn things come in an order: first forms whose burn fades with them, out of a bare difference; then those with a floor, lifted by
   something that is there already. A world with only the second kind and nothing to lift them stays empty.

Where it fails: one form in a mean-field picture; chance may lift a small thing over F_min, rarer the larger F_min is in k T. 'c(0) = 0' says that only the form catches;
a store filled from outside, as a clump under gravity, is the lifting of result 1. Which form wins, and why there was a difference at the start (R11), is
not answered. The measure of result 3 weighs heat by Ra and is not usable energy; the balance of K is. Result 6 is an AI reading; not checked against history.
Not UET-distinct.
"""

from __future__ import annotations

from math import pi, sqrt

import numpy as np
from scipy.optimize import brentq

RA_C = 27.0 * pi**4 / 4.0


# ---- one form, one store ----------------------------------------------------------------------------------------------------------

def run(rate, f0, span, n=4000):
    """Store after a time span under dF/dt = rate(F); it stays at zero once it is empty (Runge-Kutta of order 4)."""
    f, h = float(f0), span / n
    for _ in range(n):
        k1 = rate(f)
        k2 = rate(max(f + 0.5 * h * k1, 0.0))
        k3 = rate(max(f + 0.5 * h * k2, 0.0))
        k4 = rate(max(f + h * k3, 0.0))
        f += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
        if f <= 0.0:
            return 0.0
    return f


def catch(f, gain, full, order=1.0):
    """What a form of store f catches: gain * f^order when small, never more than gain * full^order."""
    x = f**order
    return gain * x / (1.0 + x / full**order)


def with_floor(gain, full, floor, fade):
    """dF/dt of a thing that burns a floor and a part in proportion to itself."""
    return lambda f: catch(f, gain, full) - floor - fade * f


def least_size(gain, full, floor, fade):
    """(least size that lives, size it settles at) of the thing with a floor; None when it lives nowhere."""
    # (gain f)/(1 + f/full) = floor + fade f, a quadratic in f
    a, b, c = fade / full, fade + floor / full - gain, floor
    d = b * b - 4 * a * c
    if d < 0.0 or b >= 0.0:
        return None
    return (-b - sqrt(d)) / (2 * a), (-b + sqrt(d)) / (2 * a)


def helped(gain, helped_gain, quench, fade):
    """dF/dt when what is caught per store is gain + helped_gain F - quench F^2 and the burn is fade F."""
    return lambda f: f * (gain + helped_gain * f - quench * f * f - fade)


def push_needed(gain, helped_gain, quench, fade):
    """Least push: 0 if it begins by itself, None if it lives nowhere."""
    if fade < gain:
        return 0.0
    d = helped_gain**2 - 4 * quench * (fade - gain)
    return None if d < 0.0 else (helped_gain - sqrt(d)) / (2 * quench)


# ---- a layer heated from below, full equations ------------------------------------------------------------------------------------

def best_ratio(ra, k, n=1):
    """Most a roll of wavenumber k (n storeys) can catch for each unit it burns, in the measure |u|^2/Pr + Ra theta^2."""
    q2 = k * k + (n * pi) ** 2
    return sqrt(ra) * k / q2**1.5


def growth(ra, k, pr, n=1):
    """Growth rate of a small roll, from the two linear equations of motion and heat."""
    q2 = k * k + (n * pi) ** 2
    return float(np.linalg.eigvals([[-pr * q2, pr * ra * k / q2], [k, -q2]]).real.max())


def threshold(pr=1.0):
    """(Ra, k) at which some roll first neither grows nor fades, found from the growth rate alone."""
    ks = np.linspace(1.0, 4.0, 3001)
    at = [brentq(lambda ra, k=k: growth(ra, k, pr), 100.0, 5000.0) for k in ks[::50]]
    k0 = ks[::50][int(np.argmin(at))]
    fine = np.linspace(k0 - 0.06, k0 + 0.06, 241)
    at = [brentq(lambda ra, k=k: growth(ra, k, pr), 100.0, 5000.0, xtol=1e-10) for k in fine]
    i = int(np.argmin(at))
    return at[i], float(fine[i])


class Layer:
    """Rolls between free walls, all heights of motion: psi = sum a sin(m k x) sin(n pi z), theta = sum c cos(m k x) sin(n pi z)."""

    def __init__(self, ra, pr=1.0, k=pi / sqrt(2.0), modes=6):
        self.ra, self.pr, self.k = ra, pr, k
        m = np.arange(0, modes + 1) * k
        n = np.arange(1, modes + 1) * pi
        nx, nz = 3 * modes + 3, 3 * modes + 3
        x = (np.arange(nx) + 0.5) * (pi / k) / nx
        z = (np.arange(nz) + 0.5) / nz
        self.sx, self.cx = np.sin(np.outer(x, m)), np.cos(np.outer(x, m))
        self.sz, self.cz = np.sin(np.outer(z, n)), np.cos(np.outer(z, n))
        self.m, self.n = m[:, None], n[None, :]
        self.q2 = self.m**2 + self.n**2
        self.wx = np.where(np.arange(modes + 1) == 0, 1.0, 2.0)[:, None] / nx
        self.wz = 2.0 / nz

    def fields(self, a, c):
        """(u, w, theta, vorticity and the slopes needed) on the grid; w = d psi/dx, u = -d psi/dz."""
        ev = lambda fx, coef, fz: fx @ coef @ fz.T
        w, u = ev(self.cx, a * self.m, self.sz), -ev(self.sx, a * self.n, self.cz)
        om = -a * self.q2
        return (u, w, ev(self.cx, c, self.sz), ev(self.sx, om, self.sz), ev(self.cx, om * self.m, self.sz), ev(self.sx, om * self.n, self.cz),
                -ev(self.sx, c * self.m, self.sz), ev(self.cx, c * self.n, self.cz))

    def rate(self, a, c):
        u, w, _, _, ox, oz, tx, tz = self.fields(a, c)
        back = lambda fx, g: self.wx * (fx.T @ g @ self.sz) * self.wz
        om = -a * self.q2
        dom = -back(self.sx, u * ox + w * oz) - self.pr * self.q2 * om - self.pr * self.ra * self.m * c
        dc = -back(self.cx, u * tx + w * tz) + a * self.m - self.q2 * c
        da = -dom / self.q2
        da[0] = 0.0
        return da, dc

    def go(self, a, c, span, h=2e-4):
        for _ in range(int(round(span / h))):
            k1 = self.rate(a, c)
            k2 = self.rate(a + h / 2 * k1[0], c + h / 2 * k1[1])
            k3 = self.rate(a + h / 2 * k2[0], c + h / 2 * k2[1])
            k4 = self.rate(a + h * k3[0], c + h * k3[1])
            a = a + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            c = c + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        return a, c

    def ledger(self, a, c):
        """Means over the layer: energy of motion, work of buoyancy, burn by friction, heat spread theta^2/2, its feeding and its fading."""
        u, w, th, om, _, _, tx, tz = self.fields(a, c)
        return dict(motion=0.5 * np.mean(u * u + w * w), work=self.pr * self.ra * np.mean(w * th), burn=self.pr * np.mean(om * om),
                    spread=0.5 * np.mean(th * th), fed=np.mean(w * th), faded=np.mean(tx * tx + tz * tz))

    def ratio(self, a, c):
        """Caught over burnt in the measure |u|^2/Pr + Ra theta^2."""
        g = self.ledger(a, c)
        return 2 * self.ra * g["fed"] / (g["burn"] / self.pr + self.ra * g["faded"])

    def size(self, a, c):
        g = self.ledger(a, c)
        return g["motion"] / self.pr + self.ra * g["spread"]
