"""Wave KL1 (core): what keeps a difference unspent until a form comes to use it?

Question (left between waves FB1 and FD1). A form needs a difference that is there already (C_FORM_NEEDS_A_START), and a difference opens when the inside lags
(C_FIRST_DIFFERENCE_TWO_PARTS). But an open difference also runs down by itself. Why is anything left for a form, and when is a form something apart from plain running down?

Physics in words, written before the calculation. Wood in air does not burn by itself: something bars the way. Where a little burns, the heat lets the next bit over the bar. So a flame
is a thing that opens its own way. With no bar all is gone before anyone comes; with too high a bar nobody can open it. Guess: a form stands apart only if the difference would wait many
times longer by itself than the form takes to use it, and how many times depends on how the way is opened. Extremes: no bar, no line between lit and unlit; endless bar, nothing ever happens.

Field. Lit and unlit states of one fed vessel: van Heerden 1953, and stirred reactors since (seen in excerpts; the condition of result 2 is taken as known there). Copying by twos: Gray and Scott
1983 (abstract). That barred stores feed what must burn: Wong, Hazen and others 2023; that life needs bars of a certain height: Pascal 2012 (both read for LITERATURE_MAP_WHY_SOME_MUST_BURN).
Gain if it only matches: the three kinds of beginning found on the page about forms come out of one condition, stated in times that can be measured.

Setting. A difference comes in portions that each stay for a time s; X is the share of it used, r(X) the rate at which an unused bit goes when the share X has been used. In rest X/(1 - X) = s r(X).

Results [AI derivation; checked in core/05_tests/physics/test_kept_for_later.py]
1. For some s there are two lasting states, unlit and lit, if and only if d ln r/dX > 1/(X (1 - X)) at some X. The right side is never below 4. So whatever the way of opening, if ln r nowhere
   climbs faster than 4 for a whole difference used, there is no form apart: the difference just runs down, faster or slower.
2. Opened by its own heat, r = v exp(-B/T), T = T0 + q X (B and q in degrees): the condition is exactly Z = B q/(T0 (T0 + q)) > 4, and exp(Z) = r(1)/r(0) is how many times longer the difference waits
   by itself than it lasts in the flame. So it must wait more than e^4 = 55 times longer.
3. Opened by copies of itself, r = k0 + k X: never two states, however strong. From k0 = 0 a trace is enough once s k > 1. If two are needed for one more, r = k0 + k X^2: two states only for k > 27 k0,
   that is, if it waits more than 28 times longer. So the need of a push comes from the way of opening, not from the size of the difference.
4. A difference that is not renewed ends used up with or without the form. The form does not add to what is used; it brings the end nearer, by up to exp(Z).
5. Let the difference run down at v exp(-b), b the bar in units of k T0, and pushes come at w exp(-a b), a < 1. The part that is still there when the first push comes, by the time t, is
   w'/(w' + r0) (1 - exp(-(w' + r0) t)). It is near one only for ln(v/w)/(1 - a) < b < ln(w t)/a: a bar neither too low nor too high. This window opens once a ln(v t) < ln(w t), and is wider the
   older the world. If a >= 1 and v > w there is none: the difference is always gone before.
6. Size, methane in air (one-step textbook values, B = 24400 K, T0 = 300 K, flame 2230 K): Z = 70. To stand apart a bar of 1390 K would do, but with it the difference would last 1e-11 s. To wait
   a hundred years at 300 K takes 129 kJ/mol. So being kept asks for far more than standing apart.

Where it fails: well stirred, one kind of step, supply and heat leaving at the same rate; a flame in space also needs a least size. In a star heat does not run away, since its gas swells: gravity opens
the way there, and Z is not the measure. The law of pushes in 5 is an assumption, a is an input. Reading 'opens its own way' as what a form is, is AI. Not UET-distinct.
"""

from __future__ import annotations

from math import exp, expm1, log, sqrt

import numpy as np
from scipy.integrate import quad, solve_ivp

GAS = 8.314462e-3  # kJ/(mol K)


# ---- ways of opening: the rate at which an unused bit goes when the share x has been used ----------------------------------------

def by_heat(B, q, T0, v=1.0):
    return lambda x: v * np.exp(-B / (T0 + q * x))


def by_copies(k0, k, together=1):
    return lambda x: k0 + k * x**together


def stay(rate, x):
    """How long each portion must stay for the share x to be the state at rest."""
    return x / ((1.0 - x) * rate(x))


def folds(rate, n=200001, edge=1e-6):
    """Shares at which the stay turns back: (end of the unlit states, end of the lit states), or None if there is one state only."""
    x = np.linspace(edge, 1.0 - edge, n)
    s = np.log(stay(rate, x))
    falling = np.flatnonzero(np.diff(s) < 0.0)
    return None if len(falling) == 0 else (float(x[falling[0]]), float(x[falling[-1] + 1]))


def states(rate, s, n=200001, edge=1e-9):
    """All shares at rest when each portion stays s."""
    x = np.concatenate([np.geomspace(edge, 1e-2, n), np.linspace(1e-2, 1.0 - 1e-2, n)[1:], 1.0 - np.geomspace(1e-2, edge, n)[1:]])
    f = np.log(stay(rate, x)) - log(s)
    return [float(0.5 * (x[i] + x[i + 1])) for i in np.flatnonzero(np.sign(f[:-1]) != np.sign(f[1:]))]


# ---- opened by its own heat --------------------------------------------------------------------------------------------------------

def apart(B, q, T0):
    """Z: log of how many times longer the difference waits by itself than it lasts in the flame."""
    return B * q / (T0 * (T0 + q))


def heat_folds(B, q, T0):
    """The same shares as folds, in closed form; None for Z <= 4."""
    inside = 1.0 - 4.0 / apart(B, q, T0)
    if inside <= 0.0:
        return None
    mid, half = q * (B - 2.0 * T0), q * B * sqrt(inside)
    return (mid - half) / (2.0 * q * (q + B)), (mid + half) / (2.0 * q * (q + B))


def least_bar(q, T0):
    """Lowest bar (degrees) for which lit and unlit are two states."""
    return 4.0 * T0 * (T0 + q) / q


def fed_fire(B, q, T0, v, s, x0, T_start, span):
    """Share used and heat followed one by one in a fed vessel, in units of the stay; returns the last (share, degrees)."""

    def rhs(_, y):
        used = v * s * exp(-B / y[1]) * (1.0 - y[0])
        return [used - y[0], q * used - (y[1] - T0)]

    out = solve_ivp(rhs, (0.0, span), [x0, T_start], method="LSODA", rtol=1e-9, atol=1e-11)
    return float(out.y[0, -1]), float(out.y[1, -1])


def bar_to_wait(seconds, T0, v=1e13):
    """Bar in kJ/mol behind which a difference lasts that long at T0."""
    return GAS * T0 * log(v * seconds)


# ---- a difference that is not renewed ---------------------------------------------------------------------------------------------

def time_to_use(rate, share, start=0.0):
    """Time until that share is used, from the share start on."""
    return quad(lambda x: 1.0 / ((1.0 - x) * rate(x)), start, share, epsrel=1e-10, limit=500)[0]


# ---- waiting for a push -----------------------------------------------------------------------------------------------------------

def reached(b, v, w, a, t):
    """Mean part of the difference still there when the first push comes, counting only pushes before t."""
    leak, push = v * exp(-b), w * exp(-a * b)
    return -push / (push + leak) * expm1(-(push + leak) * t)


def window(v, w, a, t):
    """Bars between which most of the difference is reached; None if there are none."""
    if a >= 1.0:
        return None if v > w else (0.0, log(w * t) / a)
    low, high = max(log(v / w) / (1.0 - a), 0.0), log(w * t) / a
    return (low, high) if low < high else None
