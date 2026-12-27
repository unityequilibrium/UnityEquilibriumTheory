"""Wave KC1 (core): how does one kind of form become another?

Question (left open by wave TP1, C_DIFFERENCE_SETS_LENGTH_OF_TRACE, which took every flaw as harmful). When the difference weakens and the kind can no longer hold its number,
can a flaw that happens to help carry it on, and what decides? Chosen by the AI on the author's word to go on.

Physics in words, written before the calculation. The kind dwindles, but while it dwindles it still copies, and some copy may need less. If that one comes
before the last is gone, and is not itself struck early, a changed kind goes on. Guesses: a trace copied too well cannot change and one copied too badly cannot be kept, so
some error between is best; members that live but cannot make another cannot change at all; the same weakening is easier to pass in steps than at once.
Extremes: no flaws, no change; no copying, no change, however many live.

Field. Lines that must change or end: Iwasa, Michor and Nowak 2004; with ruinous flaws and the best error: Loverdo and Lloyd-Smith 2013; those present before against new ones: Hermisson and
Pennings 2005; Orr and Unckless 2008 (textbook knowledge). Slow against fast change in bacteria: Lindsey and others 2013 (abstracts). So the field has answered the
general question. What is joined here: the chance of living to divide comes from the balance of store of the form (wave MC1), not put in by hand.

Results [AI derivation; checked in core/05_tests/physics/test_kind_changes.py]
1. A new member lives to divide with the chance p = exp(-h T), T from the balance of store; each of its two copies is true with the chance q = (1 - e)^L and has a flaw that helps
   with the chance u. The chance y that its line never ends obeys y = p (1 - (1 - q y - u y')^2), y' being that of the changed kind. Alone (u = 0): y = (2 p q - 1)/(p q^2)
   above 2 p q = 1 and none below it. With a changed kind that lasts, y > 0 for every p > 0, near 2 p u y'/(1 - 2 p q): the number of members still to come, times the help.
2. The changed kind must itself hold its trace: 2 p' q > 1. A flaw that lowers the need too little saves nothing, and a longer trace makes a larger help needed.
3. Under the gain at which a form can make another (wave MC1) p = 0 and so y = 0, though members still live there: nothing new can come. Only changed ones already present can go on.
4. The best error lies between none and that which the changed kind cannot bear. Near both edges (1 - 2 p = d, 2 p' = exp s, both small) e L = sqrt(d^2 + d s) - d: the slower the
   kind dwindles, the fewer flaws are best.
5. A weakening that takes two helping flaws is passed far more often in two steps, the number restored between, than at once.
6. On one common supply the changed kind that needs less takes over with no weakening from outside, draws the difference down to its own need, and there the old kind cannot
   hold its number. So the way back is shut while the new one stays, and the need of the kinds seen only goes down, as far as help of this sort can be found.

Where it fails: a flaw that helps lowers the floor here by a given part, an AI choice, and all others are fatal; no mending, mixing of traces, or members helping each other; lines do
not press on each other in 1 to 5. A less supply shared by all cuts their number and not the difference left (wave FB3), so 1 to 5 are for a difference that is given. A flaw does not aim: that some help is
put in, not derived. Not UET-distinct.
"""

from __future__ import annotations

import importlib
from math import exp, expm1, log, log1p, sqrt

from scipy.optimize import minimize_scalar

mc = importlib.import_module("core.03_lanes.persistence.uet_making_another")
tp = importlib.import_module("core.03_lanes.persistence.uet_trace_passed_on")


def lives_to_divide(gain, rest, blow):
    """Chance that a new member lives until it divides; zero for a form that cannot make another on this gain."""
    if not mc.can_make_another(gain, *rest):
        return 0.0
    return exp(-blow * mc.quickest((gain, *rest))[1])


def helping(length, error, ways=1):
    """Chance that a copy has one of the flaws that help and no other."""
    return ways * error * tp.true_copy(length - 1, error)


def lasting(chances, true, helped):
    """Chance that the line of one new member never ends, for each kind of a row in which a flaw that helps leads to the next."""
    out, onward = [], 0.0
    for p in reversed(chances):
        c = helped * onward
        a, b, d = p * true**2, 1.0 - 2.0 * p * true * (1.0 - c), p * c * (2.0 - c)
        root = sqrt(b * b + 4.0 * a * d)
        onward = 0.0 if p == 0.0 else 2.0 * d / (b + root) if b > 0.0 else (root - b) / (2.0 * a)
        out.append(onward)
    return out[::-1]


def kind_lasts(number, chance):
    """Chance that at least one of so many lines never ends."""
    return -expm1(number * log1p(-chance))


def best_error(chances, length, ways=1):
    """Error for each mark that gives the line of the first kind its best chance."""
    f = lambda x: -lasting(chances, tp.true_copy(length, exp(x)), helping(length, exp(x), ways))[0]
    top = log(2.0 * chances[-1]) / length
    found = minimize_scalar(f, bounds=(log(top) - 12.0, log(top)), method="bounded", options={"xatol": 1e-10})
    return exp(found.x)


def thriftier(rest, part):
    """The same form with its floor lower by the part."""
    full, floor, fade = rest
    return full, floor * (1.0 - part), fade
