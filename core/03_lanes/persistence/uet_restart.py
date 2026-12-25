"""Wave RS1 (paper 1): when can what has ended start again, and when not?

Question. Premise 3 says a system ends when its usable energy runs out. The Philae lander went dark and woke 161 days later; a heart
left too long without blood does not. What decides? Raised by the AI in the search for one system with all six premises; the author said to go on.

Physics first. A thing that runs has two parts: the energy it runs on (F) and the form that lets it take energy in (b, the share of its
ability that is left). When F runs out the running stops at once. The form does not vanish with it; it falls apart at its own rate k.
Something new has to come from outside, and most things need part of their energy to get energy: a fire must be hot to free its fuel, a
lander must power its computer before it can charge. Guess made before the calculation: it can start again as long as the form still stands.
That is only half right: the push must also be strong enough, and an older form needs a larger push.

Model [AI choice, the simplest with both parts]
    dF/dt = u + S b F/(F + K) - p      F >= 0, u push from outside, S b best intake, p burn while it runs
    db/dt = -k b + r                   r repair, which costs c per unit; k = 0 for a thing that rests like a stone

Results [AI derivation; core/05_tests/physics/test_restart.py]
E1. Without a push it stays off, however much supply there is around it. It keeps itself going only from F above F_c = p K / (S b - p).
E2. Lost for good (for this form) when b < p/S: no push makes it last. The time allowed is ln(S/p)/k. It depends on how much better the intake
    is than the need, and is without limit when k = 0. A thing that only just managed (S = p) has no time at all.
E3. With one push of size E the time allowed is shorter: ln[(S/p) E/(E + K)]/k. The older the form, the larger the push it needs.
E4. A push must be strong, not only long. Below u = p it never starts, whatever the total. Above that the energy needed falls with
    the strength, towards F_c. A trickle helps only if something else saves it up first.
E5. Repair at rest. For any way of spending a reserve R, the time until b = p/S is at most ln(S/p)/k + (R/c)/(k p/S), reached by letting the
    form fall and holding it at the edge. Keeping it whole from the start gives S/p times less from the reserve, but needs a smaller push.
E6. A group. If stopped members are lost at random at rate g and any one of them can start the rest, the last is lost after H_n/g on average, with
    H_n = 1 + 1/2 + ... + 1/n. More members add little (ten thousand give under ten times); what helps is a member that still runs.
E7. The balance needs no change. Over a stop, F0 + G >= p x (time running), not p x age: "still here" shows that it was fed only for the time it ran.
    Starting again is not going back: with F and b as before, everything taken in has been burnt and left outside.
So the end in premise 3 is the end of the running. It is final when the same premise has been met by the form. No new premise.

Field. Hidden life, metabolism that comes reversibly to a standstill: Keilin 1959, Clegg 2001. Spores that die when the ability to express genes falls
below a threshold, and need more glucose as they age: Maire and others 2020. Networks that stay dead after their links are restored until
one node is pushed hard enough: Sanhedrai and others 2022. Repair at rest outlasting a full stop: Johnson and others 2007. Time allowed without
blood flow taken as one over the metabolic rate: McCullough and others 1999. The threshold is that of any bistable system with positive
feedback. Each piece is known; the field already answers the question case by case. Gain if it only matches: premise 3 says what it does
not say, and one picture holds for landers, spores and hearts. Not UET-distinct.

Taken for granted: once it runs again, the form is kept up or repaired out of what it burns.
Left out: forms that are damaged by the restart itself (blood flowing back into a heart), forms made of parts with different k, a form that
is built anew from a template elsewhere (that is a new thing, not this one), and forming by chance (at most e^(-x/kT), wave SM1).
"""

from __future__ import annotations

import numpy as np


def intake(F, b, S, K):
    return S * b * F / (F + K)


def least_push(b, S, p, K):
    """F_c: energy above which it keeps itself going. Infinite when the form is too worn."""
    b = np.asarray(b, float)
    with np.errstate(divide="ignore"):
        return np.where(S * b > p, p * K / np.where(S * b > p, S * b - p, 1.0), np.inf)


def time_allowed(S, p, k, K=1.0, E=np.inf):
    """Longest stop after which a push of size E still starts it for good."""
    reach = 1.0 if np.isinf(E) else E / (E + K)
    margin = S / p * reach
    if margin <= 1:
        return 0.0
    return np.inf if k == 0 else np.log(margin) / k


def push_time(u, b, S, p, K):
    """Time a steady push u needs to lift F from 0 to F_c."""
    Fc = float(least_push(b, S, p, K))
    if u <= p or np.isinf(Fc):
        return np.inf
    A, D = u - p + S * b, (u - p) * K
    return Fc / A + (K - D / A) / A * np.log1p(A * Fc / D)


def push_energy(u, b, S, p, K):
    return u * push_time(u, b, S, p, K)


def longest_wait(S, p, k, R, c, hold=None):
    """Time until b = p/S with a reserve R spent on holding b at `hold` (at the edge p/S if not given)."""
    edge = p / S
    hold = edge if hold is None else hold
    return np.log(1 / edge) / k + (R / c) / (k * hold)


def last_of_group(n, g):
    return np.sum(1.0 / np.arange(1, n + 1)) / g


def run(F0, b0, push, repair, S, p, K, k, full, dt, steps):
    """Steps of the model with a store that holds at most `full`. push(t) is a power, repair(t) a rate of b.
    Returns F, b, running?, and sums: taken in, burnt, spilt."""
    F, b = np.empty(steps + 1), np.empty(steps + 1)
    on = np.zeros(steps, bool)
    F[0], b[0] = F0, b0
    taken = burnt = spilt = 0.0
    for i in range(steps):
        t = i * dt
        got = (push(t) + intake(F[i], b[i], S, K)) * dt
        use = min(p * dt, F[i] + got)
        new = F[i] + got - use
        over = max(new - full, 0.0)
        F[i + 1] = new - over
        b[i + 1] = b[i] * np.exp(-k * dt) + repair(t) * dt
        on[i] = use >= p * dt * (1 - 1e-12)
        taken, burnt, spilt = taken + got, burnt + use, spilt + over
    return F, b, on, taken, burnt, spilt
