"""Wave TP1 (core): how does a new one come to have the same form, and how much can be passed on?

Question (joins premise 6, the trace, to waves EC1 and MC1, where a kind lives by making others). A copy was simply said to be of the same kind. What makes it so, and
what limits it? Chosen by the AI on the author's word to go on.

Physics in words, written before the calculation. Some forms are the same each time because the surroundings make them so: a roll in heated water has its width from
the depth. Others follow a trace handed on by the maker. A trace can be copied wrong and it fades. The longer it is, the likelier a flaw, so there should
be a greatest length that a kind can keep. What the kind has above its bare need, in difference, should set that length. Extremes: a perfect copy that never fades, no limit;
a kind at its least gain, no length at all.

Field. The greatest length ln(superiority)/(error per mark): Eigen 1971 (textbook). Kinds that hand on a trace against kinds that only make more of themselves: Szathmary 2000;
Vasas, Szathmary and Santos 2010 (abstracts). Error against burn in copying: Hopfield 1974; Sartori and Pigolotti 2015 (abstract). All known. Not found by
us, in one short search: the superiority taken from the balance of store of the form itself. Gain if it only matches: the trace gets a length from premise 1.

Results [AI derivation; checked in core/05_tests/physics/test_trace_passed_on.py]
1. A form set by its surroundings needs no trace: it comes back the same whenever the difference does, and it cannot become another while they stay. A form set by a trace is lost
   for good once the last true copy is gone, even though the difference is still there.
2. Let a trace have L marks, each copied wrong with the chance e, a flaw ending the copy's use, and let each mark fade at a rate k. T is the time between divisions, h the rate of
   blows. If both new ones get a fresh copy, the kind keeps the trace only while 2 (1 - e)^L exp(-(h + k L) T) > 1, so L < (ln 2 - h T)/(k T - ln(1 - e)).
   With nothing striking and nothing fading that is ln 2/e: 69 marks at one error in a hundred, 6.9e8 at one in a thousand million.
3. If one of the two keeps the old trace, the condition is (1 + (1 - e)^L) exp(-(h + k L) T) > 1: copying alone sets no limit then, but fading or blows do.
4. T comes from the balance of store (wave MC1). At the least gain of the kind h T = ln 2 and the length is zero; it grows with the gain above that. So what a kind has
   in difference above its bare need is what it can remember with. On one common supply members grow in number until nothing is above the need: a kind with L marks then leaves
   the difference standing at the gain where L is the greatest length, higher the longer the trace. A rival that needs less wins unless the trace itself lowers the need.
5. A rival that lives without the trace and grows slower by the factor s > 1 in a round lives on beside the carriers. The carriers stay only if s (1 - e)^L > 1, and then
   make up the part (s q - 1)/(s - 1), q = (1 - e)^L: a trace stays only if it earns more than its flaws take. A useless one is lost, however well it is copied.
6. If the right mark binds better than a wrong one by D (in k T) and nothing is burnt to check, e is at least 1/(1 + exp D): each k T makes the length e times larger at most, and
   a trace of L marks needs D of about ln(L/ln 2). Checking again, which burns, lowers e further (Hopfield).

Where it fails: marks that do not matter, flaws that help, flaws mended, traces mixed between members, chance in small numbers. Flawed copies are taken as dead in 2 to 4 and as the
slower rival in 5; back errors are left out. That flaws which help let a kind change, and that a kind set by its surroundings cannot, is an AI reading of 1. Not UET-distinct.
"""

from __future__ import annotations

import importlib
from math import exp, inf, log, log1p

from scipy.optimize import brentq

mc = importlib.import_module("core.03_lanes.persistence.uet_making_another")


def true_copy(length, error):
    return exp(length * log1p(-error))


def round_gain(length, error, round_time, blow=0.0, fading=0.0, keeps=False):
    """Members with a true trace after one round for each one before."""
    q = true_copy(length, error)
    return ((1.0 if keeps else q) + q) * exp(-(blow + fading * length) * round_time)


def longest(error, round_time, blow=0.0, fading=0.0, keeps=False):
    """Greatest length of trace the kind can keep; zero when it cannot go on at all."""
    room = log(2.0) - blow * round_time
    if room <= 0.0:
        return 0.0
    if not keeps:
        lost = fading * round_time - log1p(-error)
        return room / lost if lost > 0.0 else inf
    if fading == 0.0 and blow == 0.0:
        return inf
    f = lambda n: log(round_gain(n, error, round_time, blow, fading, True))
    b = 1.0
    while f(b) > 0.0:
        b *= 2.0
    return brentq(f, 0.0, b, xtol=1e-12, rtol=1e-13)


def longest_at_gain(gain, rest, error, blow, fading=0.0):
    """The same for a form with a floor, its time between divisions taken from its balance of store."""
    if not mc.can_make_another(gain, *rest):
        return 0.0
    return longest(error, mc.quickest((gain, *rest))[1], blow, fading)


def least_gain_for_trace(length, rest, error, blow, fading=0.0):
    """Gain at which a kind handing on that many marks only just holds its number; None when no gain is enough."""
    low = mc.least_gain_of_kind(blow, *rest) * (1.0 + 1e-9)
    high = 2.0 * low
    while longest_at_gain(high, rest, error, blow, fading) < length:
        high *= 2.0
        if high > 1e6 * low:
            return None
    return brentq(lambda g: longest_at_gain(g, rest, error, blow, fading) - length, low, high, xtol=1e-12)


def part_of_carriers(ahead, length, error):
    """Steady part of the kind that carries the trace beside a rival that lacks it and grows slower by the factor ahead."""
    q = true_copy(length, error)
    return max((ahead * q - 1.0) / (ahead - 1.0), 0.0)


def least_error(difference):
    """Error of picking one of two marks at rest, the right one bound better by difference, in k T."""
    return 1.0 / (1.0 + exp(difference))
