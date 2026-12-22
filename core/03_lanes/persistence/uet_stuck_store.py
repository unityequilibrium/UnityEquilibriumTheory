"""Wave SK1 (core, statements 3 and 4 of core/UET_THEORY.md): store that is broken against store that is there but stuck.

Question (author, chat 2026-12-22, 'ตรง เขียนสมการ': stuck store still belongs to the system but does not keep it going until it
flows to where it is used). When does store get stuck although the path is open, how much of it can be used, and how is it told from breakage?

Physics first. Store sits in parts. Each part has a level mu(x) that rises with its filling x (voltage, height, pressure). Store flows
between parts only when their levels differ. Where mu is flat, parts can hold very different amounts at almost the same level: nothing
pushes the store back. All parts are used at the same time, so the emptiest one ends the use while others still hold store.

Setting. Two parts with shares m1 + m2 = 1 of the capacity, fillings x1 > x2, mean X = m1 x1 + m2 x2, spread D = x1 - x2:
    m1 dx1/dt = -m1 u + p - J,   m2 dx2/dt = -m2 u - p + J,   J = k (mu(x1) - mu(x2)),
u the pace of use (mean filling per time), k the path between the parts, p what drives store to the wrong part (an input, cause open).

Results [AI derivation; checked in core/05_tests/physics/test_stuck_store.py]
K1. Three kinds: capacity = usable + stuck + broken. Use that runs from 'some part full' to 'some part empty' gives 1 - (max - min), for any
    number of parts: stuck = spread. Store at hand without refilling: min x is reached at once, mean - min is stuck.
K2. dD/dt = (p - J)/(m1 m2). Near an even filling the spread relaxes in tau = m1 m2/(k mu'(X)): D -> p/(k mu'), rising at first as
    p t/(m1 m2) whatever the slope, then levelling off. Three cases: mu' > 0 heals, mu' = 0 keeps every spread, mu' < 0 pulls apart by itself.
K3. In use that sweeps a window [a, b] evenly, the mean slope is (mu(b) - mu(a))/(b - a), so only the levels at the two ends count.
    Healing in a window is the healing at that slope; a window inside a flat stretch does not heal, one that reaches a steep end does.
K4. Energy. E = m1 e(x1) + m2 e(x2), e' = mu. Being uneven costs W = E - e(X) >= 0 when mu rises, about m1 m2 mu' D^2/2; levelling
    turns k (mu1 - mu2)^2 >= 0 into heat per time. Flat: W = 0, no energy is lost by being stuck and none is there to undo it.
K5. Pace. Drawing at pace u from fillings (X, D0) with constant slope, the used store R ends when the poorer part is empty:
        X - R = m1 D0 exp(-R/(u tau)).
    Fast (u tau >> X): only the poorer part's filling. Slow: all of X. The same store gives less to who burns it faster.
K6. A part A that lives on the path needs P_A - S_A <= k (mu(x1) - mu(0)): the path of JM1 carries at most k times the level difference,
    K_in = k (mu(x1) - mu(0)) however open it is. Flat levels are a fourth way to jam: open path, no push.
K7. Telling them apart. Broken store never decreases. So a loss that later falls from L to L' held at least L - L' of stuck store at that
    moment, whatever moves it, as long as nothing is added from outside; what rest at a steep place does not bring back is broken or not
    yet back.

Field. All pieces are known: diffusion in a chemical potential and spinodal separation for mu' < 0 (Cahn, Hilliard), balancing currents of
cells in parallel, reversible against irreversible capacity loss. The battery case is Spingler, Naumann, Jossen 2020
(10.1149/1945-7111/ab7900, read): they propose the steep ends of the voltage curve as what re-levels the lithium. What is added: the link to
the survival threshold for every part (JM1), and the bound K7 for the store account. Not UET-distinct.

Left out: what drives p (the authors of the battery case have hypotheses only), hysteresis of mu, many parts in a row with distance, parts
that need different amounts, stuck store that turns into breakage (possible: they saw signs of metal deposits where charge piled up).
Mapping of parts and levels to a real system is AI_FROM_FIELD.
"""

from __future__ import annotations

from math import exp

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


# --- K1: how much can be used ----------------------------------------------------------------------------------------
def usable(x):
    """Capacity between 'some part full' and 'some part empty' when all parts are drawn alike."""
    return 1.0 - (np.max(x) - np.min(x))


def swing(x):
    """The same, by doing it: fill all parts alike until one is full, then draw until one is empty."""
    x = np.asarray(x, float)
    full = x + (1.0 - x.max())
    return float(full.min())


# --- K2, K3: how the spread moves ------------------------------------------------------------------------------------
def heal_time(m1, k, slope):
    """tau; infinite on a flat level, negative where the store pulls apart."""
    return m1 * (1 - m1) / (k * slope) if slope != 0 else float("inf")


def window_slope(mu, a, b):
    return (mu(b) - mu(a)) / (b - a)


def spread(t, push, m1, k, slope, d0=0.0):
    """D(t) for a constant slope and push."""
    grow, tau = push / (m1 * (1 - m1)), heal_time(m1, k, slope)
    if np.isinf(tau):
        return d0 + grow * np.asarray(t, float)
    return d0 * np.exp(-np.asarray(t, float) / tau) - grow * tau * np.expm1(-np.asarray(t, float) / tau)


def run(mu, x1, x2, m1, k, t, push=0.0, use=0.0):
    """Fillings (x1, x2) at times t from the two equations; use = pace u, a number or a function of time."""
    u = use if callable(use) else (lambda s: use)

    def rhs(s, x):
        net = push - k * (mu(x[0]) - mu(x[1]))
        return [-u(s) + net / m1, -u(s) - net / (1 - m1)]

    return solve_ivp(rhs, (0, t[-1]), [x1, x2], t_eval=t, rtol=1e-10, atol=1e-12, max_step=t[-1] / 200).y


# --- K4: energy ------------------------------------------------------------------------------------------------------
def uneven_energy(energy, x1, x2, m1):
    return m1 * energy(x1) + (1 - m1) * energy(x2) - energy(m1 * x1 + (1 - m1) * x2)


# --- K5: pace --------------------------------------------------------------------------------------------------------
def used_store(mean, d0, m1, pace, tau):
    """R of K5 for x1 > x2 >= 0: root of X - R = m1 D0 exp(-R/(u tau))."""
    poor = mean - m1 * d0
    if poor <= 0:
        return 0.0
    return brentq(lambda r: mean - r - m1 * d0 * exp(-r / (pace * tau)), poor, mean, xtol=1e-14)


def used_store_by_running(mu, x1, x2, m1, k, pace):
    """The same for any level curve, by drawing until one part is empty."""
    def rhs(_, x):
        j = k * (mu(x[0]) - mu(x[1]))
        return [-pace - j / m1, -pace + j / (1 - m1)]

    def empty(_, x):
        return min(x)

    empty.terminal, empty.direction = True, -1
    out = solve_ivp(rhs, (0, 2 / pace), [x1, x2], events=empty, rtol=1e-10, atol=1e-13, max_step=0.01 / pace)
    return float(pace * out.t_events[0][0])


# --- K6: what an open path can carry ---------------------------------------------------------------------------------
def carries_at_most(mu, k, x1):
    return k * (mu(x1) - mu(0.0))


def resting_fill(mu, k, x1, need):
    """Filling of a part that burns `need` more than its own intake, fed from a part kept at x1; None if it runs empty."""
    if need > carries_at_most(mu, k, x1):
        return None
    return brentq(lambda x: k * (mu(x1) - mu(x)) - need, 0.0, x1, xtol=1e-14)


# --- K7: telling them apart ------------------------------------------------------------------------------------------
def stuck_at_least(loss):
    """Lower bound of the stuck store at every reading of a loss curve: the loss there minus the smallest later one."""
    loss = np.asarray(loss, float)
    return loss - np.minimum.accumulate(loss[::-1])[::-1]


def main():
    """A look at numbers seen before (T059 files; Spingler et al. 2020, text and Table III). Exploration, not a test."""
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import t059_battery_windows as t59

    _, points, _ = t59.load(t59._files())
    for p, (days, loss) in points.items():
        s = stuck_at_least(loss)
        i = int(np.argmax(s))
        print(f"T059 mean charge {p[0]} %, depth {p[1]} %: stuck at least {s[i]:.1f} of {loss[i]:.1f} points lost at day {days[i]:.0f}")
    print(f"held empty for 35 days, 83 -> 98 % (their text): stuck at least {98 - 83} of {100 - 83} points; after full use, 95 -> 96.5 %: "
          f"at least {96.5 - 95} of {100 - 95}")
    q = np.array([2.61, 2.77, 2.88, 2.91, 2.92, 2.92])  # Ah at 0, 3, ... 15 days held empty; new cell 2.96
    day = 3.0 * np.arange(6)
    best = min(((np.sum((q - (end - (end - a) * np.exp(-day / tau))) ** 2), tau, end)
                for tau in np.arange(0.5, 12, 0.05) for end in np.arange(2.90, 2.97, 0.002) for a in (2.60, 2.61, 2.62)))
    print(f"return while held empty, one relaxation time: tau = {best[1]:.1f} d, end {best[2]:.2f} Ah, rms miss {np.sqrt(best[0] / 6):.3f} Ah")


if __name__ == "__main__":
    main()
