"""Wave FD1 (core): where does the first difference come from, and what must still be taken as given?

Question (left open on the page about the birth of forms and in topic 0.26, R11 and R30). Every form of waves FB1 to KC1 lives on a difference that is there already. Was it
put in at the start, or can it open by itself? Asked in the order chosen with the author ("go on").

Physics in words, written before the calculation. While the universe was hot enough, matter was at rest already: single protons and neutrons were its rest state, and nothing could
be got out of it, though all the energy of the nuclei was there. As the surroundings cooled, the rest state moved, to iron in the end, and matter could not follow. So the difference
opened without anything put in. Guess: this gives the fuel of stars but not the smooth start of the gas, and the second is by far the larger.
Extremes: no cooling, or matter that always keeps up: no difference at all.

Field. Expansion as a source of the difference: Layzer (textbook knowledge), Frautschi 1982 (abstract), Rovelli 2019 (main text). That it is the smoothness of gravity that counts: Penrose; Patel and
Lineweaver 2017, Wald 2005 (abstracts). How much fuel is left when the expansion is made faster or slower: Sharpe, Barnes and Lewis 2023 (2302.03988, main text), who find that it hardly
constrains the expansion and that the trend is not steady. The field has not settled which of the two is 'the' low start. Freezing of a two-state thing is our wave MB1 (C_MOTION_STORE), the
colder dump as intake our wave PL1 (C_WHEN_PREMISES_HOLD). Gain if it only matches: both parts of the start in the balance of premise 1, with their sizes.

Results [AI derivation; checked in core/05_tests/physics/test_first_difference.py]
1. For a thing with the share x in its upper state and the store F = T D(x || rest), dF = -(S - S_rest) dT - (burnt). The first term is the intake of premise 1 when the dump cools. From
   F = 0, F = intake - burnt at all times: a difference opens from rest, with no energy brought in and none made. Only what was there and useless becomes usable.
2. It opens only if the inside lags. If it always keeps up nothing is left; if the surroundings are steady F only falls; if they are warmed again a frozen thing gives the intake back.
3. What can be used is capped by the energy frozen in, F -> gap x as T -> 0, but the disorder it can still make is F/T and grows without limit as the dump gets colder.
4. Matter of the universe (Saha balance, no rates): the rest state is single nucleons down to T = 0.26 MeV, then helium, and iron below 0.20 MeV; all this falls in the first minute. The mixture that was left (0.2436 helium by
   mass) holds 6.74 MeV a nucleon, 0.72 % of its mass, against iron. Given to a sky of 2.725 K this would make 2.9e10 k a nucleon, 2.5 times all that light and neutrinos hold now; at the time of the
   freezing, 0.07 MeV, it was 96 k. The fuel did not grow. The room for its waste grew 3e8 times.
5. Gathered into holes instead, matter would hold 4 pi G M m/(hbar c) a nucleon: 8.8e19 k at one solar mass. Any hole above about 6e20 kg, a hundredth of the Moon, beats all the fuel.
   Also in energy: falling to the last stable orbit frees 5.7 % of the mass (no spin). So the smooth start is the larger part of the first difference on both counts, and
   nothing in 1 to 4 gives it.
So what must be given is shorter by one entry: not fuel, but (a) a hot start that expands, (b) smooth, (c) with more matter than antimatter, and (d) the second law.

Where it fails: one two-state thing in 1 to 3; 4 compares rest states and does not compute how much fuel is left (that is the measured helium); the disorder of gravity is known for holes only, and what a
smooth gas has is not defined in general; dark matter left out of 5. How things would look in a universe made otherwise is not asked. Not UET-distinct.
"""

from __future__ import annotations

import importlib
from math import exp, log, log1p, pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ms = importlib.import_module("core.03_lanes.observation.uet_motion_store")

U = 931.494  # MeV
MASS = {"H": (1.00782503, 1), "He4": (4.00260325, 4), "C12": (12.0, 12), "Fe56": (55.9349363, 56)}  # atoms, u
M_N, SPLIT = 938.9, 1.293  # MeV
NUCLEI = {"He4": (4, 2, 28.2957), "C12": (12, 6, 92.1617), "Fe56": (56, 26, 492.2539)}  # nucleons, protons, binding in MeV; no spin
K_MEV = 8.617333e-11  # MeV per K
ETA = 6.1e-10  # nucleons for each photon of the sky today
SKY = 2.725  # K
G, HBAR, C, M_P, M_SUN = 6.6743e-11, 1.0545718e-34, 2.99792458e8, 1.67262e-27, 1.989e30


def disorder(x):
    return 0.0 if x <= 0.0 or x >= 1.0 else -x * log(x) - (1.0 - x) * log(1.0 - x)


def store(x, T, gap):
    return gap * x - T * disorder(x) + T * log1p(exp(-gap / T))


def change(path, pace, gap, x0=None, rtol=1e-10):
    """Follow the thing while the surroundings take the temperatures T = path(s), s from 0 to 1, and it relaxes by pace(T) per unit of s.

    Returns (share in the upper state, intake from the cooling dump, burnt)."""

    def rhs(s, y):
        T, slope = path(s), (path(min(s + 1e-6, 1.0)) - path(max(s - 1e-6, 0.0))) / (min(s + 1e-6, 1.0) - max(s - 1e-6, 0.0))
        x, rest = y[0], ms.x_eq(gap, T)
        flow = pace(T) * (rest - x)
        push = log(rest * (1.0 - x) / ((1.0 - rest) * x))
        return [flow, -(disorder(x) - disorder(rest)) * slope, T * flow * push]

    x0 = ms.x_eq(gap, path(0.0)) if x0 is None else x0
    out = solve_ivp(rhs, (0.0, 1.0), [x0, 0.0, 0.0], method="LSODA", rtol=rtol, atol=1e-13)
    return tuple(float(v) for v in out.y[:, -1])


def fuel(kind, rest="Fe56"):
    """Energy let go for each nucleon when matter of the kind becomes the rest kind, MeV."""
    return U * (MASS[kind][0] / MASS[kind][1] - MASS[rest][0] / MASS[rest][1])


def fuel_left(helium):
    return (1.0 - helium) * fuel("H") + helium * fuel("He4")


def log_share(T, kind, protons, eta=ETA):
    """Log of the share of nucleons in that nucleus at rest at T (MeV), given the share of single protons; Saha, weak balance included."""
    A, Z, binding = NUCLEI[kind]
    front = (A - 1) * (log(1.2020569) - 0.5 * log(pi)) + 0.5 * (3 * A - 5) * log(2.0) + 2.5 * log(A)
    single = A * log(protons) - (A - Z) * SPLIT / T
    return front + 1.5 * (A - 1) * log(T / M_N) + (A - 1) * log(eta) + single + binding / T


def at_rest(T, eta=ETA):
    """Shares of the nucleons at rest at T (MeV): single protons and neutrons, and the nuclei."""

    def shares(u):
        out = {k: exp(min(log_share(T, k, exp(u), eta), 50.0)) for k in NUCLEI}
        out["H"], out["n"] = exp(u), exp(u - SPLIT / T)
        return out

    u = brentq(lambda v: log(sum(shares(v).values())), -200.0, 0.0, xtol=1e-13)
    return shares(u)


def turns(kind, eta=ETA, low=0.05, high=1.0):
    """Temperature (MeV) at which half of the nucleons at rest are in that nucleus, coming from the hot side."""
    grid = np.geomspace(high, low, 400)
    held = lambda T: at_rest(T, eta)[kind] - 0.5
    for hot, cold in zip(grid, grid[1:]):
        if held(cold) > 0.0:
            return brentq(held, cold, hot, xtol=1e-12)
    return None


def disorder_now(eta=ETA):
    """Disorder of light and neutrinos for each nucleon, k: 7.04 for each photon."""
    light = 2.0 * pi**4 / (45.0 * 1.2020569)
    return light * (1.0 + (7.0 / 8.0) * 3.0 * 4.0 / 11.0) / eta


def disorder_of_burning(energy, sky=SKY):
    """Disorder made when that energy (MeV) ends in surroundings at sky (K), k."""
    return energy / (K_MEV * sky)


def disorder_in_hole(mass):
    """Disorder for each nucleon of a hole of that mass (kg), k."""
    return 4.0 * pi * G * mass * M_P / (HBAR * C)


def hole_that_beats(energy, sky=SKY):
    """Mass (kg) of the hole that holds, for each nucleon, what burning the energy makes."""
    return disorder_of_burning(energy, sky) / disorder_in_hole(1.0)


def freed_by_falling():
    """Share of the mass freed on the way to the last stable orbit of a hole without spin."""
    return 1.0 - sqrt(8.0 / 9.0)
