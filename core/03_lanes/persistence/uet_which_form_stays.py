"""Wave FB3 (core): several forms can begin on one difference; which stays?

Question (left open by FB1): when more than one form can live on the same difference, which one is there in the end, and is it the one that uses
most?

Physics in words, written before the calculation. Forms on one difference use it up for each other. The one that still gets by when little is left
stays; the others starve. A form that must be pushed over a least size finds the difference already used up by whoever came first, and its push must
be larger. Guess: among self-starters the thriftiest at the end stays, whoever was first; among those with a floor, coming first can count more than being better.
Extremes: a very strong supply lets fast ones lead for a while; no leak, nothing is wasted whoever stays.

Field. The lowest-R* rule is Tilman's and is layer 3 here (C_WAYS_IN_ARE_STORES, C_L3_SUPPLY). That the first one can hold its place against a better one is known in
ecology as a priority effect; that small ones cannot grow, as an Allee effect. Whether the state that makes most entropy is chosen is disputed: Bruers 2007 (0704.3933) gives a counterexample;
Han and others 2026 (2605.27457) let two samples of silver grains compete for one current and usually one stayed (abstracts; R13).
Gain if it only matches: birth and selection in one balance, and a plain answer to 'does the most-using one win'.

Model. A difference D is filled at the rate s, leaks at d D, and is used: dD/dt = s - d D - sum of catches. Self-starters: dF/dt = (g D - b) F.
With a floor: dF/dt = g D F/(1 + F/K) - p - b F, ended when F = 0.

Results [AI derivation; checked in core/05_tests/physics/test_which_form_stays.py]
1. Self-starters. As a difference builds up, the first form that can begin is the one with the least b/g, and the one that stays is the same, whatever the order and the
   strength of the supply. Under a sudden strong supply another may lead first: speed g D - b counts only while there is plenty.
2. The one that stays leaves the least difference unused, b/g, so the share of the supply that goes through forms, s - d b/g, is the largest. It is in this sense
   only that 'the most-using one wins': not by burn per form (b may be small or large), and by nothing at all without a leak.
3. With a floor the least difference a form can live on is (sqrt b + sqrt(p/K))^2/g. One that is there holds D down, so a newcomer needs a larger push than on
   the empty field, even if it could live on less. Below that push it dies, and who came first decides.
4. So for things that must burn with a floor there is no rule that the best one stays: history counts. With a push large enough the better one takes the place.

Where it fails: one kind of difference, well mixed, forms that do not help, eat or change one another (C_L3_TRACE_FEEDBACK, C_L3_STORE_NETWORK), steady supply. The forms with a floor are single stores that
do not multiply; if they do, each birth is itself a push. Not UET-distinct.
"""

from __future__ import annotations

from math import sqrt

import numpy as np
from scipy.integrate import solve_ivp


def least_difference(g, b, p=0.0, k=1.0):
    """Least difference on which the form can live."""
    return (sqrt(b) + sqrt(p / k)) ** 2 / g


def sizes_at(d, g, b, p, k):
    """(least size, resting size) of a form with a floor at a held difference d, or None."""
    # g d f/(1 + f/k) = p + b f
    a2, a1, a0 = b / k, b + p / k - g * d, p
    disc = a1 * a1 - 4 * a2 * a0
    if disc < 0.0 or a1 >= 0.0:
        return None
    return (-a1 - sqrt(disc)) / (2 * a2), (-a1 + sqrt(disc)) / (2 * a2)


def together(forms, supply, leak, start, d0, span, times=None):
    """Run forms [(g, b, p, k)] on one difference; a form is gone when its store is empty. Self-starters have p = 0 and k = inf."""
    gone = np.zeros(len(forms), bool)

    def rate(_, y):
        d, f = y[0], np.where(gone, 0.0, np.maximum(y[1:], 0.0))
        caught = np.array([g * d * x / (1.0 + x / k) for x, (g, b, p, k) in zip(f, forms)])
        burnt = np.array([(p + b * x) if x > 0.0 else 0.0 for x, (g, b, p, k) in zip(f, forms)])
        return np.concatenate([[supply - leak * d - caught.sum()], caught - burnt])

    t, y, ts, ys = 0.0, np.concatenate([[d0], start]).astype(float), [], []
    empties = []
    for i in range(len(forms)):
        def empty(_, y, i=i):
            return y[1 + i] if (forms[i][2] > 0.0 and not gone[i]) else 1.0
        empty.terminal, empty.direction = True, -1
        empties.append(empty)
    while t < span:
        sol = solve_ivp(rate, (t, span), y, method="LSODA", rtol=1e-9, atol=1e-14, events=empties)
        ts.append(sol.t)
        ys.append(sol.y)
        t, y = sol.t[-1], sol.y[:, -1].copy()
        if sol.status != 1:
            break
        for i, hit in enumerate(sol.t_events):
            if len(hit):
                gone[i], y[1 + i] = True, 0.0
    return np.concatenate(ts), np.concatenate(ys, axis=1)


def push_to_enter(newcomer, held):
    """Least size a newcomer must have while the difference is held at the given level."""
    s = sizes_at(held, *newcomer)
    return None if s is None else s[0]
