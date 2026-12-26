"""Wave FB2 (core): can luck lift a thing over its least size?

Question (weak point of wave FB1, C_FORM_NEEDS_A_START): a thing that must burn begins only above a least size. A small one may get there by
chance. How large can a thing be that began by luck, and what of the larger ones?

Physics in words, written before the calculation. Heat shakes everything. Now and then the shaking piles up usable energy in one place, the
more rarely the more is asked. So luck can start what is as small as molecules and never a candle. Larger things must come in steps, each of
which stays until the next one comes. Extremes: no shaking, nothing begins; steps that do not stay are no help.

Field. In surroundings at rest at T, the chance to find a usable energy F at a given place is of the order exp(-F/kT) (Einstein 1910; textbook). Stable stages make large things
come soon: Simon 1962, the watchmakers (originals not opened);
step by step building is also the idea of assembly theory (Sharma and others, 2206.02279, abstract). Birth-and-death chains: textbook.
Gain if it only matches: the sentence on beginnings gets its limit, and systems in systems get a reason that can be counted.

Results [AI derivation; checked in core/05_tests/physics/test_birth_by_chance.py]
1. The most that luck can lift is k T ln(number of tries). With all the atoms of the part of the universe we can see (1e80), each trying 1e13 times a second
   for its whole age, that is about 254 k T, 1e-18 J at 300 K.
2. The least spark that lights hydrogen in air, about 0.02 mJ, is some 5e15 k T: it needs a push. Molecules and small clusters lie within reach.
3. In steps, each of which stays, the time is a sum and not a product: F reached at once takes tau exp(F/kT), in m stages that stay m tau
   exp(F/(m kT)). So 1000 k T, out of reach at once, takes 4 stages at least within result 1, and any height can be climbed.
4. The stages must stay. If a stage falls back at a rate r while the next one takes a time t, the climb takes t (1 + r t)^(m-1) + ((1 + r t)^(m-1) - 1)/r: with r t large the
   steps multiply again. What stays is a thing at rest or a thing that is fed.
5. In a chain that gains a grain at the rate g n + s and loses one at b n + p, with s = 0 nothing ever begins; with s > 0 the mean time to the least size n*
   (where gains equal the floor p) grows by a factor that nears e for each grain more: faster than any power of the size.

Where it fails: result 1 holds for surroundings at rest; where energy already flows, gatherings larger than exp(-F/kT) allows occur, and that is a push by something else.
1e80 and 1e13 are round numbers; ten thousand times more tries add 9 k T. That a thing needs F at least is an input, and for the first life it is
not known. Reading 'stages that stay' as systems in systems is AI. Not UET-distinct.
"""

from __future__ import annotations

from math import exp, log

import numpy as np

K_B, AGE = 1.380649e-23, 13.8e9 * 3.15576e7


def tries(atoms=1e80, per_second=1e13, seconds=AGE):
    return atoms * per_second * seconds


def reach_of_luck(number):
    """Largest usable energy, in k T, that this many tries can be expected to gather once."""
    return log(number)


def stages_needed(height, reach):
    """Fewest equal stages, each within reach."""
    return int(np.ceil(height / reach))


def climb(m, step_time, fall):
    """Mean time to finish m stages when each next stage takes step_time on average and any fall, at the rate fall, sends all back to the start."""
    a = np.zeros((m, m))
    for i in range(m):
        a[i, i] = 1.0 / step_time + (fall if i else 0.0)
        if i + 1 < m:
            a[i, i + 1] = -1.0 / step_time
        if i:
            a[i, 0] -= fall
    return float(np.linalg.solve(a, np.ones(m))[0])


def climb_formula(m, step_time, fall):
    """The same in closed form; the first stage starts from nothing and cannot fall."""
    x = fall * step_time
    if x == 0.0:
        return m * step_time
    return step_time * (1.0 + x) ** (m - 1) + ((1.0 + x) ** (m - 1) - 1.0) / fall


def time_to_size(size, gain, seed, fade, floor):
    """Mean time from nothing to the given number of grains; gains at gain n + seed, losses at fade n + floor (for n >= 1)."""
    up = [gain * n + seed for n in range(size)]
    down = [0.0] + [fade * n + floor for n in range(1, size)]
    if up[0] == 0.0:
        return float("inf")
    total = step = 1.0 / up[0]
    for n in range(1, size):
        step = 1.0 / up[n] + down[n] / up[n] * step
        total += step
    return total


def least_grains(gain, fade, floor):
    """Size at which gains equal losses."""
    return floor / (gain - fade)


def play(size, gain, seed, fade, floor, rng, runs):
    """Mean time to the size from chance itself."""
    out = 0.0
    for _ in range(runs):
        n, t = 0, 0.0
        while n < size:
            up, down = gain * n + seed, (fade * n + floor) if n else 0.0
            t += rng.exponential(1.0 / (up + down))
            n += 1 if rng.random() * (up + down) < up else -1
        out += t
    return out / runs
