"""Wave RC2 (topic 0.10, author chose "Two resources" 2026-12-16): an eddy route that lives on two resources,
horizontal contrast and vertical stability.

Question
    RC1 showed that a threshold route on ONE resource (the equator-pole contrast eta) pins eta, and the field
    map after RC1 found that seasonal data rule this out: the winter hemisphere has the larger contrast
    (Mitchell et al. 2014). What the field still finds fixed is supercriticality, the isentropic slope
    over the tropopause height, roughly horizontal contrast divided by static stability (Schneider 2004
    [memory]). Does Tilman's two-resource rule give that: a fixed combination while each resource moves?

Physics in words
    Eddies grow on the slope of isentropic surfaces: a large horizontal contrast steepens them, a stable column
    flattens them. Eddies also carry heat poleward (they lower the contrast) and upward (they raise the
    stability). Radiation pulls the contrast toward its forced value eta* and convection-radiation pulls the
    stability toward S*. In Tilman's language the eddies are one consumer of two resources whose growth depends
    on their ratio. A threshold consumer then sits on its zero-growth line eta/S = s_c: the ratio is pinned,
    but where along the line the system sits depends on the forcing, so eta and S both move with eta*.
    AI guess before the run: the share of a forcing change that reaches the contrast is set by how strongly
    eddies stabilise the column compared with how fast radiation restores it.

Field anchors (B1): Schneider 2004 and Schneider and Walker 2006 [memory] already derive that eddies adjust the
stability so that supercriticality stays near one in dry atmospheres; Jansen and Ferrari 2013 [memory] find it can
exceed one. Tilman 1980/1982 [memory] gives the two-resource zero-growth isocline. This wave writes the first as a
case of the second. Not UET-distinct.

Model [AI derivation; mapping eddies = two-resource consumer is AI_GUESS, so this is a wave, not a card]
    Linear restoring (small departures; AI choice):  eta = eta* - F/B_h,  S = S* + gamma F/B_v.
    Route:  dF/dt = g F (eta/S - s_c - F/k).
    1. Steady state solves s(F) = s_c + F/k with s(F) = (eta* - F/B_h)/(S* + gamma F/B_v), a quadratic in F.
    2. Pure threshold (k -> infinity): F = (eta* - s_c S*)/(1/B_h + s_c gamma/B_v); eta/S = s_c exactly.
    3. Pass-through of forcing to the contrast: d eta/d eta* = e = s_c gamma B_h/(B_v + s_c gamma B_h), and
       d S/d eta* = e/s_c. Both resources move with the forcing; their ratio does not.
    4. Limits: gamma -> 0 (eddies do not stabilise) gives e -> 0, RC1's one-resource pinning, first order in
       gamma; B_v -> 0 (stability free to move) gives e -> 1, the contrast follows the forcing fully.
    5. Eddies exist only when eta*/S* > s_c (the forced state is supercritical).

What the action does NOT fix: s_c, gamma, B_h, B_v, or whether real eddies are threshold-like. No Earth numbers;
test inputs are AI choices.
"""

from __future__ import annotations

from math import inf, sqrt

import numpy as np
from scipy.integrate import solve_ivp


def resources(F: float, eta_s: float, S_s: float, Bh: float, Bv: float, gam: float) -> tuple[float, float]:
    return eta_s - F / Bh, S_s + gam * F / Bv


def steady_flux(eta_s: float, S_s: float, Bh: float, Bv: float, gam: float, sc: float, k: float = inf) -> float:
    """Step 1/2: eddy flux at the stable steady state (0 if the forced state is subcritical)."""
    if eta_s / S_s <= sc:
        return 0.0
    if k == inf:
        return (eta_s - sc * S_s) / (1.0 / Bh + sc * gam / Bv)
    # (eta* - F/Bh) = (sc + F/k)(S* + gam F/Bv):  a F^2 + b F + c = 0
    a = gam / (Bv * k)
    b = sc * gam / Bv + S_s / k + 1.0 / Bh
    c = sc * S_s - eta_s
    return (-b + sqrt(b * b - 4 * a * c)) / (2 * a) if a > 0 else -c / b


def pass_through(Bh: float, Bv: float, gam: float, sc: float) -> float:
    """Step 3: d eta / d eta* for threshold eddies."""
    return sc * gam * Bh / (Bv + sc * gam * Bh)


def integrate(eta_s, S_s, Bh, Bv, gam, sc, k, F0, t_end, g=1.0) -> float:
    inv_k = 0.0 if k == inf else 1.0 / k

    def rhs(_t, y):
        F = np.exp(y[0])
        eta, S = resources(F, eta_s, S_s, Bh, Bv, gam)
        return [g * (eta / S - sc - F * inv_k)]

    sol = solve_ivp(rhs, (0.0, t_end), [np.log(F0)], method="LSODA", rtol=1e-12, atol=1e-13)
    return float(np.exp(sol.y[0, -1]))
