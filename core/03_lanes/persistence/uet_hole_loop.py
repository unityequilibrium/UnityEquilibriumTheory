"""Wave HL1 (topic 0.2 -> core): the hole-cluster loop written in the one store law (C_L3_ONE_STORE).

Question (author 2026-12-07: "เขียนวงจรเป็นสมการคลัง", then "คำนวณเลย"; the mapping is an AI choice). The topic 0.2
waves of 2026-12-07 (JL1, T045, JF1, PT1, CF1, CD1, LS1, PB1, SC1-FD1) each wrote their own piece of one loop: hot
gas radiates, some of it condenses, cold gas feeds the hole, the jet heats the hot gas. This wave writes the loop with
the flow of uet_one_store (dF/dt = inflow - burn - draw + transfers; the heat-engine intake and hits are not used)
and asks what the loop itself fixes that the pieces did not.
Field: self-regulated cold-gas (precipitation) feedback (Gaspari et al. 2012; Li & Bryan 2014; Prasad, Sharma & Babul
2015; Voit et al. 2015 [recall]) with cycles in simulations and a floor of t_cool/t_ff near 10 in data [recall].
Not UET-distinct. Mapping (atmosphere entropy, cold gas and hole spin as stores): AI. Black holes and radiation were
outside OS1's stated scope; here they enter only as a burn (radiation) and a store with a draw (spin).

Stores [AI derivation; AI choices marked]. Core gas held at fixed pressure (AI choice): sigma = ln(K / K_s),
energy above the steady state E_th sigma with E_th the enthalpy, so t_E = E_th / L_s = (5/3) t_cool. Free-free
cooling at fixed pressure: L = L_s e^(-0.9 sigma), t_cool / t_ff = x = x_s e^(0.9 sigma).
    hot store   d sigma/dt = [P(t) - L(sigma)] / (L_s t_E)                         (inflow P, burn L)
    cold store  dc/dt = [s(x) / s(x_s) - c] / t_c                                    (inflow, burn + draw)
    hole        P(t) = L_s c(t - delay)  (+ spin draw: dS/dt = -P_spin)                (transfer to hot store)
with condensation share s(x) = 1 / (1 + (x / x*)^n) (threshold x* from SC1-FD1, steepness n unknown: scanned),
t_c = 1 / (1/t_sf + 1/t_acc) and the delay (fall, disc, bubble rise) as a chain of k stages of mean tau.
Results [checked in core/05_tests/physics/test_hole_loop.py]
1. Steady state: P = L (the T045 balance), and s(x_s) = f, the share of the cooling gas the hole must take with the
   losses (CF1's f, times 1 + t_acc / t_sf). The spin store alone drains as the OS1 draw: JL1's half time.
2. Pinning: x_s = x* ((1 - f) / f)^(1/n): the loop holds the core above the threshold by a factor set by how sharply
   condensation switches on, not by the heating or cooling rates. CF1 median f = 2.6e-3 (eta = 0.1): x_s / x* =
   4.4, 1.8, 1.35 for n = 4, 10, 20; with a MAD jet (f = 1.9e-4) 8.5, 2.4, 1.5.
3. Stability: without the loop the core at fixed pressure runs away (heated gas cools less), rate 0.9 / t_E. Linear:
   (s - 0.9/t_E)(1 + s t_c)(1 + s tau/k)^k + G / t_E = 0, loop gain G = 0.9 n (1 - f). The loop holds only if
   G > 0.9, i.e. n (1 - f) > 1, and the delay is short enough; past the critical delay it oscillates. With
   t_c = 0.1 t_cool and f = 2.6e-3: n = 2, 4, 10, 20 tolerate delays of 1.04, 0.55, 0.21, 0.10 t_cool, and the cycle
   at onset lasts 6.9, 3.1, 1.3, 0.76 t_cool.
4. Trade-off: a sharp switch holds the core close to the threshold but tolerates only a short delay. The closest a
   steady loop can sit is x_s / x* = 1.35, 2.3, 17 for delays of 0.1, 0.3, 1 t_cool (f = 2.6e-3; 1.5, 3.3, 62 with a
   MAD jet). A delay of a few t_ff (fall, disc, bubble rise) is ~0.3 t_cool at x ~ 10.
   Inference (not computed against data): if the observed floor t_cool/t_ff ~ 10 is a steady pinned state, the
   condensation threshold itself is about 10 / 2.3 ~ 4 or lower; if the threshold is ~10, the loop must cycle, as
   simulations show. Which one holds is a data question (duty cycle against t_cool/t_ff).
Numbers: topics/0.2_Black_Hole_Physics/Result/hl1_hole_loop_2026-12-07.json (script
core/03_lanes/persistence/hl1_hole_loop_scan.py).

Where it fails: one zone at fixed pressure; the share switch s(x) and its steepness are forms, not derived; heating
efficiency 1; delay as a chain; no spin-up by accretion; hot (Bondi) income left out (JF1: it pays in 3 of 20).
"""

from __future__ import annotations

from math import exp, log, pi

import numpy as np
from numpy.polynomial import polynomial as P
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

import uet_one_store as os1

A_COOL = 0.9  # d ln L / d sigma (free-free at fixed pressure), also d ln x / d sigma


def share(x, xstar, n):
    return 1.0 / (1.0 + (x / xstar) ** n)


def pinned_ratio(f, n):
    """Result 2: x_s / x*."""
    return ((1.0 - f) / f) ** (1.0 / n)


def loop_gain(f, n):
    """G = -d ln s / d sigma at the steady state."""
    return A_COOL * n * (1.0 - f)


def rhs(t, y, f, n, t_e, t_c, tau, k):
    """State: sigma, c, then k delay stages; time in units of t_cool."""
    sig, c, stages = y[0], y[1], y[2:]
    x_rel = pinned_ratio(f, n) * exp(A_COOL * sig)  # x / x*
    p_in = stages[-1] if k > 0 else c
    d_sig = os1.flow(np.array([sig]), 0.0, lambda F: 0 * F, lambda F: np.exp(-A_COOL * F), inflow=p_in)[0] / t_e
    d_c = os1.flow(np.array([c]), 0.0, lambda F: 0 * F, lambda F: F, inflow=share(x_rel, 1.0, n) / f)[0] / t_c
    d_st = []
    prev = c
    for st in stages:
        d_st.append((prev - st) * k / tau)
        prev = st
    return [d_sig, d_c, *d_st]


def char_poly(G, t_e, t_c, tau, k):
    """Result 3: coefficients (ascending) of (s - 0.9/t_e)(1 + s t_c)(1 + s tau/k)^k + G/t_e."""
    p = P.polymul([-A_COOL / t_e, 1.0], [1.0, t_c])
    for _ in range(k):
        p = P.polymul(p, [1.0, tau / k])
    p = np.array(p, float)
    p[0] += G / t_e
    return p


def linear_matrix(G, t_e, t_c, tau, k):
    """The loop linearised about its steady state (sigma, c, k stages); its eigenvalues are the roots of char_poly."""
    m = np.zeros((k + 2, k + 2))
    m[0, 0] = A_COOL / t_e
    m[0, k + 1 if k > 0 else 1] += 1.0 / t_e
    m[1, 0], m[1, 1] = -G / t_c, -1.0 / t_c
    for i in range(k):
        m[2 + i, 2 + i] = -k / tau
        m[2 + i, 1 if i == 0 else 1 + i] = k / tau
    return m


def growth(G, t_e, t_c, tau, k):
    """Largest Re s of the linear loop and its |Im s| (eigenvalues; better conditioned than polynomial roots)."""
    r = np.linalg.eigvals(linear_matrix(G, t_e, t_c, tau, k))
    j = np.argmax(r.real)
    return float(r[j].real), float(abs(r[j].imag))


def critical_delay(G, t_e, t_c, k, hi=50.0):
    """Delay at which the loop starts to oscillate; None if stable up to `hi` or unstable at no delay."""
    g = lambda tau: growth(G, t_e, t_c, tau, k)[0]  # noqa: E731
    if g(1e-6) >= 0.0:
        return None
    if g(hi) < 0.0:
        return None
    return brentq(g, 1e-6, hi, xtol=1e-6)


def pure_delay_critical(a, b):
    """x' = a x - b x(t - tau): stable for b > a and tau < arccos(a/b) / sqrt(b^2 - a^2)."""
    w = (b * b - a * a) ** 0.5
    return float(np.arccos(a / b) / w), 2 * pi / w


def drain_time(store, draw):
    """Time for a store with a constant draw (OS1 flow, no intake) to fall by `store`."""
    sol = solve_ivp(lambda t, y: os1.flow(np.array(y), 0.0, lambda F: 0 * F, lambda F: 0 * F, draw=draw),
                    (0.0, 10.0 * store / draw), [store], events=lambda t, y: y[0], rtol=1e-10, atol=1e-12)
    return float(sol.t_events[0][0])


def max_steepness(tau, f, t_e=5.0 / 3.0, t_c=0.1, k=40, hi=200.0):
    """Largest switch steepness n for which the loop is still steady at delay tau (time in t_cool)."""
    g = lambda n: growth(loop_gain(f, n), t_e, t_c, tau, k)[0]  # noqa: E731
    lo = 1.0 / (1.0 - f) + 1e-3
    if g(lo) >= 0.0:
        return None
    if g(hi) < 0.0:
        return hi
    return brentq(g, lo, hi, xtol=1e-4)
