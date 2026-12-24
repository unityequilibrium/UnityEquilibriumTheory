"""Wave SW1: the swing of any store that feeds on a refilled resource (layer-3 store law, two stores).

Question (owner chose "Run the wave", 2026-12-17): RC4 found that the baroclinicity-eddy pair swings with
natural frequency^2 = sigma_E/tau_b for every eddy constant k. Is that a property of the layer-3 store law in
general: does every consumer store feeding on a resource that the outside refills swing with
frequency^2 = (growth at the unconsumed resource) x (refill rate), free of the consumer's self-limit?

Physics in words (shown to the owner before any calculation): the outside refills the resource R toward R0
in a time tau; the consumer store F takes it at a rate F u(R) per unit time and grows at G(R) per unit F,
limited by itself at rate inv_k F. Eating lowers R, the consumer then starves, R refills, and the pair swings.
Energy enters with the refill, passes through the consumer and leaves as friction heat.

Model (the layer-3 store law with a resource store, AI choice of functional forms, named here):
    dR/dt = (R0 - R)/tau - F u(R),            u(R) = c R/(Ku + R)       (Ku = 0: intake independent of R)
    dF/dt = F (G(R) - inv_k F),               G(R) = g1 R + gmax R/(Kg + R) - m
Field anchors (B1, the field already has each case):
- RC4 / Moon et al. 2021 eq. 51: G = g (R - s_c), u = c, inv_k = g/k (this repository, C_RC4, C_RC5).
- Chemostat with Monod uptake (Monod 1950; Smith and Waltman 1995, The Theory of the Chemostat [AI memory]):
  G = mu_max S/(Ks + S) - D, u = mu_max S/(Y (Ks + S)), tau = 1/D, inv_k = 0.
- Rosenzweig-MacArthur-type consumer-resource with a chemostat resource (field-standard).

[AI derivation]
1. Fixed point with F > 0: G(R) = inv_k F and (R0 - R)/tau = F u(R). Eliminating F gives one equation for R,
   h(R) = inv_k (R0 - R)/tau - G(R) u(R) = 0, valid for inv_k >= 0 (inv_k = 0 is the chemostat);
   then F = (R0 - R)/(tau u(R)).
2. Jacobian: [[-1/tau - F u'(R), -u(R)], [F G'(R), -inv_k F]].
3. det = (1/tau + F u') inv_k F + u G' F. With inv_k F = G and u F = (R0 - R)/tau:
       det = G(R)/tau + G(R) F u'(R) + (R0 - R) G'(R)/tau.                        (exact, any G and u)
   trace = -1/tau - F u'(R) - G(R).
4. If G is linear, G(R) + (R0 - R) G' = G(R0), so det = G(R0)/tau + G(R) F u'(R).
   If also u' = 0 (intake does not depend on the resource level), det = G(R0)/tau: the growth the consumer
   would have on the unconsumed resource, times the refill rate, with no dependence on inv_k. RC4 is this case
   (G(R0) = g (b* - s_c), so det = g (b* - s_c)/tau_b = sigma_E/tau_b).
5. Resource-limited intake (u' > 0) adds G F u' >= 0, which depends on inv_k through the fixed point; a
   nonlinear G replaces G(R0) by its tangent extrapolation from R to R0. Either one brings the consumer's
   own constants back. Chemostat (inv_k = 0, G(R*) = 0): det = (S0 - S*) G'(S*)/tau = D (S0 - S*) mu'(S*),
   the field's chemostat Jacobian.
6. A swing exists only if det > trace^2/4; the damping floor is 1/(2 tau) (Mars versus Earth in topic 0.10).

Nearest theory: consumer-resource / chemostat linear stability (field-standard). What the action does NOT fix:
the forms of G and u and all their constants. Not UET-distinct; the gain is one statement over BAM, chemostat
and consumer-resource swings, and the exact condition under which the frequency is free of consumer constants.
"""

from __future__ import annotations

from math import pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def u(R, c, Ku):
    return c * R / (Ku + R)


def du(R, c, Ku):
    return c * Ku / (Ku + R) ** 2


def G(R, g1, gmax, Kg, mloss):
    return g1 * R + gmax * R / (Kg + R) - mloss


def dG(R, g1, gmax, Kg):
    return g1 + gmax * Kg / (Kg + R) ** 2


def fixed_point(R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k):
    """Coexistence fixed point (R*, F*) from step 1; requires G(R0) > 0."""
    Rmin = brentq(lambda R: G(R, g1, gmax, Kg, mloss), 1e-300, R0, xtol=1e-15, rtol=1e-15)
    h = lambda R: inv_k * (R0 - R) / tau - G(R, g1, gmax, Kg, mloss) * u(R, c, Ku)
    R = Rmin if h(Rmin) <= 0.0 else brentq(h, Rmin, R0, xtol=1e-15, rtol=1e-15)  # inv_k = 0: G(R) = 0
    return R, (R0 - R) / (tau * u(R, c, Ku))


def jacobian(R, F, tau, c, Ku, g1, gmax, Kg, inv_k):
    return np.array([[-1.0 / tau - F * du(R, c, Ku), -u(R, c, Ku)],
                     [F * dG(R, g1, gmax, Kg), -inv_k * F]])


def det_formula(R, F, R0, tau, c, Ku, g1, gmax, Kg, mloss):
    """Step 3, using only the fixed-point relations (no inv_k appears)."""
    Gv = G(R, g1, gmax, Kg, mloss)
    return Gv / tau + Gv * F * du(R, c, Ku) + (R0 - R) * dG(R, g1, gmax, Kg) / tau


def trace_formula(R, F, tau, c, Ku, g1, gmax, Kg, mloss):
    return -1.0 / tau - F * du(R, c, Ku) - G(R, g1, gmax, Kg, mloss)


def det_linear_free_intake(R0, tau, g1, mloss):
    """Step 4: G linear (gmax = 0) and u' = 0 (Ku = 0): det = G(R0)/tau."""
    return (g1 * R0 - mloss) / tau


def swing_frequency(det, trace):
    """Damped angular frequency; nan when overdamped."""
    d = det - trace * trace / 4.0
    return sqrt(d) if d > 0 else float("nan")


def rhs(t, y, R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k):
    R, F = y
    return [(R0 - R) / tau - F * u(R, c, Ku), F * (G(R, g1, gmax, Kg, mloss) - inv_k * F)]


def run(y0, t, *p):
    sol = solve_ivp(rhs, (t[0], t[-1]), y0, t_eval=t, args=p, method="DOP853", rtol=1e-11, atol=1e-13)
    return sol.y


def measured_period(R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k, eps=1e-4, cycles=3):
    """Period of a small swing of the full nonlinear system, from zero crossings of R - R*."""
    R, F = fixed_point(R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k)
    J = jacobian(R, F, tau, c, Ku, g1, gmax, Kg, inv_k)
    w = swing_frequency(np.linalg.det(J), np.trace(J))
    T = 2 * pi / w
    t = np.linspace(0.0, cycles * T, 4000 * cycles)
    y = run([R * (1 + eps), F], t, R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k)
    x = y[0] - R
    s = np.signbit(x)
    idx = np.nonzero(s[1:] != s[:-1])[0]
    tz = t[idx] - x[idx] * (t[idx + 1] - t[idx]) / (x[idx + 1] - x[idx])
    return 2.0 * float(np.mean(np.diff(tz))), T
