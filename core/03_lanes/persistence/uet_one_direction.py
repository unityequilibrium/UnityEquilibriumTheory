"""Wave OD1 (core): why does the usable energy of everything around us fall the same way?

Question (left open by wave WB1: 'argued, not derived'; author: every system is inside a larger one). WB1 found that the direction of the fall
comes from the start, not from the law. Then two things with a start of their own could fall opposite ways. We see none that does. Is that
because touching makes them agree, because opposite pairs are rarer, or because there was one start for all?

Physics in words, written before the calculation. A thing that falls 'the other way' has its start ahead of it: seen by us it gathers itself,
like smoke going back into the fire. For that every part must be on its exact path. A light touch by a neighbour should spoil this, while it
does nothing to one that is running down anyway. So I expect touch to make them agree. Not sure beforehand: whether opposite pairs are fewer in
number, or only easy to spoil. Extremes: no touch, both ways live side by side; touch from the outside, only our way is left.

Field. In dispute. Schulman 1999 (cond-mat/9911101, passages read): with one condition at each of two times, opposite directions live side by side
and a moderate touch only hastens both. Zeh 2003 (physics/0306083, passages read): possible in logic, not realistic, since such states are
exponentially few. Kupervasser, Nikolic and Zlatic 2012 (1011.4173, passages read): from conditions given at one time a weak touch destroys the
opposite direction, so all agree; mixed conditions they expect to have far fewer solutions. One start for all branches: Reichenbach 1956
[recall]; tiny outside pulls: Borel [recall]. In our records: C_HEAT_REVERSAL left the dispute open. Gain if it only matches: the two sides
are put in one model and counted like for like, and premise 1 learns what its common direction rests on.

Model (AI choice). Each thing is a cloud of points moved by the cat map on whole numbers; two things touch by a push that depends on where the
partner is, equal and opposite. The joint motion can be run back exactly, has no direction, and keeps the number of states. 'Start' = all points
in one small cell, share v of the space. F is read on a coarse grid, in units of k T per point.

Results [AI derivation; checked in core/05_tests/physics/test_one_direction.py]
1. Conditions at one time. A at its start, B set so that alone it would reach its start at time n. A touch of strength e leaves B its rise
   only if n is less than about ln(cell/e)/lam, lam = ln((3 + sqrt 5)/2) a step; A falls just as without the touch. So touch wipes out those whose start is still
   ahead and never those whose start is behind.
2. Conditions at two times. Of all joint states, those with A at its start at 0 and B at its start at n are the share v^2: at
   any n without a touch, and with a touch, also a strong one, once n is long enough to mix (before that they are up to a fifth fewer). In them B rises and A falls. So Schulman is right that they exist.
3. Counted like for like, opposite is not rarer. A and B both at their starts at 0 are also the share v^2. For N things all 2^N patterns of
   direction have the same share v^N. If each thing had a start of its own, all N would agree with the chance 2^(1 - N): for a hundred, 1.6e-30.
4. So neither touch alone nor counting gives the common direction. It takes one start for all, at one time. Given that, a part is found to go
   the other way only by luck, with the chance v (exp(-F/kT) in general), whatever the touch.
5. A state in which both ways live is spoilt by any push that is not part of it. Pushed half way, the thing whose start is ahead loses it, and
   the other one loses only the way back to its own.

What it says for the core: the start that premise 1 takes as given is one start for the whole, not one for each thing. Parts have their direction
from the larger system they were part of. The two sides of the dispute answer two questions: what touch does to a state given now (1), and which
states exist (2, 3).
Where it fails: the cat map is not a gas and mixes fast; slow or orderly things (orbits, a crystal, light in empty space) are not covered. 'Same
share' counts states evenly, which is itself a choice. That there was one start is not explained. A region with the other direction that never
touches us, beyond the last mirror of wave LM1, is not excluded. Not UET-distinct.
"""

from __future__ import annotations

from math import log

import numpy as np

BITS = 48
SIZE = 1 << BITS
MASK = np.int64(SIZE - 1)
RATE = log((3.0 + 5.0**0.5) / 2.0)


def _push(x, y, touch):
    return np.rint(touch * SIZE * np.sin(2.0 * np.pi * ((y - x) & MASK) / SIZE)).astype(np.int64)


def step(things, touch):
    """One step forward: every thing by itself, then each neighbouring pair pushes (equal and opposite). things: list of (x, p)."""
    out = []
    for x, p in things:
        x = (x + p) & MASK
        out.append([x, (x + p) & MASK])
    for i in range(len(out) - 1):
        k = _push(out[i][0], out[i + 1][0], touch)
        out[i][1] = (out[i][1] + k) & MASK
        out[i + 1][1] = (out[i + 1][1] - k) & MASK
    return [tuple(t) for t in out]


def step_back(things, touch):
    out = [list(t) for t in things]
    for i in range(len(out) - 1):
        k = _push(out[i][0], out[i + 1][0], touch)
        out[i][1] = (out[i][1] - k) & MASK
        out[i + 1][1] = (out[i + 1][1] + k) & MASK
    back = []
    for x, p in out:
        p = (p - x) & MASK
        back.append(((x - p) & MASK, p))
    return back


def run(things, steps, touch):
    f = step if steps >= 0 else step_back
    for _ in range(abs(steps)):
        things = f(things, touch)
    return things


def anywhere(rng, n):
    return tuple(rng.integers(0, SIZE, n, dtype=np.int64) for _ in range(2))


def in_cell(rng, n, bits):
    return tuple(rng.integers(0, 1 << (BITS - bits), n, dtype=np.int64) for _ in range(2))


def is_in_cell(thing, bits):
    s = BITS - bits
    return ((thing[0] >> s) == 0) & ((thing[1] >> s) == 0)


def usable(thing, bits=3):
    """F/kT per point above rest on a grid of 2^bits by 2^bits cells."""
    s = BITS - bits
    q = np.bincount(((thing[0] >> s) << bits) + (thing[1] >> s), minlength=1 << (2 * bits)) / len(thing[0])
    q = q[q > 0]
    return float(np.sum(q * np.log(q)) + 2 * bits * log(2.0))


def set_at_one_time(steps, touch, bits=3, n=20000, seed=1):
    """A at its start now, B set to reach its start after `steps` if alone. F of both, step by step, with the touch on."""
    rng = np.random.default_rng(seed)
    a = in_cell(rng, n, bits)
    b = run([in_cell(rng, n, bits)], -steps, 0.0)[0]
    s, out = [a, b], []
    for k in range(steps + 1):
        out.append((usable(s[0], bits), usable(s[1], bits)))
        s = step(s, touch)
    return np.array(out)


def longest_rise(touch, bits=3):
    """Steps within which a rise still arrives in spite of a touch."""
    return log(2.0**-bits / touch) / RATE


def set_at_two_times(steps, touch, bits=2, n=1 << 20, seed=2):
    """Joint states with A at its start at 0 and B at its start at `steps`: the states at 0, and their share among all."""
    rng = np.random.default_rng(seed)
    a, b = in_cell(rng, n, bits), anywhere(rng, n)
    end = run([a, b], steps, touch)
    ok = is_in_cell(end[1], bits)
    # A was drawn inside its cell, so the share among all states is that of the cell times that of the hits
    return [(a[0][ok], a[1][ok]), (b[0][ok], b[1][ok])], 4.0**-bits * float(np.mean(ok))


def follow(things, steps, touch, bits=2):
    out = []
    for _ in range(steps + 1):
        out.append([usable(t, bits) for t in things])
        things = step(things, touch)
    return np.array(out)


def pattern_shares(steps, touch, things=3, bits=1, n=1 << 21, seed=3):
    """Share of all joint states for each pattern of directions; bit i set: thing i has its start at the end instead of at 0."""
    rng = np.random.default_rng(seed)
    s = [anywhere(rng, n) for _ in range(things)]
    first = [is_in_cell(t, bits) for t in s]
    last = [is_in_cell(t, bits) for t in run(s, steps, touch)]
    out = []
    for pattern in range(1 << things):
        ok = np.ones(n, bool)
        for i in range(things):
            ok &= last[i] if pattern >> i & 1 else first[i]
        out.append(float(np.mean(ok)))
    return np.array(out)


def chance_all_agree(things):
    """If each thing had a start of its own, on either side alike."""
    return 2.0 ** (1 - things)


def chance_of_a_reverse(steps, touch, bits=2, n=1 << 20, seed=4):
    """Both at their starts at 0: how often is B back in its cell at `steps`?"""
    rng = np.random.default_rng(seed)
    end = run([in_cell(rng, n, bits), in_cell(rng, n, bits)], steps, touch)
    return float(np.mean(is_in_cell(end[1], bits)))


def nudge(thing, size, seed=5):
    rng = np.random.default_rng(seed)
    e = max(1, int(size * SIZE))
    return tuple((c + rng.integers(-e, e + 1, len(c))) & MASK for c in thing)


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for e in (0.0, 1e-9, 1e-6, 1e-3):
        r = set_at_one_time(12, e)
        print("one time", e, round(longest_rise(e), 1) if e else "-", "A", r[[0, 1, 2, 3, 12], 0], "B", r[[0, 9, 10, 11, 12], 1])
    for e in (1e-9, 1e-6, 1e-3):
        print("B at its start time", e, round(longest_rise(e), 1), [round(set_at_one_time(k, e)[-1, 1], 2) for k in range(2, 26, 2)])
    for e in (0.0, 0.01, 0.1, 0.3):
        s, share = set_at_two_times(12, e)
        r = follow(s, 12, e)
        print("two times", e, "share x 256:", round(share * 256, 3), "A", r[[0, 1, 2, 3, 6, 12], 0], "B", r[[0, 6, 9, 10, 11, 12], 1])
    for e in (0.0, 0.1):
        print("patterns x 64", e, pattern_shares(12, e) * 64)
        print("reverse x 16", e, chance_of_a_reverse(12, e) * 16)
    print(chance_all_agree(100))
    s, _ = set_at_two_times(16, 0.1)
    mid = run(s, 8, 0.1)
    bad = [nudge(t, 1e-3, i) for i, t in enumerate(mid)]
    print("whole ", follow(mid, 8, 0.1)[-1], [usable(t, 2) for t in run(mid, -8, 0.1)])
    print("nudged", follow(bad, 8, 0.1)[-1], [usable(t, 2) for t in run(bad, -8, 0.1)])
