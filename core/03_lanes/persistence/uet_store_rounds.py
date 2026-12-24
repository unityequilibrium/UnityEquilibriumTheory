"""Wave SR1 (core, statement 3 of core/UET_THEORY.md): how many rounds of its own store does a system live?

Question (author, chat 2026-12-21: 'burns much, lives short' means relative to the system's own store; author 2025: everything decays,
so why are we not dead yet). Measure a life in rounds: the energy burnt over the life divided by the store. What do the rounds have to
obey, when does burning wear a fed system out, and when does it not?

Physics first. A torch battery used once burns its store once: one round, fast or slow. A fed system can go on after the first round, and
every round after it is paid by intake. Burning shortens such a life only if each round leaves damage that is not repaired. A candle flame
is rebuilt from new gas every moment and has nothing that could carry damage: it lasts as long as the wax. A body, an engine or a
rechargeable cell keeps its parts from round to round, and the parts remember.

Setting. Store F, burn P, pace u = P/F (rounds per unit time), hits from outside at rate h0, wear a = damage per round as a share of the
damage that kills, repair r = share of that damage mended per unit time.

Results [AI derivation; checked in core/05_tests/physics/test_store_rounds.py]
R1. Account of a life. rounds N = (energy burnt)/F0 = 1 - F_end/F0 + G/F0, G the net intake over the life. Emptied without intake: N = 1
    whatever the pace. Rounds beyond the first are intake, nothing else.
R2. A fed system that wears and is hit: T = 1/(h0 + a u), N = u/(h0 + a u) < 1/a. The same T holds when the clock itself does damage at rate
    h0 and death comes when all damage adds to one. Slow pace: T = 1/h0, set from outside. Fast pace: N = 1/a, T = F/(a P).
R3. How life answers to pace: -d ln T / d ln u = a u/(h0 + a u) = the share of deaths (or of damage) that is wear. One number between 0 and 1
    that can be measured by changing the pace; it is 1 for a system on one store.
R4. Repair. With damage dD/dt = a u - r, D >= 0, death at D = 1, no hits: wear never kills below the pace u* = r/a; above it T = 1/(a u - r) and
    N = u/(a u - r), falling to 1/a. A flame has a = 0: any pace is below u*.

What it says about real systems (published, read as marked in LITERATURE_MAP_STORE_ROUNDS_2026-12-21.md). Rechargeable cells are fed, not alive, and
wear by rounds of their own capacity plus by the clock, the form of R2. So wear by burning does not need living cells; it needs parts that
last from round to round.

Field. Miner's rule and the endurance limit (fatigue), calendar plus cycle ageing (batteries), rate of living (Pearl 1928; McCoy and Gillooly
2008; Escala 2022 per mass, not per store), competing risks, disposable soma. Each result is elementary and known in some field. Nobody
found who counts lives of living and non-living systems in rounds of their own store; searched one day, a few queries.

Left out: what sets a, r and h0; wear that depends on how the burn is made (mice made to burn more in the cold lived as long, so not every
burn wears alike); wear that changes the store itself; ageing that speeds up; which store is 'its own' when a system is nested. Mapping
to real systems is AI. Not UET-distinct as mathematics.
"""

from __future__ import annotations

from math import inf

import numpy as np


def life(u, h0, a):
    """Mean life of a fed system at pace u."""
    s = h0 + a * u
    return 1.0 / s if s > 0 else inf


def rounds(u, h0, a):
    return u * life(u, h0, a)


def wear_share(u, h0, a):
    """Share of deaths that is wear = how strongly life answers to pace."""
    return a * u / (h0 + a * u)


def pace_without_wear(a, r):
    """Fastest pace at which repair keeps up."""
    return inf if a == 0 else r / a


def life_with_repair(u, a, r):
    net = a * u - r
    return 1.0 / net if net > 0 else inf


def live(F0, burn, intake, h0, a, rng, dt, t_max):
    """One life step by step through the store law: dF/dt = intake(F, t) - burn(F, t); hit with probability (h0 + a P/F0) dt.
    Returns (life, energy burnt, energy taken in, store at death, cause)."""
    F, t, burnt, taken = float(F0), 0.0, 0.0, 0.0
    while t < t_max:
        P, c = burn(F, t), intake(F, t)
        d = P - c
        step = dt
        if d > 0 and F <= d * dt:
            step = F / d
        burnt, taken, F, t = burnt + P * step, taken + c * step, F - d * step, t + step
        if step < dt or F <= 0:
            return t, burnt, taken, 0.0, "empty"
        if rng.random() < (h0 + a * P / F0) * dt:
            return t, burnt, taken, F, "hit"
    return t, burnt, taken, F, "alive"


def damage_history(u, a, r, h0, dt, t_max):
    """Damage step by step, never below zero; the clock adds h0. Returns the time at which it reaches one (inf if it does not)."""
    D, t = 0.0, 0.0
    while t < t_max:
        rate = a * u(t) + h0 - r
        new = D + rate * dt
        if new >= 1.0:
            return t + (1.0 - D) / rate
        D, t = max(new, 0.0), t + dt
    return inf
