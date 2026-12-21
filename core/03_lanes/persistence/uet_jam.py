"""Wave JM1 (core, statement 4 of core/UET_THEORY.md): enough in total, but it does not arrive.

Question (author, chat 2026-12-21: 'jammed' = the total store is enough but does not reach those who need it, so the system
breaks while still rich; author 2025: a traffic jam, money that does not circulate). What does the store law say about it, and
what makes it start without any obstacle?

Physics first. Each member burns; some have their own intake, the rest live on what passes through paths of limited capacity.
If a path carries less than the group behind it needs, that group empties while the stock elsewhere grows.

Setting. dF_i/dt = S_i - P_i + sum_j (J_ji - J_ij), 0 <= J_ij <= K_ij; member i is gone when F_i = 0. This is the store law of
wave OS1 (uet_one_store) with intake S = e c R, burn P (outside loss included) and transfers J bounded by K.

Results [AI derivation; checked in core/05_tests/physics/test_jam.py]
J1. The threshold holds for every part, not only for the whole. Summed over a group A, transfers inside A cancel, so
        dF_A/dt <= S_A - P_A + K_in(A).
    If P_A > S_A + K_in(A), whatever the routing, some member of A is empty no later than t_A = F_A / (P_A - S_A - K_in(A)).
    If no such group exists there is a steady routing that feeds everyone (Gale 1957). A = everybody is the old threshold of OS1;
    a jam is a system that passes it as a whole and fails it in a part. The total stock does not fall while that part empties.
J2. A path that clogs. What waits at the path, q, obeys dq/dt = a - g(q), with g rising to a top K at q* and falling beyond.
    For a < K there are two rest points; the lower is stable, the upper is a threshold: a push past it jams for good although the
    path could carry the load. For g = 2 K x/(1 + x^2), x = q/q* (AI form): x = (K/a)(1 -+ sqrt(1 - (a/K)^2)), product 1.
    The margin closes as a -> K.
J3. Holding back. Members owe p to each other, hold cash e, get z when all pay, keep a reserve h that rises by nu per unit not
    received. Paid share s = clip((e - h - nu z + (1 + nu) z s)/p). Full payment and none are both self-consistent when
    p - z + h <= e <= h + nu z. This is El Kaissi 2026 (2611.21262, Prop. 11) for equal members, restated, not derived anew.
J4. Old news. Stores in a row, each passing on V(F_n) by news of its own stock that is `a` old, r = V':
        dF_n/dt = V(F_{n-1}(t-a)) - V(F_n(t-a)).
    A ripple passes from store to store with |H|^2 = r^2/(w^2 + r^2 - 2 w r sin(w a)), so it grows along the row if and only if
    r a > 1/2, while each store alone stays steady up to r a = pi/2. In between every member is sound and the row still breaks.
    (Newell's delayed car-following model with the gap read as the store; tau/T < 1/2 in the review 2308.07451, Table 2.)
J2-J4 all end in J1: they lower what crosses some boundary below what the part behind it burns.

Field. Sen 1981 (famine without a matching fall in food; disputed for Bengal; search summary only); Gale 1957 (search summary of the
paper) and max-flow min-cut; Helbing 2001 (cond-mat/0012229, passages: delay and chain reaction as the common mechanism, metastable
flow with a critical perturbation); Helbing 2003 (cond-mat/0307366, read in part by a tool: stocks and flows of a supply chain, unstable
when response slope > 1/(2 x adaptation time), the same form as J4 with an adaptation time in place of a delay); El Kaissi 2026 (read through Prop. 11 by a tool). Every piece is known.
What the store law adds: one reading of the four, and the time left, t_A, from the store. Not UET-distinct.

Left out: which path or rule a real system has (K, g, h, nu, r are inputs), burn that adapts, several kinds of resource (the cut
condition is then not sufficient), noise, paths built or closed on purpose, theft.
"""

from __future__ import annotations

from itertools import combinations
from math import cos, pi, sin, sqrt

import numpy as np
from scipy.optimize import linprog, minimize_scalar


# --- J1: the threshold for every part -----------------------------------------------------------------------------
def shortfall(S, P, K, group):
    """Burn of a group minus its own intake minus everything its paths can bring in; positive = it cannot last."""
    g = np.asarray(sorted(group))
    out = np.setdiff1d(np.arange(len(S)), g)
    return float(np.sum(np.asarray(P)[g]) - np.sum(np.asarray(S)[g]) - np.asarray(K)[np.ix_(out, g)].sum())


def worst_part(S, P, K):
    """(shortfall, group) of the worst group, by listing every group (small systems)."""
    n = len(S)
    return max(((shortfall(S, P, K, A), A) for k in range(1, n + 1) for A in combinations(range(n), k)), key=lambda x: x[0])


def best_worst_margin(S, P, K):
    """Largest m such that some steady routing gives every member at least its burn + m (linear program, no listing of groups)."""
    n = len(S)
    links = [(i, j) for i in range(n) for j in range(n) if i != j and K[i][j] > 0]
    A = np.zeros((n, len(links) + 1))
    for c, (i, j) in enumerate(links):
        A[i, c] += 1.0
        A[j, c] -= 1.0
    A[:, -1] = 1.0
    r = linprog(np.r_[np.zeros(len(links)), -1.0], A_ub=A, b_ub=np.asarray(S, float) - np.asarray(P, float),
                bounds=[(0, K[i][j]) for i, j in links] + [(None, None)])
    return float(r.x[-1])


def time_left(F, S, P, K, group):
    """Latest time at which some member of the group is empty, whatever the routing; inf if the group can be fed."""
    d = shortfall(S, P, K, group)
    return float(np.sum(np.asarray(F, float)[list(group)]) / d) if d > 0 else float("inf")


def first_death(F, S, P, K, routing, dt, t_max):
    """First time a store is empty under a routing rule J = routing(F, t); J is cut to the capacities and to what the giver has.
    Returns (time, member, total store then)."""
    F, S, P, K = (np.asarray(x, float).copy() for x in (F, S, P, K))
    t = 0.0
    while t < t_max:
        J = np.clip(routing(F, t), 0.0, K)
        np.fill_diagonal(J, 0.0)
        rate = S - P + J.sum(0) - J.sum(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            left = np.where(rate < 0, F / -rate, np.inf)
        if left.min() <= dt:
            i = int(left.argmin())
            return t + left[i], i, float((F + rate * left[i]).sum())
        F += rate * dt
        t += dt
    return float("inf"), None, float(F.sum())


# --- J2: a path that clogs ----------------------------------------------------------------------------------------
def clogging_flow(q, K, q_top):
    x = q / q_top
    return 2.0 * K * x / (1.0 + x * x)


def rest_points(a, K, q_top):
    """(steady waiting stock, threshold) for a load a < K."""
    if not 0 < a < K:
        raise ValueError("a path has two rest points only for a load below its top")
    s = sqrt(1.0 - (a / K) ** 2)
    return q_top * (K / a) * (1.0 - s), q_top * (K / a) * (1.0 + s)


# --- J3: holding back ---------------------------------------------------------------------------------------------
def paid_share(s, cash, owed, due_in, reserve, fear):
    """Share of its debts a member pays when the others pay the share s (El Kaissi 2026, eq. 20, equal members)."""
    return float(np.clip((cash - reserve - fear * due_in * (1.0 - s) + due_in * s) / owed, 0.0, 1.0))


def both_hold(cash, owed, due_in, reserve, fear):
    return owed - due_in + reserve <= cash <= reserve + fear * due_in


# --- J4: old news in a row of stores ------------------------------------------------------------------------------
def ripple_gain(w, r, a):
    """How much larger a ripple of frequency w is in the next store."""
    return abs(r / (1j * w * complex(cos(w * a), sin(w * a)) + r))


def largest_gain(r, a):
    """Largest gain over all frequencies (1 is reached at w -> 0)."""
    w = np.linspace(1e-6, 4.0, 4001) * r
    g = np.array([ripple_gain(x, r, a) for x in w])
    k = int(g.argmax())
    lo, hi = w[max(k - 1, 0)], w[min(k + 1, len(w) - 1)]
    m = minimize_scalar(lambda x: -ripple_gain(x, r, a), bounds=(lo, hi), method="bounded", options={"xatol": 1e-12})
    return max(1.0, float(-m.fun))


ROW_LIMIT = 0.5         # r a above which a ripple grows along the row
SINGLE_LIMIT = pi / 2   # r a above which one store alone starts to swing


def row(V, F0, n, a, push, t_end, dt):
    """Stores F_1..F_n in a row; store 1 receives V(F0) + push(t). Method of steps with Heun and linear history. Returns the swing
    (largest distance from F0) of every store."""
    m = max(1, round(a / dt))
    dt = a / m
    steps = int(round(t_end / dt))
    F = np.full((steps + m + 1, n), float(F0))
    top = np.zeros(n)

    def rate(k, t):
        out = V(F[k])
        return np.r_[V(F0) + push(t), out[:-1]] - out

    for k in range(m, steps + m):
        t = (k - m) * dt
        F[k + 1] = F[k] + 0.5 * dt * (rate(k - m, t) + rate(k - m + 1, t + dt))
        top = np.maximum(top, np.abs(F[k + 1] - F0))
    return top
