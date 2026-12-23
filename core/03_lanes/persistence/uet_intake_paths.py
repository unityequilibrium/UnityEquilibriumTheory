"""Wave PW2 (theory question before paper 1): the ways in are stores too, built from what they bring in.

Question (author, 2026-12-22/23, "ทำต่อ" after wave PW1): PW1 gave the burn P of the store law from paths that build themselves. The
intake c(F) R is still a rule written by hand. What does the same rule say about the ways by which a system takes its food?

Physics. A way in holds a store x (gut, root, crew of microbes). With food at the level R around it, it brings in G = a x^s R. The share
beta of G is spent on building, of which eta stays as x; x fades at the rate k into heat; the rest (1 - beta) G feeds the main store F.

    dx/dt = q G - k x,  q = eta beta;     dF/dt = (1 - beta) sum G - P;     food pool: dR/dt = S - sum G - l R.

So c of the store law is c = (1 - beta) a x^s: it follows what was eaten before, not the store F now.

Field (it has answered the neighbouring questions). dx/dt = A x^s - k x is von Bertalanffy's growth law (and West, Brown and Enquist);
s = 1 is Monod's chemostat and the lowest-R* rule of Tilman; the best share beta = s is the golden rule of saving (Phelps 1961) in the
growth model of Solow, found there for machines. Guts that follow the food are measured: birds need more than 1 to 2 days to enlarge the
gut before they can refuel (McWilliams and Karasov; abstracts read). Mapping of x to organs or microbes: AI, not tested. Gain if it only
matches: the two halves of the store law and the selection law of layer 3 come from one rule.

Results [AI derivation; checked in core/05_tests/physics/test_intake_paths.py]
1. Account: food given = heat + growth of the ways in + food left and lost + what reached the main store, on every run.
2. Steady food level, s < 1: x^(1-s) moves to q a R/k as exp(-(1-s) k t). Fading without food runs at k, so building up after a change
   is slower than fading by the factor 1/(1-s) near the end state.
3. Intake in the end goes as R^(1/(1-s)): twice the food brings more than twice the intake (s = 1/2: four times) if the level holds.
4. s = 1: dx/dt = x (q a R - k). This is the layer 3 law, with R* = k/(q a). Ways that share one pool: the lowest R* stays alone for s = 1,
   all stay for s < 1. PW1 had the same border for carrying paths. s > 1: a way in dies out below x_c = (k/(q a R))^(1/(s-1)).
5. Best share to build: beta = s when the food level is given. When the pool can be emptied it is beta = s e, e = l/(sum a x^s + l) the
   part of the food that escapes: the less escapes, the less is worth spending. PW1: beta = s times the loss. One rule on both sides.
6. After a famine the food is back and the system may still die. With the way in shrunk to x0 it needs a store of at least
   integral of (P - (1 - beta) a x^s R) until intake covers the burn. Two systems with the same F and the same food differ in fate.

Not fixed by the theory: a, s, beta, eta, k, P. Where it fails: no limit to handling (intake linear in R), one food, building starts with
no signal and no delay, building is paid even when the main store is low, nothing given back when a way in fades, burn P constant. It does
not rescue T018, T027, T030 or T036: those stay FAILED. Not UET-distinct.
"""

from __future__ import annotations

from math import inf, log

import numpy as np


def ease(x, a, s):
    """Part of the food level brought in per time: a x^s."""
    return np.asarray(a, float) * np.asarray(x, float) ** s


def run(x0, R, a, s, beta, eta, k, dt, steps, F0=0.0, P=0.0, S=None, l=0.0):
    """Ways in, main store and food together (RK4). S None: the food level R is held (number or function of time).
    Otherwise R is the starting pool, fed at S and leaking at l. Returns t, x, R, F, given, heat, lost, burnt."""
    x0, k = np.asarray(x0, float), np.asarray(k, float)
    n, held = len(x0), S is None
    level = R if callable(R) else (lambda t: R)

    def rate(t, y):
        x, r = y[:n], level(t) if held else y[n]
        G = ease(x, a, s) * r
        g = G.sum()
        dR = 0.0 if held else S - g - l * r
        heat = (1 - eta) * beta * g + (k * x).sum()
        return np.concatenate([eta * beta * G - k * x, [dR, (1 - beta) * g - P, g if held else S, heat, 0.0 if held else l * r]])

    y = np.concatenate([x0, [0.0 if held else R, F0, 0.0, 0.0, 0.0]])
    out = [y]
    for i in range(steps):
        t = i * dt
        k1 = rate(t, y)
        k2 = rate(t + dt / 2, y + dt / 2 * k1)
        k3 = rate(t + dt / 2, y + dt / 2 * k2)
        k4 = rate(t + dt, y + dt * k3)
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out.append(y)
    y, t = np.array(out), dt * np.arange(steps + 1)
    r = np.array([level(v) for v in t]) if held else y[:, n]
    return {"t": t, "x": y[:, :n], "R": r, "F": y[:, n + 1], "given": y[:, n + 2], "heat": y[:, n + 3], "lost": y[:, n + 4], "burnt": P * t}


def one_way(t, x0, R, a, s, beta, eta, k):
    """Closed form for one way in at a steady food level, s not 1."""
    end = eta * beta * a * R / k
    return (end + (x0 ** (1 - s) - end) * np.exp(-(1 - s) * k * np.asarray(t, float))) ** (1 / (1 - s))


def steady_size(R, a, s, beta, eta, k):
    """End size at a steady food level (s < 1); for s > 1 the size below which the way in dies out."""
    return (eta * beta * a * R / k) ** (1 / (1 - s))


def food_needed(a, beta, eta, k):
    """R* for s = 1: the food level that only just keeps a way in."""
    return k / (eta * beta * a)


def net_intake(R, a, s, beta, eta, k):
    """What reaches the main store in the end at a steady food level."""
    return (1 - beta) * a * steady_size(R, a, s, beta, eta, k) ** s * R


def pool_end(S, l, a, s, beta, eta, k):
    """End state of one way in on a fed pool (s < 1): size, food level, net intake. Bisection on the size."""
    lo, hi = 0.0, eta * beta * S / k
    for _ in range(200):
        x = (lo + hi) / 2
        u = ease(x, a, s)
        lo, hi = (x, hi) if eta * beta * S * u / (u + l) > k * x else (lo, x)
    return x, S / (u + l), (1 - beta) * S * u / (u + l)


def time_to_cover(x0, R, P, a, s, beta, eta, k):
    """Time until intake covers the burn P at a steady food level (s < 1); inf if it never does."""
    need = (P / ((1 - beta) * a * R)) ** ((1 - s) / s)
    end, start = eta * beta * a * R / k, x0 ** (1 - s)
    if start >= need:
        return 0.0
    return log((end - start) / (end - need)) / ((1 - s) * k) if end > need else inf


def store_to_come_back(x0, R, P, a, s, beta, eta, k, n=4000):
    """Least main store with which a system whose way in shrank to x0 lives through the return of the food (Simpson)."""
    T = time_to_cover(x0, R, P, a, s, beta, eta, k)
    if T == 0 or T == inf:
        return T
    t = np.linspace(0, T, 2 * n + 1)
    f = P - (1 - beta) * ease(one_way(t, x0, R, a, s, beta, eta, k), a, s) * R
    return T / (6 * n) * (f[0] + f[-1] + 4 * f[1::2].sum() + 2 * f[2:-1:2].sum())


if __name__ == "__main__":
    q = dict(a=1.0, s=0.5, beta=0.5, eta=0.8, k=0.4)
    full = steady_size(2.0, **q)
    P = 0.8 * net_intake(2.0, **q)
    print("intake for twice the food:", net_intake(4.0, **q) / net_intake(2.0, **q))
    for f in (1.0, 0.5, 0.1):
        print("way in at", f, "of full size: store needed, in days of burn", store_to_come_back(f * full, 2.0, P, **q) / P)
