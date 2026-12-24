"""Wave SW7: does the zonal flow remove the L-H hysteresis that the drain gives (SW6)?

Question (owner chose "Zonal-flow check", 2026-12-18): SW6 (C_SW6_LH_HYSTERESIS) finds hysteresis from the
drain alone in the two-store model. SW4 (C_SW4_EXIT_TERM), with the zonal flow as a third store, found none.
Why, and when does the three-store model keep it?

Physics in words: the zonal flow feeds on the turbulence and holds it at a fixed level E* (set by the zonal
flow's own loss, gamma/b). The turbulence then drains the gradient by a fixed amount u E*, no more. If that
fixed drain still pulls the gradient below the kill level, a turbulent state survives past the exit, as in
SW6. But near the exit the turbulent state may itself be swinging (SW3's cycle, the dithering). A swing that
carries the turbulence close to zero, at a heating where the quiet state is stable, lets the quiet state
capture it. So the hysteresis is kept only where the turbulent state is steady; dithering wipes it out.

Model: SW4 (uet_exit_term) unchanged:
    dP/dt = (P0 - P)/tau - c E,  dE/dt = E (G(P) - inv_k E) - a V T(E),  dV/dt = V (b T(E) - gamma).

[AI derivation]
1. Turbulent state with flow: T* = gamma/b, E* = T*/(1 - T*/K), P* = P0 - u E* (u = c tau),
   V* = E* (G(P*) - inv_k E*)/(a T*). It exists (V* > 0) iff G(P0 - u E*) > inv_k E*.
2. G is concave, so G(P) > inv_k E* on (P_lo, P_hi) with P_hi the upper root of G = inv_k E*. The state exists
   for P0 < P_up_V = u E* + P_hi, and above the exit P_plus (quiet state stable) iff
       u E* > P_plus - P_hi.
3. Concavity gives P_plus - P_hi >= inv_k E*/|G'(P_plus)|, so the condition implies u |G'(P_plus)| > inv_k:
   SW6's subcritical condition is necessary; the flow makes it stricter. As E* -> 0 the two meet and the band
   width P_up_V - P_plus -> E* (u - inv_k/|G'(P_plus)|).
4. Existence is not enough: in the band the turbulent state must also be stable (SW3/SW4 Hurwitz margin > 0).
   If the margin is negative the state cycles (dithering) and, in the AI examples, the cycle falls into the
   quiet state: no hysteresis. This is why SW4's example (margin about -1e-3 in its band 7.17-7.30) showed none.

Nearest theory: Kim-Diamond L-I-H model with its dithering; S-curve models. What the action does NOT fix: the
forms and constants. Not UET-distinct. Store-law reading: a third store that caps the consumer weakens the drain
(stricter condition) and can add a swing that erases the memory; hysteresis survives only with a steady
consumer near the transition.
"""

from __future__ import annotations

import importlib

import numpy as np

sw4 = importlib.import_module("docs.core.03_lanes.persistence.uet_exit_term")


def capped_level(b, gamma, K):
    T = gamma / b
    return T / (1.0 - T / K)


def upper_root(y, g, Pc, h):
    """Upper root of G(P) = y; None if G never reaches y."""
    d = g * g - 4.0 * h * (g * Pc + y)
    if d < 0.0:
        return None
    return (g + np.sqrt(d)) / (2.0 * h)


def band(tau, c, g, Pc, h, inv_k, b, gamma, K):
    """(P_plus, P_up_V, E*): the turbulent state with flow exists above the exit for P_plus < P0 < P_up_V."""
    Pp = sw4.exit_supply(g, Pc, h)
    E = capped_level(b, gamma, K)
    Phi = upper_root(inv_k * E, g, Pc, h)
    if Phi is None:
        return Pp, None, E
    return Pp, c * tau * E + Phi, E


def exists(P0, tau, c, g, Pc, h, inv_k, b, gamma, K):
    E = capped_level(b, gamma, K)
    return sw4.growth(P0 - c * tau * E, g, Pc, h) > inv_k * E


def small_cap_width(tau, c, g, Pc, h, inv_k, E):
    """Step 3: leading-order band width for small E*."""
    Pp = sw4.exit_supply(g, Pc, h)
    return E * (c * tau - inv_k / abs(sw4.dgrowth(Pp, g, h)))
