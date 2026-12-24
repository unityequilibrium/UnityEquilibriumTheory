"""Wave SW2: gradient -> turbulence -> zonal flow, three linked stores (extends SW1, C_SW1_STORE_RESOURCE_SWING).

Question (owner chose "Three-store wave", 2026-12-17): SW1 showed that a gradient-driven consumer on a refilled
gradient swings at frequency^2 = G(P0)/tau, free of its own constants. Plasma L-H dithering adds a third
store, the zonal flow, which feeds on the turbulence (Kim and Diamond 2003 predator-prey model). Does the
constant-free frequency survive the third store, and does the store law alone give a self-sustained cycle?

Physics in words: heating refills the pressure gradient P toward P0 in a time tau; turbulence E grows on the
excess gradient at g (P - P_c) and drains the gradient by its own flux c E; the zonal flow V is fed by the
turbulence (Reynolds stress, b E V) and damped at gamma, and it shears the turbulence away at a E V.
Energy enters with the heating and leaves through turbulent and zonal-flow friction.

Model (AI choice; the store law with three stores, no shear suppression of the flow by the mean gradient):
    dP/dt = (P0 - P)/tau - c E
    dE/dt = E (g (P - P_c) - inv_k E - a V)
    dV/dt = V (b E - gamma)
Field anchor: Kim and Diamond 2003 (PRL 90, 185006) [AI memory for the exact form], which also has the
mean-flow shear term; Schmitz et al. 2012 and Andrew et al. 2023 measure the cycles (see
LITERATURE_MAP_STORE_SWING_DATA_2026-12-17.md).

[AI derivation]
1. Fixed point with all three stores alive: E* = gamma/b (set by the zonal-flow balance, not by the gradient),
   P* = P0 - c tau gamma/b, V* = (g (P* - P_c) - inv_k E*)/a.
2. Jacobian in (P, E, V): [[-1/tau, -c, 0], [g E, -inv_k E, -a E], [0, b V, 0]].
3. Characteristic polynomial l^3 + A1 l^2 + A2 l + A3:
       A1 = 1/tau + inv_k E,   A2 = inv_k E/tau + c g E + a b E V,   A3 = a b E V/tau.
4. With G0 = g (P0 - P_c), the growth on the unconsumed gradient:
       A2 = gamma G0 + (gamma/b) (1/tau - gamma) (c g tau + inv_k).
   When the zonal-flow damping equals the refill rate (gamma = 1/tau), A2 = G0/tau for every a, b, c, inv_k:
   SW1's constant-free value. Otherwise the correction is proportional to (1/tau - gamma).
5. A1 A2 - A3 = (1/tau)(inv_k E/tau + c g E) + inv_k E A2 > 0 for every positive parameter set, so by
   Routh-Hurwitz the coexistence point is always stable: the three-store law alone gives damped swings,
   never a self-sustained cycle. A limit cycle (L-H dithering) needs a further term, such as Kim and Diamond's
   suppression of the zonal flow by the mean shear. That term is outside the store law as written here.
6. For weak damping the swing frequency tends to sqrt(A2) (one real root near -A1).

Nearest theory: Kim-Diamond predator-prey L-H model; consumer-resource chains. What the action does NOT fix:
the forms and all constants. Not UET-distinct.
"""

from __future__ import annotations

from math import pi

import numpy as np
from scipy.integrate import solve_ivp


def fixed_point(P0, tau, c, g, Pc, inv_k, a, b, gamma):
    E = gamma / b
    P = P0 - c * tau * gamma / b
    V = (g * (P - Pc) - inv_k * E) / a
    return P, E, V


def jacobian(P, E, V, tau, c, g, inv_k, a, b):
    return np.array([[-1.0 / tau, -c, 0.0],
                     [g * E, -inv_k * E, -a * E],
                     [0.0, b * V, 0.0]])


def char_coeffs(E, V, tau, c, g, inv_k, a, b):
    """Step 3: (A1, A2, A3)."""
    return (1.0 / tau + inv_k * E, inv_k * E / tau + c * g * E + a * b * E * V, a * b * E * V / tau)


def A2_closed(P0, tau, c, g, Pc, inv_k, b, gamma):
    """Step 4 (uses only forcing, gamma, b and the drain constants; a drops out)."""
    return gamma * g * (P0 - Pc) + (gamma / b) * (1.0 / tau - gamma) * (c * g * tau + inv_k)


def hurwitz_margin(A1, A2, A3):
    """Step 5: A1 A2 - A3 (> 0 means the fixed point is stable)."""
    return A1 * A2 - A3


def rhs(t, y, P0, tau, c, g, Pc, inv_k, a, b, gamma):
    P, E, V = y
    return [(P0 - P) / tau - c * E, E * (g * (P - Pc) - inv_k * E - a * V), V * (b * E - gamma)]


def measured_period(p, eps=1e-4, cycles=3):
    """Period of a small swing of the full nonlinear system, from zero crossings of V - V*."""
    P, E, V = fixed_point(*p)
    P0, tau, c, g, Pc, inv_k, a, b, gamma = p
    lam = np.linalg.eigvals(jacobian(P, E, V, tau, c, g, inv_k, a, b))
    w = float(np.max(np.abs(lam.imag)))
    T = 2 * pi / w
    t = np.linspace(0.0, cycles * T, 4000 * cycles)
    sol = solve_ivp(rhs, (0.0, t[-1]), [P, E * (1 + eps), V], t_eval=t, args=p, method="DOP853",
                    rtol=1e-11, atol=1e-14)
    x = sol.y[2] - V
    s = np.signbit(x)
    idx = np.nonzero(s[1:] != s[:-1])[0][1:]
    tz = t[idx] - x[idx] * (t[idx + 1] - t[idx]) / (x[idx + 1] - x[idx])
    return 2.0 * float(np.mean(np.diff(tz))), T
