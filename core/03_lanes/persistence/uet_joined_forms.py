"""Wave FB4 (core): when do forms that must burn become one larger form, and what does it do to them?

Question (author, 2026-12-23: the larger system is the common condition of the smaller ones; the map of that day says the core lacks this effect
downward). FB3 let forms only take from each other. When does joining pay, how large does a joined form get, and can its members go back?

Physics in words, written before the calculation. Part of what a form must burn does not depend on how much it catches: a hearth, a wall. Joined
forms share it, so the least burn per member falls and the group lives on a smaller difference. Holding together takes energy too, more for
each when they are many. Guess: groups of a definite size, and once they are there the difference is too small for a single one. Extremes: nothing
to share, no joining pays; free holding together, no limit to the size.

Field. Shared fixed costs and best group size are textbook matter in biology and economics; that members can no longer live alone is known as a ratchet or
entrenchment in the evolution of many-celled life (Libby and Ratcliff 2014; Libby and others 2016, abstracts), there through mutations and not through a shared difference. Selection by the least difference: FB3, Tilman.
Gain if it only matches: 'systems in systems' and its effect downward come out of the same balance as birth and end.

Model. One form alone: catch g D f/(1 + f/K), burn p + b f. Joined n: room n K, floor p n^a (a < 1: shared), and each unit of store burns h (n - 1) more for holding together.

Results [AI derivation; checked in core/05_tests/physics/test_joined_forms.py]
1. The group lives from the difference (sqrt(b + h (n - 1)) + sqrt(p n^(a-1)/K))^2/g on. Joining pays when this is below that of a single one: with nothing shared (a = 1) never, with free
   holding always, in between for groups neither too large nor, when holding is dear, any.
2. There is a best size, where one member more saves on the floor just what it adds in holding: finite for every h > 0, larger for cheaper holding.
3. The members can be the push. If at their resting size the floor saved is more than the holding added, n single ones put together grow at once: one stage of FB2.
4. When supply is short the group matters. Below some supply only the group lives. Just above, single ones could live side by side, but the group holds the
   difference below what one alone needs, and a member that leaves dies: the larger system has become the condition of the smaller ones. With plenty the door is open.
   The window is narrow in the example: for six members, supplies of 7.9 to 9.9 against a leak of 1. The first guess, that a group always shuts the door, was wrong.
5. Nothing says the members gain. The group is there because it lives on less, not because it is good for them.

Where it fails: equal members, one difference, sharing and holding put in by hand (a, h are inputs), no quarrel inside, no division of work. Not UET-distinct.
"""

from __future__ import annotations

import importlib
from math import sqrt

import numpy as np
from scipy.optimize import brentq, minimize_scalar

wf = importlib.import_module("core.03_lanes.persistence.uet_which_form_stays")


def joined(n, g, b, p, k, share, hold):
    """The form (g, b, p, k) that n joined ones make."""
    return g, b + hold * (n - 1), p * n**share, k * n


def needs(n, g, b, p, k, share, hold):
    """Least difference on which n joined ones live."""
    return wf.least_difference(*joined(n, g, b, p, k, share, hold))


def pays(n, g, b, p, k, share, hold):
    return needs(n, g, b, p, k, share, hold) < needs(1, g, b, p, k, share, hold)


def best_size(g, b, p, k, share, hold, most=1e6):
    """Size (not rounded) that lives on the least difference."""
    r = minimize_scalar(lambda u: needs(np.exp(u), g, b, p, k, share, hold), bounds=(0.0, np.log(most)), method="bounded", options={"xatol": 1e-11})
    return float(np.exp(r.x))


def held_at(forms, supply, leak):
    """Difference at which all these forms rest together, each at its resting size; None if they cannot all live."""
    def left(d):
        caught = 0.0
        for g, b, p, k in forms:
            f = wf.sizes_at(d, g, b, p, k)[1]
            caught += g * d * f / (1.0 + f / k)
        return supply - leak * d - caught
    low = max(wf.least_difference(*f) for f in forms) * (1.0 + 1e-9)
    return None if low >= supply / leak or left(low) < 0.0 else float(brentq(left, low, supply / leak, xtol=1e-13))


def grow_at_once(n, size, b, p, share, hold):
    """Whether n forms of this size, put together, save more on the floor than they add in holding."""
    return n * p - p * n**share > hold * (n - 1) * n * size


def saves_and_adds(n, b, p, k, share, hold):
    """(what one member more saves on the root of the floor, what it adds to the root of the rest); equal at the best size."""
    floor = sqrt(p * n ** (share - 1.0) / k)
    return 0.5 * (1.0 - share) * floor / n, 0.5 * hold / sqrt(b + hold * (n - 1))
