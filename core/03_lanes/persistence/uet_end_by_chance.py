"""Wave EC1 (core): how does chance end a form that gets enough?

Question (from the reading of pipe flow, 2026-12-27; the author: go on). Premise 3 says a form ends when its store reaches its least size or when it is
struck from outside. A patch of turbulence in a pipe gets the same all the time and yet dies one day. How does such an end look, and what keeps a
kind of form going if each of its members must end?

Physics in words, written before the calculation. A settled form is shaken all the time. Mostly it swings back. Now and then many small losses come in a
row, it falls below its least size and does not come back. It needs a run of bad luck, not age, so its past should not tell how long it has left; a thing that
only runs down its store is the opposite. Guess: every form of limited size ends, large ones very much later; the kind goes on if each member
starts more than one other before it ends; numbers do not help against a blow that hits all. Extremes: no shaking, no such end; no least size and no
supply, a candle.

Field. Puffs in pipes die and split without memory, and turbulence lasts where splitting wins, near Re = 2040 (Avila and others 2011, read in part; Hof and
others 2006, abstract). The nearest to results 1 to 3: Guan and Tao 2025 (2504.14465, abstract) reduce the energy balance of a puff to a noisy
saddle-node and get both. Escape over a barrier: Kramers 1940. Extinction of populations: own luck gives a time exponential in the size, a
changing environment a power of it (Lande 1993; Ovaskainen and Meerson 2010, abstracts). Branching: Galton and Watson. Copies in several
places: metapopulations (Levins 1969). All known. Gain if it only matches: premise 3 covers these ends, and the kind is told apart from the member.

Results [AI derivation; checked in core/05_tests/physics/test_end_by_chance.py]
1. Let a form of n grains catch and burn grain by grain at the rates of wave FB1 with a floor. It settles at x* above its least size x_min, and as its size is
   limited, it ends for sure after a finite mean time. The end is that of premise 3, first case: luck takes the store to its least size.
2. Once settled it does not age: the mean time left stays the same however long it has lived. In a thing that only uses up its store it falls with age.
   So F/P gives the life of the second and not of the first, and a long past is no sign of a near end in the first.
3. The mean life grows as exp(W S), W the number of grains in a unit of size, S the integral of ln(catch/burn) from x_min to x*. Just above the least difference g_c on which it can live
   S grows as (g - g_c)^(3/2): a little more difference, a very much longer life, but never without end.
4. A kind whose members copy themselves at a rate s and end at a rate d goes on for ever with the chance 1 - (d/s)^m, m the number at the start, if s > d and there is room without
   limit; else it ends for sure. With room for K members it ends too, after a time exponential in K.
5. A blow from outside, at a rate k, does not ask for size. One place lasts 1/k. N places struck independently, an empty one filled again at a rate r while any other
   stands, last about (r + k)^N/(N r k^N) for r much larger than k; two places exactly (3k + r)/(2k^2).
6. If a blow at a rate q hits all places at once, no number of places lasts longer than 1/q.
So size guards against one's own luck, places against blows from outside, and against what hits all neither does.

Where it fails: grains of one size, losses independent of each other, one form of catch; real shaking is seldom so simple, and slow changes of the supply make
the life shorter (power of the size). That life in pipes grows faster than exponentially with the speed is not derived here. Copies are taken as given: what
a form must burn to copy itself is not counted. An end of a form is not an end of the energy: the difference it lived on stands open to others.
Reading members and kind as systems in systems is AI. Not UET-distinct.
"""

from __future__ import annotations

from math import log, sqrt

import numpy as np
from scipy.integrate import quad


# ---- one form with a floor, grain by grain -----------------------------------------------------------------------------------------

def least_gain(full, floor, fade):
    """Least gain on which the form can live at all."""
    return (sqrt(fade) + sqrt(floor / full)) ** 2


def sizes(gain, full, floor, fade):
    """(least size, size it settles at)."""
    a, b, c = fade / full, fade + floor / full - gain, floor
    d = sqrt(b * b - 4 * a * c)
    return (-b - d) / (2 * a), (-b + d) / (2 * a)


def rates(w, top, gain, full, floor, fade):
    """Catch and burn, in grains per time, of n = 0..top grains, w grains to a unit of size."""
    x = np.arange(top + 1) / w
    up, down = w * gain * x / (1.0 + x / full), w * (floor + fade * x)
    up[top] = down[0] = 0.0
    return up, down


def mean_life(up, down, start):
    """Mean time from start grains to none."""
    step, total = 0.0, 0.0
    for n in range(len(up) - 1, 0, -1):
        step = (1.0 + up[n] * step) / down[n]
        if n <= start:
            total += step
    return total


def barrier(gain, full, floor, fade):
    lo, hi = sizes(gain, full, floor, fade)
    return quad(lambda x: log(gain * x / (1.0 + x / full) / (floor + fade * x)), lo, hi)[0]


def time_left(up, down, start, ages):
    """Mean time left of those that still live at each age."""
    n = len(up) - 1
    q = np.zeros((n, n))                      # q[i, j]: rate from j + 1 to i + 1 grains
    for j in range(1, n + 1):
        q[j - 1, j - 1] = -(up[j] + down[j])
        if j < n:
            q[j, j - 1] = up[j]
        if j > 1:
            q[j - 2, j - 1] = down[j]
    left = np.array([mean_life(up, down, j) for j in range(1, n + 1)])
    # symmetric or not, one implicit step after another keeps all chances positive
    out, p, t = [], np.eye(n)[start - 1], 0.0
    for age in ages:
        if age > t:
            m = 400
            step = np.linalg.inv(np.eye(n) - (age - t) / m * q)
            for _ in range(m):
                p = step @ p
            t = age
        out.append(float(left @ p / p.sum()))
    return out


def play(up, down, start, rng, runs):
    """Lives from chance itself."""
    out = np.empty(runs)
    for i in range(runs):
        n, t = start, 0.0
        while n:
            a = up[n] + down[n]
            t += rng.exponential(1.0 / a)
            n += 1 if rng.random() * a < up[n] else -1
        out[i] = t
    return out


# ---- the kind ----------------------------------------------------------------------------------------------------------------------

def kind_goes_on(copy, end, members=1):
    """Chance that the kind never ends, with room without limit."""
    return 1.0 - (end / copy) ** members if copy > end else 0.0


def kind_rates(room, copy, end):
    """Members 0..room, each copying itself if it finds an empty place."""
    n = np.arange(room + 1.0)
    return copy * n * (1.0 - n / room), end * n


# ---- blows from outside ------------------------------------------------------------------------------------------------------------

def places_last(places, blow, refill, common=0.0):
    """Mean time until no place stands; each place struck at the rate blow, all at once at the rate common, an empty one refilled at the rate refill."""
    if common == 0.0:                         # a sum of positive terms; the linear system loses all digits when the time is very long
        n = np.arange(places + 1.0)
        return mean_life(refill * (places - n), blow * n, places)
    a = np.zeros((places, places))
    for n in range(1, places + 1):
        up, down = refill * (places - n), blow * n
        a[n - 1, n - 1] = up + down + common
        if n < places:
            a[n - 1, n] = -up
        if n > 1:
            a[n - 1, n - 2] = -down
    return float(np.linalg.solve(a, np.ones(places))[-1])


def places_last_about(places, blow, refill):
    """The same without common blows, for refill much faster than blows."""
    return (refill + blow) ** places / (places * refill * blow**places)
