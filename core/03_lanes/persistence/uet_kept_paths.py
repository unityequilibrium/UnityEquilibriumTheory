"""Wave PW3 (theory question before paper 1): paths that are kept while they are idle, paid from the main store.

Question (author, 2026-12-23, "แก้เลย"): PW2 stops building a way in when no food passes, and is far too slow for real guts (field map
LITERATURE_MAP_ORGANS_THAT_FOLLOW_USE_2026-12-23.md): a fasting body goes on building them from its store. "Some ways are kept ready" was
in the rule agreed in words and was left out of the equation. What changes when it is put in?

Physics. A path holds a store x that breaks down at the rate k. It is built by its own use, B x^p, and by the main store, which pays
k m/eta all the time so that at least m stays. PW1 and PW2 become one equation:

    dx/dt = B x^p + k m - k x,      p = s,  B = eta beta a R       for a way in (PW2),
                                    p = -s, B = eta beta J^2/a     for a carrying path under a given need (PW1).

Field (it has answered the neighbouring questions). Tissue as making against breaking down is standard in protein metabolism; von
Bertalanffy's growth law with a constant source; organs kept or let go: optimal organ size (van Gils and others). Mapping to guts or
gizzards: AI; the term m was added after seeing numbers from rats and frogs, so those are no evidence for it. Gain if it only matches: one
equation for both sides, and a way to tell from loss and return which side an organ is on.

Results [AI derivation; checked in core/05_tests/physics/test_kept_paths.py]. x_e: end size in use; w = 1 - m/x_e: part of it built by use.
1. Idle: x = m + (x0 - m) e^(-k t). The loss starts at the true clock k and stops at m.
2. m = 0 gives PW1 and PW2 back. With the store paid for, the energy account closes.
3. Return near the end runs at k (1 - p w). A way in (0 < p <= 1) comes back slower than the loss clock, a carrying path (p < 0) faster.
4. No free number for a way in: the gap 1 - x/x_e after a time t of return lies between (1 - f) e^(-k t) and (1 - f) e^(-k t m/x_e), f the size
   at the start over x_e. For a carrying path it lies below (1 - f) e^(-k t).
5. p = 1 below R*: PW2 lets the way in vanish, here it stays at m/(1 - R/R*); on a shared pool the losers stay too, as long as
   they are paid, and a loser paid enough eats the pool below the need of the better way in and drives that one out.
6. p > 1: under m_c = (1 - 1/p) (k/(p B))^(1/(p-1)) a small way in stays small although a large one would hold; above m_c it always grows.
7. How much to keep. A famine of length T and the return of food cost the store P T + k m T/eta + the shortfall until intake covers the
   burn. The best m is largest for a famine of a few 1/k, smaller or zero for a short one (the old way in is still there), and falls
   as T^(-1/p) for long ones (0 < p < 1). It is worth much only when the system lives near its limit and spends little on building: the best
   kept part went from below 1 % to 69 % of full size over the values tried. PW1 said that keeping never pays; that counted building
   only, not the burn while waiting.

Not fixed by the theory: B, p, k, m, eta and who sets m. Where it fails: m constant although the store runs down (rats go on losing slowly),
growth by swelling (pythons), no signal, no limit to handling, one path. No data here; T018, T027, T030, T036 stay FAILED. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np


def dxdt(x, B, p, k, m):
    return B * x**p + k * (m - x)


def run(x0, B, p, k, m, dt, steps):
    """Size against time (RK4). B may be a function of time."""
    use = B if callable(B) else (lambda t: B)
    x = np.asarray(x0, float)
    out = [x]
    for i in range(steps):
        t = i * dt
        k1 = dxdt(x, use(t), p, k, m)
        k2 = dxdt(x + dt / 2 * k1, use(t + dt / 2), p, k, m)
        k3 = dxdt(x + dt / 2 * k2, use(t + dt / 2), p, k, m)
        k4 = dxdt(x + dt * k3, use(t + dt), p, k, m)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out.append(x)
    return np.array(out)


def idle(t, x0, k, m):
    """Closed form without use."""
    return m + (x0 - m) * np.exp(-k * np.asarray(t, float))


def end_size(B, p, k, m):
    """End size in use for p < 1 (the only one). Bisection in the logarithm."""
    lo = np.maximum(m, (B / k) ** (1 / (1 - p)))
    lo, hi = (np.minimum(m, lo) if p < 0 else lo) + 1e-300, 2 * (lo + m)
    for _ in range(200):
        mid = np.sqrt(lo * hi)
        up = dxdt(mid, B, p, k, m) > 0
        lo, hi = np.where(up, mid, lo), np.where(up, hi, mid)
    return np.sqrt(lo * hi)


def return_clock(B, p, k, m):
    """Rate at which the last of the gap closes: k (1 - p w)."""
    return k * (1 - p * (1 - m / end_size(B, p, k, m)))


def gap_bounds(t, f, kept, k):
    """Least and largest gap 1 - x/x_e of a way in after a time t of return; kept = m/x_e."""
    return (1 - f) * np.exp(-k * t), (1 - f) * np.exp(-k * kept * t)


def fold(B, p, k):
    """m_c for p > 1: kept above it, the way in always grows."""
    return (1 - 1 / p) * (k / (p * B)) ** (1 / (p - 1))


def account(x0, R, a, s, beta, eta, k, m, P, F0, dt, steps):
    """A way in with its main store: food in, heat, size, store. R a function of time."""

    def rate(t, y):
        x = y[0]
        G = a * x**s * R(t)
        return np.array([eta * beta * G + k * (m - x), (1 - beta) * G - P - k * m / eta, G,
                         (1 - eta) * beta * G + (1 - eta) * k * m / eta + k * x + P])

    y = np.array([x0, F0, 0.0, 0.0])
    out = [y]
    for i in range(steps):
        t = i * dt
        k1 = rate(t, y)
        k2 = rate(t + dt / 2, y + dt / 2 * k1)
        k3 = rate(t + dt / 2, y + dt / 2 * k2)
        k4 = rate(t + dt, y + dt * k3)
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out.append(y)
    y = np.array(out)
    return {"x": y[:, 0], "F": y[:, 1], "food": y[:, 2], "heat": y[:, 3]}


def store_for_famine(m, T, R, P, a, s, beta, eta, k, dt=0.01, longest=60.0):
    """Store used up by a famine of length T and by the shortfall after the food R is back, for each kept size m."""
    m = np.asarray(m, float)
    B = eta * beta * a * R
    x = idle(T, end_size(B, s, k, m), k, m)
    cost = P + k * m / eta
    need = cost * T
    short = np.maximum(cost - (1 - beta) * a * x**s * R, 0)
    for _ in range(int(longest / dt)):
        if not short.any():
            return need
        x = run(x, B, s, k, m, dt, 1)[-1]
        new = np.maximum(cost - (1 - beta) * a * x**s * R, 0)
        need, short = need + dt / 2 * (short + new), new
    return np.where(short > 0, np.inf, need)


if __name__ == "__main__":
    m = np.concatenate([[0.0], np.geomspace(1e-4, 0.95, 200)])
    for s, load, beta in ((0.5, 0.5, 0.5), (0.7, 0.95, 0.1)):
        R = 1 / (0.8 * beta)                                                # full size without upkeep is 1, clock 1
        for T in (0.5, 2, 8, 32):
            W = store_for_famine(m, T, R, load * (1 - beta) * R, 1.0, s, beta, 0.8, 1.0, dt=0.02)
            print(f"s {s}, burn {load} of intake, famine {T}: keep {m[W.argmin()]:.3f}, store saved {1 - W.min() / W[0]:.3f}")
