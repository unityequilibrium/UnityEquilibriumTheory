"""Wave NR1 (core): does everything that cools come to rest, or can a thing be too heavy to have a place to stop?

Question (left open by wave LL1, C_LIT_BY_ITS_OWN_LOSS, whose electrons were slower than light): a ball held by its own weight that loses heat shrinks. Is there always a size at which it can
lie cold and still?

Physics in words, written before the calculation. Cold matter stands because crowded particles push back, and squeezing makes them faster. But nothing goes faster than light: once they are close to it the
push grows with squeezing only as fast as the weight does. Then shrinking helps no more and the mass alone decides. So above some mass there is no cold rest: such a ball can never be a stone, it must go on
losing and shrinking. Not sure beforehand: whether stiffer stuff would save it. Extremes: no greatest speed, a rest for every mass; a light body, a stone.

Field. Greatest mass of a cold star: Chandrasekhar 1931, Landau 1932; of neutrons: Oppenheimer and Volkoff 1939; of any stuff in which sound is not faster than light: Rhoades and Ruffini 1974 (all known
from textbooks, not opened); 2.9 suns if the stuff is known up to twice the density of nuclei: Kalogera and Baym 1996 (astro-ph/9608059, abstract); at most about 25 % of the rest mass given:
Lattimer and Prakash 2010 (1012.3208, abstract); a neutron star of 2.08 +- 0.07 suns: Fonseca and others 2021 (2104.00880, abstract). The field has answered the question; we reproduce it. Gain if
it only matches: 'must use energy to stay' and 'can rest' become one line drawn by mass, joined to the balance of wave LL1.

Results [AI derivation; checked in core/05_tests/physics/test_no_place_to_rest.py]
1. The push of crowded particles grows with density as d^(5/3) while they are slow and d^(4/3) near light speed; the weight asks for M^(2/3) d^(4/3). Every mass has a rest in the first case, only masses below
   one value in the second: 1.46 suns for two nucleons an electron. Without a greatest speed there is no such mass (in Newton's gravity).
2. Below it a losing ball has a greatest heat and then goes cold, as in LL1. Just above it, up to 1.115 times the limit, it still passes a hottest state and cools a little, but finds no rest and heats again;
   heavier ones only get hotter. So the greatest heat does not grow without bound as the mass nears the limit from below (I had expected that): it is about 5e8 K there, and jumps to no bound above. A ball over
   the limit opens every fuel in turn, down to iron, which gives nothing. It stands only while it is hot, and as it is hot it loses: it must go on using energy.
3. For a cold thing the danger is not loss but intake: more mass makes it smaller, and at the limit the rest is gone.
4. Stiffer stuff does not save it. In Einstein's gravity the push has weight too. If sound is not faster than light, stuff that is at density d0 where nothing presses it rests up to 4.07 suns (2.7e17 kg/m3 / d0)^(1/2):
   2.9 at twice the density of nuclei. Neutrons that do not push each other: 0.71, which the measured 2.08 suns excludes, so neutrons do push.
5. There is a gap between rest and horizon. No such stuff rests with a surface below 1.41 horizon radii of its mass (any stuff at all: 9/8, Buchdahl). A clock on such a surface runs at most 1.85 times
   (3 times) slower than ours. On the way in beyond that nothing stands still by its own push.
6. What is given on the way to rest is at most a quarter of the rest mass. Gravity's 'no floor' in Newton's theory is not real: the store stays below M c^2 (C_OWN_GRAVITY_COUNTED).

Where it fails: no turning, no magnetism, one kind of stuff in each star. Result 2 above the limit is one zone; heavy stars throw off most of their mass and many so come below the limit, which is not here,
nor are the capture of electrons and the breaking of iron that start the real fall a little before the limit, nor the blast. That what falls ends behind a horizon is taken from Einstein's gravity, not
shown. 'Can rest' against 'must use energy' as the line between stone and star is an AI reading. Not UET-distinct.
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_lit_by_loss as ll  # noqa: E402
from uet_lit_by_loss import G, K_B, M_SUN, M_U  # noqa: E402

middle_pressure = lru_cache(None)(ll.middle_pressure)
C, HBAR, M_E, M_N = 2.99792458e8, 1.054571817e-34, 9.1093837e-31, 1.67492750e-27
NUCLEI = 2.7e17  # density of nuclei, kg/m3


# ---- the push of cold crowded particles ----------------------------------------------------------------------------------------------

def crowd(x, m):
    """Pressure and energy density (rest included) of cold particles of mass m with greatest momentum x m c."""
    p0 = m * C**2 / (HBAR / (m * C)) ** 3
    s = np.sqrt(1.0 + x * x)
    if x < 0.05:  # series: the closed form loses its digits
        push = x**5 / (15 * np.pi**2) * (1 - 5 * x**2 / 14 + 5 * x**4 / 24)
        motion = x**5 / (10 * np.pi**2) * (1 - 5 * x**2 / 28 + 5 * x**4 / 72)
        return p0 * push, p0 * (x**3 / (3 * np.pi**2) + motion)
    a = np.arcsinh(x)
    return p0 / (24 * np.pi**2) * (x * (2 * x * x - 3) * s + 3 * a), p0 / (8 * np.pi**2) * (x * (2 * x * x + 1) * s - a)


def fastest(density, per_electron):
    """x of the electrons at that mass density (kg/m3)."""
    return HBAR / (M_E * C) * (3 * np.pi**2 * density / (per_electron * M_U)) ** (1 / 3)


# ---- one zone in Newton's gravity: the middle of a ball --------------------------------------------------------------------------------

def greatest_mass(per_electron, index=3.0):
    """Suns that the electrons of a cold ball can hold up when all are near light speed."""
    push = HBAR * C / 4 * (3 * np.pi**2) ** (1 / 3) * (per_electron * M_U) ** (-4 / 3)
    return (push / (middle_pressure(index) * G)) ** 1.5 / M_SUN


def warmth(suns, density, weight, per_electron, index=3.0):
    """Temperature (K) that the middle needs besides the crowd's push; below zero the crowd alone is too strong."""
    asked = middle_pressure(index) * G * (suns * M_SUN) ** (2 / 3) * density ** (4 / 3)
    return weight * M_U / (K_B * density) * (asked - crowd(fastest(density, per_electron), M_E)[0])


def hottest(suns, weight, per_electron, index=3.0):
    """(K, density) of the first hottest state on the way down; None if it only gets hotter."""
    q = np.linspace(np.log(1e2), np.log(1e16), 4000)
    t = np.array([warmth(suns, d, weight, per_electron, index) for d in np.exp(q)])
    top = np.where((t[1:-1] > t[:-2]) & (t[1:-1] >= t[2:]))[0]
    if len(top) == 0:
        return None
    i = top[0] + 1
    r = minimize_scalar(lambda z: -warmth(suns, np.exp(z), weight, per_electron, index), bounds=(q[i - 1], q[i + 1]), method="bounded", options={"xatol": 1e-10})
    return -r.fun, float(np.exp(r.x))


def rest_density(suns, per_electron, index=3.0):
    """Density of the middle where the ball lies cold; None if there is none."""
    f = lambda q: warmth(suns, np.exp(q), 1.0, per_electron, index)
    lo, hi = np.log(1e-3), np.log(1e30)
    return float(np.exp(brentq(f, lo, hi, xtol=1e-12))) if f(lo) * f(hi) < 0 else None


def rest_density_no_top_speed(suns, per_electron, index=3.0):
    """The same if the push went on growing as d^(5/3): there is one for every mass."""
    push = (3 * np.pi**2) ** (2 / 3) * HBAR**2 / (5 * M_E) * (per_electron * M_U) ** (-5 / 3)
    return (middle_pressure(index) * G * (suns * M_SUN) ** (2 / 3) / push) ** 3


def given_by_shrinking(suns, density, weight, per_electron, index=3.0):
    """Heat (J/kg) the middle must lose for each unit of ln(density); above zero: losing is what shrinks it."""
    step = 1e-5
    t = [warmth(suns, density * np.exp(q), weight, per_electron, index) for q in (-step, 0.0, step)]
    return K_B / (weight * M_U) * (t[1] - 1.5 * (t[2] - t[0]) / (2 * step))


# ---- Einstein's gravity: cold balls of any stuff -----------------------------------------------------------------------------------------

def ball(p_mid, stuff):
    """Mass, radius and rest mass of its particles (G = c = 1) of a still ball. stuff(p) gives energy density and rest-mass density."""
    e0 = stuff(p_mid)[0]
    size = 1 / np.sqrt(4 * np.pi * (e0 + 3 * p_mid))
    r0 = 1e-5 * size

    def f(r, y):
        p = p_mid * np.exp(-y[0])
        e, n = stuff(p)
        fall = (e + p) * (y[1] + 4 * np.pi * r**3 * p) / (r * (r - 2 * y[1]))
        sh = 4 * np.pi * r * r
        return [fall / p, sh * e, sh * n / np.sqrt(1 - 2 * y[1] / r)]

    edge = lambda r, y: y[0] - 32.0
    edge.terminal = True
    n0 = stuff(p_mid)[1]
    v = 4 / 3 * np.pi * r0**3
    s = solve_ivp(f, (r0, 1e4 * size), [0.0, v * e0, v * n0], events=edge, rtol=1e-9, atol=[1e-11, 1e-16 * size, 1e-16 * size], method="LSODA")
    return s.y[1, -1], s.t[-1], s.y[2, -1]


def stiffest(p, d0=1.0):
    """Sound as fast as light; density d0 at the surface."""
    return d0 + p, d0 * np.sqrt(1 + 2 * p / d0)


def even(p, d0=1.0):
    """Stuff whose density never changes (sound faster than light: a bound, not real)."""
    return d0, d0


def neutrons():
    """Neutrons that do not push each other, in units of their own m^4 c^5 / hbar^3."""
    x = np.concatenate([np.geomspace(1e-7, 0.05, 1500, endpoint=False), np.geomspace(0.05, 60, 3000)])
    p0 = M_N * C**2 / (HBAR / (M_N * C)) ** 3
    pe = np.array([crowd(q, M_N) for q in x]) / p0
    lp, le, ln = np.log(pe[:, 0]), np.log(pe[:, 1]), np.log(x**3 / (3 * np.pi**2))
    return lambda p: (np.exp(np.interp(np.log(p), lp, le)), np.exp(np.interp(np.log(p), lp, ln)))


def heaviest(stuff, lo, hi):
    """Greatest mass over all middle pressures: (p, mass, radius, rest mass)."""
    r = minimize_scalar(lambda q: -ball(np.exp(q), stuff)[0], bounds=(np.log(lo), np.log(hi)), method="bounded", options={"xatol": 1e-6})
    p = float(np.exp(r.x))
    return (p, *ball(p, stuff))


def suns_and_km(mass, radius, density):
    """From units with G = c = 1 and energy density `density` (kg/m3) equal to 1."""
    unit = C / np.sqrt(G * density)
    return mass * unit * C**2 / G / M_SUN, radius * unit / 1e3


def slower(mass, radius):
    """How many times slower a clock on the surface runs than one far away."""
    return 1 / np.sqrt(1 - 2 * mass / radius)
