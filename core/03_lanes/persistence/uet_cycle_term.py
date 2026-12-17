"""Wave SW3: which store-law term turns the damped three-store swing (SW2) into a self-sustained cycle?

Question (owner chose "Find the cycle term", 2026-12-17): SW2 (C_SW2_THREE_STORE_SWING) showed that the
gradient -> turbulence -> zonal-flow chain always settles. Can the store law itself supply the cycle that is
seen as L-H dithering, without importing Kim and Diamond's mean-shear suppression?

Physics in words: a store cannot take in energy faster than it can handle it. If the zonal flow's intake of
turbulence energy saturates (finite capacity K), then when turbulence rises the share taken per unit
turbulence falls. Turbulence then escapes its predator exactly when it grows, a positive feedback on itself.
With enough supply (heating) that feedback beats the turbulence's own self-limit and the fixed point loses
stability: a cycle. Energy taken by the flow equals energy lost by the turbulence (same transfer T(E)).

Model (SW2 with a saturating transfer; AI choice of the Holling type-II form):
    dP/dt = (P0 - P)/tau - c E
    dE/dt = E (g (P - P_c) - inv_k E) - a V T(E),    T(E) = E/(1 + E/K)
    dV/dt = V (b T(E) - gamma)
K -> infinity gives SW2. Field anchors: Holling 1959 type-II response; Rosenzweig 1971 "paradox of
enrichment" (more supply destabilises a consumer with saturating intake) [AI memory for both]. The field's
L-H model (Kim and Diamond 2003) uses a different term (mean-shear suppression of the zonal flow).

[AI derivation]
1. Fixed point: T* = gamma/b, E* = T*/(1 - T*/K) (needs T* < K); P* = P0 - c tau E*;
   V* = E* (g (P* - P_c) - inv_k E*)/(a T*).
2. Jacobian: [[-1/tau, -c, 0], [g E, D, -a T], [0, b V T', 0]], T' = 1/(1 + E/K)^2, and, using step 1,
       D = a V (T/E - T') - inv_k E = a V (E/K)/(1 + E/K)^2 - inv_k E.
   The first term is the escape feedback; it is positive and vanishes as K -> infinity.
3. Characteristic polynomial l^3 + A1 l^2 + A2 l + A3 with Q = a b V T T':
       A1 = 1/tau - D,   A2 = -D/tau + c g E + Q,   A3 = Q/tau.
4. Hurwitz margin A1 A2 - A3 = (1/tau)(c g E - D/tau) - D (c g E + Q - D/tau). For D <= 0 it is positive
   (SW2's result). It can reach zero only when D > 0, i.e. when the escape feedback beats the self-limit:
   that is the cycle condition. At the zero the pair is l = +/- i sqrt(A2) (Hopf).
5. D grows with V*, and V* grows with the supply P0, so raising the heating crosses the Hopf point:
   the paradox of enrichment, here as "more heating, the flow-turbulence pair starts to dither".

Nearest theory: Rosenzweig-MacArthur consumer-resource with type-II response. What the action does NOT fix:
the form of T and all constants. Not UET-distinct. The store-law reading: the cycle term is a finite intake
capacity, which the store law already allows (SW1's saturating u), not a new kind of term.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def transfer(E, K):
    return E / (1.0 + E / K)


def dtransfer(E, K):
    return 1.0 / (1.0 + E / K) ** 2


def fixed_point(P0, tau, c, g, Pc, inv_k, a, b, gamma, K):
    T = gamma / b
    E = T / (1.0 - T / K)
    P = P0 - c * tau * E
    V = E * (g * (P - Pc) - inv_k * E) / (a * T)
    return P, E, V


def escape_feedback(E, V, inv_k, a, K):
    """Step 2: D, the turbulence's net self-feedback at the fixed point."""
    return a * V * (E / K) / (1.0 + E / K) ** 2 - inv_k * E


def jacobian(P, E, V, tau, c, g, Pc, inv_k, a, b, K):
    return np.array([[-1.0 / tau, -c, 0.0],
                     [g * E, g * (P - Pc) - 2.0 * inv_k * E - a * V * dtransfer(E, K), -a * transfer(E, K)],
                     [0.0, b * V * dtransfer(E, K), 0.0]])


def char_coeffs(E, V, tau, c, g, inv_k, a, b, K):
    D = escape_feedback(E, V, inv_k, a, K)
    Q = a * b * V * transfer(E, K) * dtransfer(E, K)
    return 1.0 / tau - D, -D / tau + c * g * E + Q, Q / tau


def hurwitz_margin(p):
    P, E, V = fixed_point(*p)
    P0, tau, c, g, Pc, inv_k, a, b, gamma, K = p
    A1, A2, A3 = char_coeffs(E, V, tau, c, g, inv_k, a, b, K)
    return A1 * A2 - A3


def hopf_supply(p, lo, hi):
    """Supply P0 at which the margin crosses zero on [lo, hi] (other parameters from p)."""
    f = lambda P0: hurwitz_margin((P0,) + tuple(p[1:]))
    return brentq(f, lo, hi, xtol=1e-14, rtol=1e-14)


def rhs(t, y, P0, tau, c, g, Pc, inv_k, a, b, gamma, K):
    P, E, V = y
    T = transfer(E, K)
    return [(P0 - P) / tau - c * E, E * (g * (P - Pc) - inv_k * E) - a * V * T, V * (b * T - gamma)]


def late_swing(p, t_end=3000.0, window=500.0, kick=1.01):
    """Relative standard deviation of V over the last window after a small kick from the fixed point."""
    P, E, V = fixed_point(*p)
    t = np.linspace(t_end - window, t_end, 5000)
    sol = solve_ivp(rhs, (0.0, t_end), [P, E * kick, V], t_eval=t, args=p, method="LSODA", rtol=1e-9, atol=1e-12)
    return float(np.std(sol.y[2]) / V)
