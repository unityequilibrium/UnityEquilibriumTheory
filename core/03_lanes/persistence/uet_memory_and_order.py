"""Wave CO2 (core): can memory start order among a few?

Question (left open by CO1): on one common supply a few that stop quarrelling lose. Does meeting again and remembering change that?

Physics in words, written before the calculation. When all take from one heap, whoever stops leaves more to everybody. When the quarrel is between two at a
time, two that stop both have more at once; only cheating stands in the way: the one who goes on takes all. A trace of the last meeting lets
the other answer. Guess: what counts is how likely one meets again times how likely one remembers. Extremes: strangers who never meet again, or
who forget, always quarrel; perfect memory without a next meeting is of no use.

Field. Repeated dealings and the chance w to meet again: Trivers 1971, Axelrod and Hamilton 1981, who also show that a small cluster can start it; the chance to know
the other's past: Nowak and Sigmund 1998 (q > cost over benefit) and Nowak 2006 (from memory of the literature, originals not opened). All of this is known.
Gain if it only matches: order, memory and trace in one line of the theory: a trace is what lets a few begin.

Model. Two meet over V. Both quarrel: each burns V/4 and keeps V/4 (CO1). Both hold back: V/2 each. One goes on, the other holds back: V and nothing.
Rememberers hold back unless they remember a wrong by this partner, and then quarrel. They meet again with chance w; the wrong is remembered at a meeting with chance q.

Results [AI derivation; checked in core/05_tests/physics/test_memory_and_order.py]
1. Order between two that remember stands against one that always takes if and only if w q >= 2/3. The two chances count only as a product.
2. Among many that always quarrel, rememberers gain more than the rest when the part r of their meetings that is with their own kind exceeds (1 - w q)/(2 - w q):
   half without memory, 9 in 100 at w q = 0.9. On one common supply it took 8 of 10 (CO1).
3. So two things stand against order and they are different. Outsiders who gain for nothing: memory does not help, the quarrel must be local. Cheating inside: memory
   helps, if it lasts to the next meeting. With a trace that fades at the rate k and meetings at the rate f, q = f/(f + k), so f/k >= 2/(3 w - 2):
   at least two meetings, on average, in the time the trace lasts.
4. Memory is a store that must be kept (C_TRACE_STORE, C_KNOWN_START_IS_A_STORE). It pays while it takes less per meeting than V/4, what the quarrel burns.

Where it fails: two at a time, equal strength, wrongs seen without error, one simple way of answering; mistakes, talk, kin and larger groups are left out. For forms that
can remember only. Result 2 compares gains when rememberers are few; it is not a full history. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np

QUARREL, PEACE, TAKE_ALL, ROBBED = 0.25, 0.5, 1.0, 0.0
STANDS = (TAKE_ALL - PEACE) / (TAKE_ALL - QUARREL)


def among_rememberers(w):
    """Mean gain of a rememberer over all its meetings with another, in V."""
    return PEACE / (1.0 - w)


def taker_against_rememberer(w, q):
    """Mean gain of one that always takes, against a rememberer."""
    return TAKE_ALL + w / (1.0 - w) * (q * QUARREL + (1.0 - q) * TAKE_ALL)


def rememberer_against_taker(w, q):
    return ROBBED + w / (1.0 - w) * (q * QUARREL + (1.0 - q) * ROBBED)


def among_takers(w):
    return QUARREL / (1.0 - w)


def order_stands(w, q):
    return among_rememberers(w) >= taker_against_rememberer(w, q)


def least_own_kind(w, q):
    """Part of meetings with their own kind from which a few rememberers gain more than takers among themselves."""
    return (1.0 - w * q) / (2.0 - w * q)


def remembered(meetings, fading):
    """Chance that a trace that fades at the rate `fading` is still there at the next meeting, meetings coming at random at the rate `meetings`."""
    return meetings / (meetings + fading)


def least_meetings(w, fading):
    """Least rate of meetings for order to stand when the trace fades; None if w alone is too small."""
    if w <= STANDS:
        return None
    q = STANDS / w
    return fading * q / (1.0 - q)


def play(w, q, takes, rng, runs):
    """Mean total gains (first, second) from chance itself; takes = (first always takes, second always takes)."""
    total = np.zeros(2)
    for _ in range(runs):
        first = True
        while True:
            holds = [not t and (first or not takes[1 - i] or rng.random() >= q) for i, t in enumerate(takes)]
            if all(holds):
                total += PEACE
            elif not any(holds):
                total += QUARREL
            else:
                total += np.where(holds, ROBBED, TAKE_ALL)
            first = False
            if rng.random() >= w:
                break
    return total / runs
