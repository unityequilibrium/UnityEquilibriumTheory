"""Wave PW1 (theory question before paper 1): the paths of a system are stores too, built by what they carry.

Question (author, 2026-12-22): the main store law takes the intake and the burn as functions of the store alone, but a real system
rearranges itself. How do intake and burn change when the system does it, with nobody giving orders? The author agreed to the rule in
words before this code ("เขียนเลย"): the way that is easy in the present setting gets used; what is used grows or leaks less, and the
building is paid first; what is not used fades at its own pace; some ways are kept ready; a starved way may eat the rest of the system.

Physics. Path i holds a store x_i (what it is made of). Carrying J_i through it loses D_i = J_i^2 / C_i with C_i = a_i x_i^s; a_i is how
easy the path is in the present setting. The path spends beta D_i on building, of which the share eta stays as x_i; x_i fades at the rate
k_i into heat. Paths between the same two ends share the need J in proportion to C_i.

    dx_i/dt = b D_i - k_i x_i,   b = eta beta;      burn drawn from the main store  P = P0 + (1 + beta) sum D_i.

Field (it has answered the neighbouring questions). Least cost of a vessel: Murray 1926. Conductance fed by flow and fading without it:
Tero, Kobayashi and Nakagaki 2007 (slime mould); Hu and Cai 2013 (local rule that lowers the energy of the network; library abstract and
papers that use it read, the letter itself not opened). Loops against trees with the cost exponent: a phase transition is known there.
Mapping of x, s, beta, eta, k to organs, nerves or microbes: AI, not tested. Gain if it only matches: P is no longer a guess in the
store law, and the same law holds for the system and for its parts.

Results [AI derivation; checked in core/05_tests/physics/test_path_stores.py]
1. Account: what is drawn = heat + growth of the paths, on every run.
2. One path: x^(1+s) goes to b J^2/(a k) as exp(-(1+s) k t). Building and fading have one clock.
3. Same need, practice: the burn falls. A need raised q times costs q^2 at once and q^(2/(1+s)) in the end, so the cost of the new task
   falls by q^(2s/(1+s)) while the path is built. A path that cannot be rebuilt stays at q^2.
4. Least burn for a steady need: beta = s, spend s times the carrying loss on building. The least is flat: with s = 1, twice the right
   spending costs 6 % more, and P/P_least = (1 + beta)/(1 + s) (s/beta)^(s/(1+s)).
5. Several paths, no orders: E = J^2/sum C + sum (s k_i/b) x_i never rises, dE/dt = - sum (s/(b x_i)) (dx_i/dt)^2. For beta = s, E is the
   long-run burn itself.
6. s < 1: all paths stay, x_i ~ (a_i/k_i)^(1/(1-s)). s > 1: one path stays, and a newcomer, however easy, gets in only above
   x_2/x_1 = (a_1 k_2/(a_2 k_1))^(1/(s-1)). s = 1: the largest a/k wins, whatever the start. History binds only for s > 1.
7. Keeping an idle path ready for a time t costs x/eta (u - 1 + e^-u), u = k t, more than letting it fade and building it again: always
   more. So a path is kept to be in time, never to save energy.
8. A path that lives (own burn p, food phi J) needs J >= p/phi; below it the system pays p - phi J.

Not fixed by the theory: a, s, beta, eta, k, and which paths are kept ready. Where it fails: loss quadratic in the flow, paths side by
side only (no network), a steady or stepwise need, no signal that switches building on (python hearts answer to a signal in the blood),
no wear from overuse, nothing given back to the main store when a path fades (a fasting body does get some back), one clock for building
and fading. It does not rescue T018, T027, T030 or T036: those stay FAILED. Not UET-distinct.
"""

from __future__ import annotations

from math import expm1

import numpy as np


def conductance(x, a, s):
    """How easily each path carries: a x^s."""
    return np.asarray(a, float) * np.asarray(x, float) ** s


def carried(J, C):
    """Paths between the same two ends share the need in proportion to how easily they carry."""
    return J * C / C.sum()


def loss(J, x, a, s):
    """Loss of each path, J_i^2/C_i."""
    C = conductance(x, a, s)
    return J**2 * C / C.sum() ** 2


def burn(J, x, a, s, beta, P0=0.0):
    """What the main store pays now: base, carrying and building. This is the P of the store law."""
    return P0 + (1 + beta) * loss(J, x, a, s).sum()


def dxdt(J, x, a, s, beta, eta, k):
    return eta * beta * loss(J, x, a, s) - np.asarray(k, float) * x


def run(x0, J, a, s, beta, eta, k, dt, steps, F0=0.0, S=0.0, P0=0.0):
    """Paths and main store together (RK4). J is a number or a function of time. Returns t, x, F, drawn, heat."""
    need = J if callable(J) else (lambda t: J)
    x0 = np.asarray(x0, float)
    n = len(x0)

    def rate(t, y):
        x, j = y[:n], need(t)
        D = loss(j, x, a, s).sum()
        P = P0 + (1 + beta) * D
        heat = P0 + D + (1 - eta) * beta * D + (np.asarray(k, float) * x).sum()
        return np.concatenate([dxdt(j, x, a, s, beta, eta, k), [S - P, P, heat]])

    y = np.concatenate([x0, [F0, 0.0, 0.0]])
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
    return {"t": dt * np.arange(steps + 1), "x": y[:, :n], "F": y[:, n], "drawn": y[:, n + 1], "heat": y[:, n + 2]}


def one_path(t, x0, J, a, s, beta, eta, k):
    """Closed form for one path under a steady need."""
    end = eta * beta * J**2 / (a * k)
    return (end + (x0 ** (1 + s) - end) * np.exp(-(1 + s) * k * np.asarray(t, float))) ** (1 / (1 + s))


def steady_burn(J, a, s, beta, eta, k):
    """Carrying and building in the end, one path."""
    x = (eta * beta * J**2 / (a * k)) ** (1 / (1 + s))
    return (1 + beta) * J**2 / (a * x**s)


def over_least(beta, s):
    """Steady burn over the least one; 1 at beta = s."""
    return (1 + beta) / (1 + s) * (s / beta) ** (s / (1 + s))


def practice_gain(q, s):
    """Cost of a task q times larger, on the first day over the cost in the end."""
    return q ** (2 * s / (1 + s))


def falling(J, x, a, s, beta, eta, k):
    """The quantity that never rises: J^2/sum C + sum (s k_i/b) x_i."""
    return J**2 / conductance(x, a, s).sum() + (s * np.asarray(k, float) / (eta * beta) * np.asarray(x, float)).sum()


def shares(a, k, s):
    """End shares of the built store for s < 1."""
    w = (np.asarray(a, float) / np.asarray(k, float)) ** (1 / (1 - s))
    return w / w.sum()


def newcomer_needs(a1, k1, a2, k2, s):
    """Smallest x_2/x_1 with which path 2 starts to grow beside a settled path 1 (s > 1)."""
    return (a1 * k2 / (a2 * k1)) ** (1 / (s - 1))


def extra_for_readiness(x, eta, k, t):
    """Energy spent on keeping an idle path for a time t beyond letting it fade and building it again."""
    return x / eta * (k * t + expm1(-k * t))


def living_path_draw(J, phi, p):
    """What a living path with own burn p takes from the system when its food phi J runs short."""
    return max(p - phi * J, 0.0)


if __name__ == "__main__":
    print("spending 2x and 5x the best, s = 1:", over_least(2, 1), over_least(5, 1))
    print("a task twice as large, s = 1: cost falls by", practice_gain(2, 1))
    print("idle for one clock, share of x/eta:", extra_for_readiness(1, 1, 1, 1))
