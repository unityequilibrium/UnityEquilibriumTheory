"""Wave SW5: a consumer that raises its own supply, as a store-law term.

Question (owner chose "Derive in core", 2026-12-18): the blind seasonal BAM line stopped at the mapping because
in summer the storms partly make their own gradient (Hadas 2026, arXiv 2607.02213: storm-track clouds reflect
sunlight, cool the high latitudes and keep the sea-surface temperature gradient that feeds the storms;
PROPOSAL_BAM_SEASONAL_BLIND_2026-12-17.md). The store law so far (SW1-SW4) takes the supply from outside only.
What changes when the consumer adds to its own supply?

Physics in words: the gradient (resource) is pushed up by outside heating and pulled down by the storms that
feed on it. Now the storms also push it up a little, through their clouds, up to a cap (clouds cannot reflect
more than all the light). Expected (guess before maths): more storms at the same heating; storms survive
heating that alone could not keep them; if the push is strong enough, two states for one heating (storms or
none) with a jump between them; and the swing between gradient and storms slows, because part of the
restoring push is undone by the storms' own help. Extremes: zero help gives the old store law; unlimited help
with no cap would run away, the cap stops it.

Model (AI_FROM_FIELD: Hadas 2026 eqs. 1 and 3 have this structure; the cap K is their "maximum attainable cloud
albedo" and a is their "sensitivity of cloud cover to storm activity"; the linear growth is AI choice):
    dP/dt = (P0 + a s(E) - P)/tau - c E,   s(E) = E/(1 + E/K)
    dE/dt = E (g (P - Pc) - inv_k E)

[AI derivation]
1. Storm state: dE/dt = 0 gives P* = Pc + inv_k E/g. Then E* solves
       H(E) = (P0 + a s(E) - Pc - inv_k E/g)/tau - c E = 0.
   With a = 0: E0 = (P0 - Pc)/A_c, A_c = inv_k/g + c tau, existing only for P0 > Pc.
2. Jacobian at (P*, E*): [[-1/tau, a s'(E)/tau - c], [g E, -inv_k E]].
       trace = -1/tau - inv_k E < 0 always (no Hopf: this two-store loop never cycles, as SW1),
       det = (g E/tau) (A_c - a s'(E)) = -g E H'(E).
   The storm state is stable exactly where H falls with E; det = 0 is a fold.
3. Self-supply lowers det at a given E by g E a s'(E)/tau. When the roots are complex the swing frequency is
   w^2 = det - trace^2/4, so self-supply slows the swing.
4. Onset: s'(0) = 1, so near E = 0, H'(0) = (a - A_c)/tau. If a < A_c storms start smoothly at P0 = Pc. If
   a > A_c the start is subcritical: storms persist below Pc, down to a fold supply P_fold where H(E) = 0 and
   H'(E) = 0 together, and the system has two stable states for P_fold < P0 < Pc (hysteresis).
5. Saturated limit: for E >> K, s -> K and self-supply acts as extra outside forcing a K.

Nearest theory: Hadas 2026 storm-cloud-SST minimal model; in ecology a consumer that improves its own resource
(ecosystem engineering, niche construction; Jones, Lawton and Shachak 1994 [AI memory]); a saddle-node with
hysteresis from positive feedback. What the action does NOT fix: the forms s(E), the linear growth and all
constants. Not UET-distinct. Store-law reading: the supply term may depend on the consumer; with that one
change the law gains persistence below the forcing threshold and a slower swing, and nothing else.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def s(E, K):
    return E / (1.0 + E / K)


def ds(E, K):
    return 1.0 / (1.0 + E / K) ** 2


def critical_help(tau, c, g, inv_k):
    """A_c = inv_k/g + c tau: the self-supply above which the storm onset is subcritical."""
    return inv_k / g + c * tau


def H(E, P0, tau, c, g, Pc, inv_k, a, K):
    return (P0 + a * s(E, K) - Pc - inv_k * E / g) / tau - c * E


def dH(E, tau, c, g, inv_k, a, K):
    return (a * ds(E, K) - inv_k / g) / tau - c


def storm_states(P0, tau, c, g, Pc, inv_k, a, K):
    """All E* > 0 with H(E*) = 0. H is concave (s is concave), so it has at most two roots, split by its
    maximum at E_m = K (sqrt(a/A_c) - 1) when a > A_c, else H falls from E = 0."""
    args = (P0, tau, c, g, Pc, inv_k, a, K)
    Ac = critical_help(tau, c, g, inv_k)
    Em = K * (np.sqrt(a / Ac) - 1.0) if a > Ac else 0.0
    Hm = H(Em, *args)
    if Hm < 0.0:
        return []
    roots = []
    if Em > 0.0 and H(0.0, *args) < 0.0:
        roots.append(brentq(H, 0.0, Em, args=args, xtol=1e-15, rtol=1e-14))
    hi = max(Em, K) * 2.0 + 1.0
    while H(hi, *args) > 0.0:
        hi *= 2.0
    if Hm > 0.0:
        roots.append(brentq(H, Em, hi, args=args, xtol=1e-15, rtol=1e-14))
    return roots


def no_help_state(P0, tau, c, g, Pc, inv_k):
    return (P0 - Pc) / critical_help(tau, c, g, inv_k)


def jacobian(P0, E, tau, c, g, Pc, inv_k, a, K):
    return np.array([[-1.0 / tau, a * ds(E, K) / tau - c], [g * E, -inv_k * E]])


def det_closed(E, tau, c, g, inv_k, a, K):
    return (g * E / tau) * (critical_help(tau, c, g, inv_k) - a * ds(E, K))


def trace_closed(E, tau, inv_k):
    return -1.0 / tau - inv_k * E


def swing_w2(E, tau, c, g, inv_k, a, K):
    """Squared swing frequency det - trace^2/4 (positive only when the eigenvalues are complex)."""
    return det_closed(E, tau, c, g, inv_k, a, K) - 0.25 * trace_closed(E, tau, inv_k) ** 2


def fold_supply(tau, c, g, Pc, inv_k, a, K):
    """Step 4: for a > A_c, the supply P_fold where H = H' = 0 (lowest supply that keeps storms)."""
    Ac = critical_help(tau, c, g, inv_k)
    if a <= Ac:
        return None
    # H'(E) = 0  <=>  a ds(E) = A_c  <=>  (1 + E/K)^2 = a/A_c
    Ef = K * (np.sqrt(a / Ac) - 1.0)
    P0 = Pc + inv_k * Ef / g + c * tau * Ef - a * s(Ef, K)
    return P0, Ef


def rhs(t, y, P0, tau, c, g, Pc, inv_k, a, K):
    P, E = y
    E = max(E, 0.0)
    return [(P0 + a * s(E, K) - P) / tau - c * E, E * (g * (P - Pc) - inv_k * E)]


def settle(P0, y0, tau, c, g, Pc, inv_k, a, K, t_end=None):
    if t_end is None:
        t_end = 400.0 * (tau + 1.0)
    sol = solve_ivp(rhs, (0.0, t_end), y0, args=(P0, tau, c, g, Pc, inv_k, a, K), method="LSODA",
                    rtol=1e-9, atol=1e-12)
    return sol.y[:, -1]
