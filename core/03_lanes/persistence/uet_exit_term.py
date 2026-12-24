"""Wave SW4: the exit from the cycle window (L -> dithering -> H) as a store-law term.

Question (owner chose "Test the exit term", 2026-12-17): SW3 (C_SW3_CYCLE_TERM) gives cycles once heating
passes a Hopf point, but they never end, while tokamaks leave the dithering window for a steady H-mode at
higher power (LITERATURE_MAP_LH_DITHERING_2026-12-17.md). The field's exit term is the suppression of the
turbulence by the mean shear of the steepening gradient (Kim and Diamond 2003: a term -a3 N^2 E). Is that term
already inside the store law?

Physics in words: the turbulence grows on the gradient, but a very steep gradient also drives a sheared mean
flow that tears the turbulence apart. So the turbulence's growth first rises with the gradient and then falls:
too much of the resource hurts the consumer. When heating makes the unconsumed gradient so steep that the
turbulence cannot grow even on it, the turbulence dies, nothing drains the gradient, and the plasma stays in
the quiet, steep state: H-mode.

Model (SW3 with growth G(P) = g (P - P_c) - h P^2; AI choice of the quadratic, which is Kim-Diamond's form):
    dP/dt = (P0 - P)/tau - c E
    dE/dt = E (G(P) - inv_k E) - a V T(E),   T(E) = E/(1 + E/K)
    dV/dt = V (b T(E) - gamma)
In the store law this is a growth that falls at high resource, which SW1 already allows (any G). The
chemostat field calls it substrate inhibition (Andrews 1968, Haldane-type kinetics) [AI memory].

[AI derivation]
1. Quiet state (H-mode): E = V = 0, P = P0. Jacobian [[-1/tau, -c, 0], [0, G(P0), 0], [0, 0, -gamma]],
   eigenvalues -1/tau, G(P0), -gamma. It is stable exactly when G(P0) < 0: the turbulence cannot grow on the
   untouched gradient. With the quadratic, the exit supply is the upper root of g (P0 - P_c) = h P0^2.
2. Coexistence state: as SW3 with g (P* - P_c) replaced by G(P*): E* = T*/(1 - T*/K), T* = gamma/b,
   P* = P0 - c tau E*, V* = E* (G(P*) - inv_k E*)/(a T*). Its coefficients are SW3's with g -> G'(P*):
       A1 = 1/tau - D,  A2 = -D/tau + c G'(P*) E* + Q,  A3 = Q/tau,  D = a V (E/K)/(1 + E/K)^2 - inv_k E.
3. The window: entry at SW3's Hopf supply, exit at G(P0) = 0. h -> 0 recovers SW3 (no exit).
4. Near the exit G'(P*) < 0, so c G' E lowers A2; the gradient's own suppression slows the swing.

Nearest theory: Kim and Diamond 2003 L-I-H model; chemostat with substrate inhibition. What the action does NOT
fix: the forms and constants. Not UET-distinct. Store-law reading: the exit needs no new kind of term, only a
growth that peaks in the resource.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def growth(P, g, Pc, h):
    return g * (P - Pc) - h * P * P


def dgrowth(P, g, h):
    return g - 2.0 * h * P


def exit_supply(g, Pc, h):
    """Step 1: upper root of G(P0) = 0."""
    return (g + np.sqrt(g * g - 4.0 * h * g * Pc)) / (2.0 * h)


def quiet_jacobian(P0, tau, c, g, Pc, h, gamma):
    return np.array([[-1.0 / tau, -c, 0.0], [0.0, growth(P0, g, Pc, h), 0.0], [0.0, 0.0, -gamma]])


def fixed_point(P0, tau, c, g, Pc, h, inv_k, a, b, gamma, K):
    T = gamma / b
    E = T / (1.0 - T / K)
    P = P0 - c * tau * E
    V = E * (growth(P, g, Pc, h) - inv_k * E) / (a * T)
    return P, E, V


def jacobian(P, E, V, tau, c, g, Pc, h, inv_k, a, b, K):
    Tp = 1.0 / (1.0 + E / K) ** 2
    return np.array([[-1.0 / tau, -c, 0.0],
                     [dgrowth(P, g, h) * E, growth(P, g, Pc, h) - 2.0 * inv_k * E - a * V * Tp, -a * E / (1.0 + E / K)],
                     [0.0, b * V * Tp, 0.0]])


def char_coeffs(P, E, V, tau, c, g, h, inv_k, a, b, K):
    D = a * V * (E / K) / (1.0 + E / K) ** 2 - inv_k * E
    Q = a * b * V * (E / (1.0 + E / K)) / (1.0 + E / K) ** 2
    return 1.0 / tau - D, -D / tau + c * dgrowth(P, g, h) * E + Q, Q / tau


def hurwitz_margin(p):
    P0, tau, c, g, Pc, h, inv_k, a, b, gamma, K = p
    P, E, V = fixed_point(*p)
    A1, A2, A3 = char_coeffs(P, E, V, tau, c, g, h, inv_k, a, b, K)
    return A1 * A2 - A3


def entry_supply(p, lo, hi):
    return brentq(lambda P0: hurwitz_margin((P0,) + tuple(p[1:])), lo, hi, xtol=1e-13, rtol=1e-13)


def rhs_log(t, y, P0, tau, c, g, Pc, h, inv_k, a, b, gamma, K):
    """Same ODE in (P, ln E, ln V), so near-zero stores do not underflow."""
    P, x, v = y
    E, V = np.exp(x), np.exp(v)
    return [(P0 - P) / tau - c * E, growth(P, g, Pc, h) - inv_k * E - a * V / (1.0 + E / K),
            b * E / (1.0 + E / K) - gamma]


def classify(p, y0, t_end=6000.0, window=1000.0):
    """Long-time state: 'H' (turbulence gone), 'L' (steady turbulence) or 'cycle'."""
    t = np.linspace(t_end - window, t_end, 8000)
    sol = solve_ivp(rhs_log, (0.0, t_end), [y0[0], np.log(y0[1]), np.log(y0[2])], t_eval=t, args=p,
                    method="DOP853", rtol=1e-9, atol=1e-11)
    if sol.y[1].max() < np.log(1e-8):
        return "H"
    E = np.exp(sol.y[1])
    return "cycle" if np.std(E) / np.mean(E) > 1e-3 else "L"
