"""Wave SW6: where L-H hysteresis comes from in the store law (the gap SW4 left).

Question (owner chose "Test L-H hysteresis", 2026-12-18): SW4 (C_SW4_EXIT_TERM) gives the order steady ->
cycle -> quiet but no hysteresis, while ST40 reports up to 10 percent (LITERATURE_MAP_LH_DITHERING_2026-12-17.md).
SW5 (C_SW5_SELF_SUPPLY) gets hysteresis from a consumer that adds to its own supply. Does the tokamak have
such a term, and if not, where does its hysteresis come from in the same law?

Physics in words: in the tokamak the turbulence is not helped by its own gradient beyond a point: a very steep
gradient drives a shear that kills it (SW4's peaked growth). But the turbulence also drains the gradient. If
it drains it fast enough, it keeps the gradient below the killing level and so protects itself: the consumer
moves its resource back toward its own best value. Then, at a heating where the untouched gradient would kill
the turbulence, a turbulent state can still live on the gradient it has itself lowered: two states for one
heating. That is the field's S-curve picture (transport that falls with the gradient, Hinton 1991;
Malkov and Diamond 2009 [AI memory]). So the tokamak needs no added supply (SW5's term): the same fold appears
from the drain alone. Zonal flow (SW4's third store) pins the turbulence level and weakens the drain, which is
why the SW4 example showed none.

Model (SW4 without the zonal flow; AI choice to isolate the drain):
    dP/dt = (P0 - P)/tau - c E
    dE/dt = E (G(P) - inv_k E),   G(P) = g (P - Pc) - h P^2

[AI derivation]
1. Turbulent state: P* = P0 - u E with u = c tau, and E solves the net growth along that line
       H(E) = G(P0 - u E) - inv_k E = A + B E - h u^2 E^2,
       A = G(P0),  B = -u G'(P0) - inv_k.
2. Jacobian [[-1/tau, -c], [G'(P*) E, -inv_k E]]: det = E (inv_k/tau + c G'(P*)) = -(E/tau) H'(E),
   trace < 0. Same rule as SW5 (det = -g E H'(E)): stable where net growth falls along the consumer's line.
3. Quiet state P = P0, E = 0 is stable iff A = G(P0) < 0 (SW4). Let P_plus be the exit root.
4. The turbulent state survives above P_plus while H has a positive root: B > 0 and B^2 + 4 h u^2 A > 0. The
   P0^2 terms cancel, leaving a discriminant linear in P0:
       Disc(P0) = (u g + inv_k)^2 - 4 h u P0 inv_k - 4 h u^2 g Pc,
   so the upper end of the turbulent branch is
       P_up = [(u g + inv_k)^2 - 4 h u^2 g Pc] / (4 h u inv_k).
5. At P_plus, A = 0 and Disc = B^2 >= 0, so P_up >= P_plus always; but the roots are positive only if B > 0.
   B rises with P0, so hysteresis exists iff B(P_plus) > 0, the subcritical condition at the exit,
       u |G'(P_plus)| > inv_k   (drain times suppression slope beats the self-limit),
   and then the band is [P_plus, P_up]. (AI first guess "iff P_up > P_plus" was wrong; a test caught it.)
   Rising heating: turbulent until P_up, then jumps to quiet. Falling heating: quiet until P_plus, then
   turbulence returns. Width W = (P_up - P_plus)/P_plus.

Nearest theory: S-curve (bistable flux-gradient) models of the L-H transition; in ecology, a consumer that
holds its resource in its own favourable range. What the action does NOT fix: G's form and all constants, so W
is not a forecast for ST40. Not UET-distinct. Store-law reading: one rule (det = -E H'(E)/tau) covers SW5's
helped consumer and the tokamak's draining consumer; a fold needs a consumer that moves its resource toward its
own optimum faster than it limits itself.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp


def growth(P, g, Pc, h):
    return g * (P - Pc) - h * P * P


def dgrowth(P, g, h):
    return g - 2.0 * h * P


def exit_root(g, Pc, h):
    return (g + np.sqrt(g * g - 4.0 * h * g * Pc)) / (2.0 * h)


def net_growth(E, P0, tau, c, g, Pc, h, inv_k):
    return growth(P0 - c * tau * E, g, Pc, h) - inv_k * E


def quad_coeffs(P0, tau, c, g, Pc, h, inv_k):
    u = c * tau
    return growth(P0, g, Pc, h), -u * dgrowth(P0, g, h) - inv_k, h * u * u


def turbulent_states(P0, tau, c, g, Pc, h, inv_k):
    """Positive roots of H(E) = A + B E - C E^2."""
    A, B, C = quad_coeffs(P0, tau, c, g, Pc, h, inv_k)
    disc = B * B + 4.0 * C * A
    if disc < 0.0:
        return []
    r = np.sqrt(disc)
    return sorted(E for E in ((B - r) / (2.0 * C), (B + r) / (2.0 * C)) if E > 0.0)


def upper_supply(tau, c, g, Pc, h, inv_k):
    """Zero of the discriminant; the top of the turbulent branch only when subcritical(...) holds."""
    u = c * tau
    return ((u * g + inv_k) ** 2 - 4.0 * h * u * u * g * Pc) / (4.0 * h * u * inv_k)


def hysteresis_width(tau, c, g, Pc, h, inv_k):
    if not subcritical(tau, c, g, Pc, h, inv_k):
        return 0.0
    Pp = exit_root(g, Pc, h)
    return (upper_supply(tau, c, g, Pc, h, inv_k) - Pp) / Pp


def subcritical(tau, c, g, Pc, h, inv_k):
    return c * tau * abs(dgrowth(exit_root(g, Pc, h), g, h)) > inv_k


def jacobian(P, E, tau, c, g, h, inv_k):
    return np.array([[-1.0 / tau, -c], [dgrowth(P, g, h) * E, -inv_k * E]])


def det_closed(E, P0, tau, c, g, h, inv_k):
    u = c * tau
    dH = -u * dgrowth(P0 - u * E, g, h) - inv_k
    return -(E / tau) * dH


def rhs_log(t, y, P0, tau, c, g, Pc, h, inv_k):
    P, x = y
    E = np.exp(x)
    return [(P0 - P) / tau - c * E, growth(P, g, Pc, h) - inv_k * E]


def end_state(P0, y0, tau, c, g, Pc, h, inv_k, t_end=3000.0):
    sol = solve_ivp(rhs_log, (0.0, t_end), [y0[0], np.log(y0[1])], args=(P0, tau, c, g, Pc, h, inv_k),
                    method="LSODA", rtol=1e-10, atol=1e-12)
    return sol.y[0, -1], float(np.exp(sol.y[1, -1]))


def sweep(P0s, tau, c, g, Pc, h, inv_k, start):
    """Quasi-static sweep: each supply starts from the previous end state (E floored at 1e-12 so it can regrow)."""
    y = start
    out = []
    for P0 in P0s:
        P, E = end_state(P0, (y[0], max(y[1], 1e-12)), tau, c, g, Pc, h, inv_k)
        out.append(E)
        y = (P, E)
    return np.array(out)
