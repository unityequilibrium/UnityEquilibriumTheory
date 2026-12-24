"""Wave WR1 (core, statement 3 of core/UET_THEORY.md): does a round wear by how deep it goes, or by where it goes?

Question (author, chat 2026-12-22, confirmed: 'burns much, lives short' must look at the pace against the own store AND at how deep each round
draws on it). C_STORE_ROUNDS gives every round the same wear a. T057 and T058 showed that this is a fair average and not exact. Deep use and use near
empty come together in most tests. What separates them?

Physics first. A round passes energy through, and it pushes parts away from where they rest. Bend a paper clip a little and it lasts for
thousands of bends; fold it flat and it breaks after a few. Two readings. Place: every stretch of the way has its own cost, high near the ends;
a deep round costs more because it visits the ends. Depth: the parts remember the whole swing; one large swing does more than many small ones over
the same ground. Extremes: a tiny swing in the middle costs next to nothing in both; a tiny swing near empty is cheap for depth, dear for place.

Setting. Store level x in [0, 1]; a round = one full store in and one out (|dx| adds to 2). One sweep over the window [lo, hi] of depth
d = hi - lo does the damage d^s * int w(x) dx: w(x) >= 0 is the place part, s >= 0 the depth part. s = 0: place only. w constant: depth only, damage
per sweep ~ d^(1+s), the fatigue form. s = 0 and w constant: the constant wear of C_STORE_ROUNDS.

Results [AI derivation; checked in core/05_tests/physics/test_wear_place.py]
W1. Wear per round of a window: a = 2 d^s <w>, <w> the mean of w over the window. With s = 0 any path costs int w(x) n(x) dx, n(x) = number of times
    level x is crossed: the order and the size of the swings do not matter.
W2. The usual test cannot tell. For windows centred on the rest level x*, w = g |x - x*|^p with s = 0 gives a = 2 g (d/2)^p / (p + 1): a power of depth
    although nothing remembers the depth.
W3. Tiles tell. Cut a window into K equal windows side by side and wear one system in each: a(wide) / mean a(tiles) = K^s for any w. One number, 1 for
    place. A window of fixed depth slid along the store gives the place part instead: ratios of <w>, for any s.
W4. Energy form of the place law. For a store that rests at x* with excess energy E = k (x - x*)^2 / 2, wear in proportion to the energy pushed
    away from rest and back, int |dE|, is s = 0 with w ~ |x - x*|. So it is the excess over rest that would wear, not the energy passing through.
W5. Nested windows bound the place law: for s = 0 the wear in the added strip, (a1 d1 - a2 d2)/(d1 - d2) / 2, is its mean w and cannot be negative.

Seen data (T058 cells, looked at after its run; an exploration, not a test; main() prints it). Slowest pace, 9 % loss: wear per round in the windows
10-90, 10-100, 0-100 % stands as 1 : 1.7 : 5.5. A single power of depth would need the exponent 4.5 for the first step and 11 for the second, so
depth alone with one power is out. Read as place: the top tenth wears about 7 times the middle, the bottom tenth about 40 times. The excess-energy
form with rest at half charge gives 1 : 1.14 : 1.25 and is out too. A mix, or a depth law that is no power, is not excluded: these windows have
different depths, so W3 cannot be used.

Field. Fatigue: Woehler/Basquin and Coffin-Manson (depth), rainflow counting. Batteries: life against cycle depth and mean charge (Ecker et al. 2014).
Luh's published model of the T058 cells takes wear per charge moved ~ |V - 3.73 V| plus an extra part below 3.2 V, each limited by the loss already
done: a place law. The crossing count of W1 is Banach's indicatrix. Each piece is elementary; the AI has not found the tile ratio used this way, after
a few searches only. Not UET-distinct.

Left out: speed (creep-fatigue, uneven filling), wear by the clock (must be taken off first, from stored systems), damage that slows or speeds later
damage, repair. Mapping to real systems is AI.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_X, _G = np.polynomial.legendre.leggauss(64)


def mean_place(w, lo, hi, breaks=()):
    """Mean of w over [lo, hi]; breaks are levels where w has a kink."""
    e = [lo, *sorted(b for b in breaks if lo < b < hi), hi]
    return sum((b - a) / 2 * float(np.dot(_G, w((b - a) / 2 * _X + (a + b) / 2))) for a, b in zip(e, e[1:])) / (hi - lo)


def wear_per_round(w, s, lo, hi, breaks=()):
    return 2 * (hi - lo) ** s * mean_place(w, lo, hi, breaks)


def crossings(path, x):
    """How many times a path that runs straight between its turning points crosses each level x."""
    p, x = np.asarray(path, float), np.asarray(x, float)
    lo, hi = np.minimum(p[1:], p[:-1]), np.maximum(p[1:], p[:-1])
    return ((lo[:, None] < x) & (x < hi[:, None])).sum(axis=0)


def centred_power(g, p, d):
    """W2: wear per round of a window of depth d centred on rest, place law g |x - x*|^p."""
    return 2 * g * (d / 2) ** p / (p + 1)


def tile_ratio(w, s, lo, hi, K, breaks=()):
    """W3: wear per round of the wide window over the mean of its K tiles."""
    e = np.linspace(lo, hi, K + 1)
    return wear_per_round(w, s, lo, hi, breaks) / np.mean([wear_per_round(w, s, a, b, breaks) for a, b in zip(e, e[1:])])


def depth_part(ratio, K):
    """s from a measured tile ratio."""
    return float(np.log(ratio) / np.log(K))


def strip(a_wide, d_wide, a_inner, d_inner):
    """W5: mean w in the strip added to an inner window, place law."""
    return (a_wide * d_wide - a_inner * d_inner) / (d_wide - d_inner) / 2


def main():
    """The look at the T058 cells (raw files are kept local)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import t058_battery_rounds_nmc as t58

    storage, windows = t58.load()
    stored = {s: t58.mean_cells(c) for s, c in storage.items()}
    depth = {(10, 90): 0.8, (10, 100): 0.9, (0, 100): 1.0}
    print("pace, loss %: wear 10-100 and 0-100 over 10-90; top and bottom tenth over the middle; depth exponent of the two steps")
    for c in t58.PACES:
        for X in (6.0, 9.0, 11.5):
            a = []
            for w in depth:
                t, N, loss = t58.mean_cells(windows[w][c])
                T, share = t58.time_to(X, t, loss), t58.storage_weights(*w)
                clock = sum(share[s] / t58.time_or_run_on(X, m[0], m[2]) for s, m in stored.items())
                a.append((1 - clock * T) / np.interp(T, t, N))
            m = a[0] / 2
            top, bottom = strip(a[1], 0.9, a[0], 0.8) / m, strip(a[2], 1.0, a[1], 0.9) / m
            steps = np.log(a[1] / a[0]) / np.log(0.9 / 0.8), np.log(a[2] / a[1]) / np.log(1 / 0.9)
            print([round(v, 2) for v in c], X, *(f"{v:.1f}" for v in (a[1] / a[0], a[2] / a[0], top, bottom, *steps)))


if __name__ == "__main__":
    main()
