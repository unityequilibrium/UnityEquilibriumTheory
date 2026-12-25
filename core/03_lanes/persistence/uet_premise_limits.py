"""Wave PL1 (paper 1): where the other five premises, and the rest of premise 2, stop holding.

Question (author, 2026-12-25: "research the ones that remain"; that this means the other premises is the AI's reading): premise 2 was examined
by asking why it holds, when, and what real thing breaks it. The same for the balance (1), the end (3), paths (4), news (5), trace (6).

[AI derivation; core/05_tests/physics/test_premise_limits.py]
B1. Balance, moving dump. F is measured against the place where waste is dumped. If that place changes temperature,
        dF/dt = S - P - l + in - out - (entropy above the dump) dT0/dt,
    for a heat store -C ln(T/T0) dT0/dt. Usable energy appears with nothing coming in when the surroundings get colder than the thing.
    It must be counted as intake S. Without it "nothing comes in" and "usable energy only falls" are two statements, not one.
B2. Balance, things on the road. What is sent arrives a time a later. The flows inside a group cancel only if what is on the road, the
    integral of J over the last a, is counted as a member. A road that wears its load down is a member that burns.
E1. End, with energy left. A body whose working part x is fed from its own reserve y through a way in of capacity k ends at
    x/(p - k) while y is still there. This is the jam of result 5 inside one body. So F in the premise is what can be reached in time. Upper
    limits on life (results 2, 5) hold either way; statements that something still stands (4, 6) need the reachable F.
R1. Paths and news share a root. Energy moves no faster than light, so J <= u c A for energy density u through area A: a finite path. But
    neither premise gives the other: a late road can be wide, and a prompt one narrow (tested on the worked case).
T1. Trace. Seen numbers are present numbers times a weight w, and seen shares equal present shares for every mix if and only if all weights
    are equal. Shining by itself w = (eps P)^kappa is one case. Lit by another's light w goes with the area turned to the light; found by its
    pull w goes with mass, and the burn does not enter at all. Premise 6 is therefore a statement about one way of counting, not
    about all seeing. What survives for every way: more seen is not more present unless the weights are known.
M1. Premise 2, surroundings that remember. If part of the surroundings stores energy and gives it back, the seen part can gain usable energy for a
    while with the supply cut. Counted together with that part, usable energy only falls.

Field. Exergy with a moving reference (engineering thermodynamics); transport delay; internal resistance; Fourier flux below u c; selection
functions in astronomy (Malmquist bias; microlensing, whose signal does not depend on the lens's light: Mroz and others 2017); negative rates of
entropy production with memory (Strasberg and Esposito 2019). Each piece is known and elementary. Gain if it only matches: each premise says
when it may be used. Not UET-distinct.

Left out: small systems, where usable energy can rise by chance and the balance holds on average; quantum effects; gravity's own energy.
"""

from __future__ import annotations

import numpy as np

C_LIGHT = 2.99792458e8


def heat_store(T, T0, C=1.0):
    return C * (T - T0 - T0 * np.log(T / T0))


def dump_term(T, T0, dT0, C=1.0):
    """Rate at which F of a heat store changes because its dump changes temperature."""
    return -C * np.log(T / T0) * dT0


def road(send, delay, dt, F0, burn=(0.0, 0.0), worn=0.0):
    """Two members and a road. `send` is what leaves member 1 per step; it reaches member 2 `delay` steps later, less the share `worn` that
    the road burns on entry. Returns stores of 1 and 2, what is on the road, what the road has burnt, all with one more entry than send."""
    send = np.asarray(send, float) * dt
    n = len(send)
    arrive = np.concatenate([np.zeros(delay), send * (1 - worn)])[:n]
    s, r = np.concatenate([[0], np.cumsum(send)]), np.concatenate([[0], np.cumsum(arrive)])
    t = np.arange(n + 1) * dt
    return F0[0] - s - burn[0] * t, F0[1] + r - burn[1] * t, s * (1 - worn) - r, s * worn


def inner_end(x, y, p, k):
    """Working part x, reserve y, burn p, way in k: (time of the end, reserve left then)."""
    if p <= k:
        return (x + y) / p, 0.0
    t = x / (p - k)
    return (t, y - k * t) if k * t <= y else ((x + y) / p, 0.0)


def seen(present, weight):
    s = np.asarray(present, float) * weight
    return s / s.sum()


def reach(kind, burn=1.0, area=1.0, mass=1.0):
    """Relative volume in which one thing is seen above a limit, for three ways of being seen. Own light: flux ~ burn/d^2. Lit by a lamp at
    the observer: flux ~ area/d^4. Pull (number of lensing passages for a fixed background at a fixed distance): Einstein radius ~ mass^(1/2)."""
    return {"own light": burn**1.5, "lit": area**0.75, "pull": mass**0.5}[kind]


def with_memory(t, y, w1, w2, g, c):
    """Seen swing (x, v) coupled by g to a hidden one (X, V); only the hidden one has friction c. Unit masses."""
    x, v, X, V = y
    return [v, -w1 * w1 * x - g * (x - X), V, -w2 * w2 * X - g * (X - x) - c * V]


def swing_energy(y, w1, w2, g):
    x, v, X, V = y
    mine = 0.5 * (v * v + w1 * w1 * x * x)
    return mine, mine + 0.5 * (V * V + w2 * w2 * X * X + g * (x - X) ** 2)


def flux_limit(u, A=1.0):
    return u * C_LIGHT * A
