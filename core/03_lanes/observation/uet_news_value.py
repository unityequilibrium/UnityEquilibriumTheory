"""Wave NV1 (topics 0.14, 0.24): what news of a given age is worth to a store, and when it expires.

Question (author: what we see is the past; living together is what keeps us; left open by wave PS1): the store that a boundary holds is T I and
tiny, yet a little news can save a large store or keep an agreement. What is news worth in the store law, how old may it be, and what may it cost?

Field (most of it is known). Value of information in decisions (Howard 1966, from memory); for growth that multiplies it is at most I (Kelly;
Bergstrom and Lachmann q-bio/0510007; Rivoire and Leibler 1010.5092, abstracts; wave TR2). A square-root bound on the gain in additive payoffs:
2608.08377 (abstract; energy storage, where information alone did not value a policy). Sensing with a cost can be worth less than nothing
(Field and Bonsall 2017), sensing against chance switching (Kussell and Leibler 2005), age of information (Yates et al. 2007.08564, survey
abstract), a critical staleness for control (Soleymani et al. 1810.10983), alarm cues that animals stop answering with age (Chivers et al. 2013;
Crane et al. 2023, abstracts). Refresh times: the marginal value theorem (Charnov, from memory). Gain if it only matches: news, its age and its
cost enter the store law of OS1/OS2 in its own units.

Results [AI derivation; checked in core/05_tests/physics/test_news_value.py]
1. Square root, not linear. For additive payoffs V <= w sqrt(I/2) nats, w the largest spread over states of the payoff difference of two
   actions (Pinsker). At indifference it is reached up to a factor: V = B p (1 - p) sqrt(2 I) for a faint cue on a danger of chance p and size B.
   So worth per nat grows without bound as I falls, while the boundary store of PS1 is T I and multiplying growth gains at most I.
2. Expiry. A member may eat (gain A = e R c, loss B = h F in danger) or hide (nothing). Danger comes at rate u and goes at d, p = u/(u + d),
   L = u + d; news is the state a time a ago. Let q = A/B be the odds at which eating breaks even. The news is worth
       p (B q1 - A)+  if p < q (else eats),     (1 - p)(A - B q0)+  if p > q (else hides),    q1 = p + (1 - p) e^{-L a}, q0 = p (1 - e^{-L a}),
   and exactly nothing from the age a* = ln[(1 - p)/(q - p)]/L or ln[p/(p - q)]/L on: news that cannot change the act is worth nothing.
3. The same date is where believing it starts to harm: a member that takes the old state for the present one has the worth of result 2 without the
   "+": positive before a*, negative after, down to -p (A - B p) or (1 - p)(A - B p).
4. In the store law. Steady need e R E[c] = E[P] + E[l] becomes W(R) = P + p_news with W the best mean of intake less loss; news pays if what it
   burns is less than its worth at the pool that is there, and then lowers the threshold R*.
5. Refreshing. News bought every D at a price k: the best D is where the worth of the present news has fallen to the mean net gain,
   V(D) = (1/D)(int_0^D V - k); it lies before a*.
6. Agreement (sandbox R3E put in the same form). n members on one store kept at the barrier a, whole worth n g/b: what each would lose by the end of
   the agreement is V = (n g/b - a)/n, and it holds while what one can take unseen, M times the age of the news about each other, is at most
   n V/(n - 1). The expiry of the news that keeps an agreement is set by the worth of the agreement: a* = n V/((n - 1) M); no news is needed if
   a <= g/b.

Where it fails: two states and two acts in 2 to 5; memoryless switching; one reader (if all act on the same news their fates become alike, see PS1
result 7); wholly rational readers; payoffs that add (result 1) as long as the store is not empty. Mapping to real systems: AI, untested.
Not UET-distinct.
"""

from __future__ import annotations

from math import exp, inf, log, sqrt

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


# --- 1 decisions with a cue -----------------------------------------------------------------------------------------
def information(joint):
    """I (nats) of a joint table [state, cue]."""
    j = np.asarray(joint, float)
    o = j.sum(1, keepdims=True) @ j.sum(0, keepdims=True)
    k = j > 0
    return float(np.sum(j[k] * np.log(j[k] / o[k])))


def worth(joint, payoff):
    """Best mean payoff with the cue less the best without; payoff[act, state]."""
    j, u = np.asarray(joint, float), np.asarray(payoff, float)
    return float((u @ j).max(0).sum() - (u @ j.sum(1)).max())


def spread(payoff):
    u = np.asarray(payoff, float)
    d = u[:, None, :] - u[None, :, :]
    return float((d.max(2) - d.min(2)).max())


def worth_bound(joint, payoff):
    return spread(payoff) * sqrt(max(information(joint), 0.0) / 2)


# --- 2, 3 eat or hide on old news ------------------------------------------------------------------------------------
def chance(p, L, a, seen_danger):
    """Chance of danger now when the state a time a ago is known."""
    return p + (1 - p) * exp(-L * a) if seen_danger else p * (1 - exp(-L * a))


def old_news(p, L, a, wrong=0.0):
    """Joint table [danger, safe] x [seen danger, seen safe] of news of age a that is wrong with chance `wrong`."""
    q1, q0 = chance(p, L, a, True), chance(p, L, a, False)
    J = np.array([[p * q1, (1 - p) * q0], [p * (1 - q1), (1 - p) * (1 - q0)]])
    return J @ np.array([[1 - wrong, wrong], [wrong, 1 - wrong]])


def eat_or_hide(A, B):
    return np.array([[A - B, A], [0.0, 0.0]])


def news_worth(A, B, p, L, a):
    x = raw_worth(A, B, p, L, a)
    return max(x, 0.0)


def raw_worth(A, B, p, L, a):
    """Worth to a member that takes the old state for the present one (may be negative)."""
    if A >= B * p:
        return p * (B * chance(p, L, a, True) - A)
    return (1 - p) * (A - B * chance(p, L, a, False))


def expiry(A, B, p, L):
    q = A / B
    if q >= 1 or q <= 0:
        return 0.0
    if q == p:
        return inf
    return log((1 - p) / (q - p)) / L if q > p else log(p / (p - q)) / L


# --- 4 the store law with news --------------------------------------------------------------------------------------
def mean_take(R, c, B, p, L, a=None, gain=1.0):
    """Best mean of intake less loss (store per time); a = None: no news."""
    A = gain * c * R
    none = max(A - B * p, 0.0)
    return none if a is None else none + news_worth(A, B, p, L, a)


def threshold(c, B, p, L, burn, a=None, news_burn=0.0, gain=1.0):
    need = burn + (news_burn if a is not None else 0.0)
    f = lambda R: mean_take(R, c, B, p, L, a, gain) - need
    return brentq(f, 0.0, (need + B) / (gain * c) * (1 + 1e-9), xtol=1e-14)


def price(c, B, p, L, burn, a, gain=1.0):
    """Most that news of age a may burn and still pay where members without news hold the pool."""
    R = threshold(c, B, p, L, burn, gain=gain)
    return news_worth(gain * c * R, B, p, L, a)


# --- 5 refreshing ---------------------------------------------------------------------------------------------------
def net(D, k, A, B, p, L):
    e = min(D, expiry(A, B, p, L))
    return (quad(lambda a: news_worth(A, B, p, L, a), 0, e, epsabs=1e-13, epsrel=1e-12)[0] - k) / D


def best_refresh(k, A, B, p, L):
    """Best interval and net gain; (inf, 0) if no interval pays."""
    e = expiry(A, B, p, L)
    top = e if np.isfinite(e) else 60.0 / L
    f = lambda D: news_worth(A, B, p, L, D) - net(D, k, A, B, p, L)
    if net(top, k, A, B, p, L) <= 0:
        return inf, 0.0
    D = brentq(f, 1e-9 * top, top, xtol=1e-14 * top)
    return D, net(D, k, A, B, p, L)


# --- 6 agreement ----------------------------------------------------------------------------------------------------
def agreement_worth(n, g, b, a):
    """Per member, at the barrier a: keeping it less sharing out the store now."""
    return (n * g / b - a) / n


def agreement_expiry(n, g, b, a, M):
    """Oldest news about each other that keeps the agreement when one can take at speed M at most (inf: needs no news; 0: never holds)."""
    if a <= g / b:
        return inf
    return max(n * agreement_worth(n, g, b, a) / ((n - 1) * M), 0.0)


def breaking_gain(n, g, b, a, M, age):
    """What one gains by taking unseen for `age` and then sharing out the rest, against keeping the agreement."""
    G = min(M * age, a)
    return G + (a - G) / n - g / b
