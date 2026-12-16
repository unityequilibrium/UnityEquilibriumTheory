"""Wave RC4 (topic 0.10, author chose "Add the store" 2026-12-16): baroclinicity as a store with its own time,
so the eddy closure can carry the 20-30 day swing of the baroclinic annular mode.

Question
    RC3's closure treats baroclinicity b (supercriticality, eta/S) as instantly set by the eddy flux, so the
    system has one variable and cannot oscillate. Observed eddy heat flux and eddy energy swing with a period of
    roughly 20-30 days (Thompson and Barnes 2014 [abstract; period from memory]). If b is a store refilled by
    radiation on a time tau_b and drained by the eddies, what period and damping follow, and when does RC3's
    one-variable closure come back?

Physics in words
    Two stores pass energy back and forth. Radiation refills baroclinicity; eddies feed on it and grow; grown
    eddies drain it; with less to feed on they decay; radiation refills it again. That is predator and prey,
    and two linked stores can swing where one store can only relax. Friction on the eddies (F/k) and the
    radiative refill damp the swing. If refill is fast the swing dies before it starts and RC3 holds.
    AI guess before the run: the period is set by the geometric mean of the eddy growth time and the time eddies
    take to drain b, as in Moon, Manucharyan and Dijkstra 2021 (arXiv 2102.04277 [abstract]).

Field anchors (B1): Ambaum and Novak 2014 (QJRMS [memory]) model storm tracks as predator-prey with
baroclinicity as prey; Moon et al. 2021 derive the BAM period from eddy memory. Not UET-distinct.

Model [AI derivation; b and F are the two stores, mapping AI_GUESS]
    db/dt = (b* - b)/tau_b - c F        (radiative refill, eddy drain)
    dF/dt = g F (b - s_c - F/k)         (RC2 route equation)
    1. Fixed point: b = s_c + F/k, F = (b* - s_c)/(c tau_b + 1/k), for b* > s_c.
    2. Jacobian at the fixed point: [[-1/tau_b, -c], [g F, -g F/k]];
       trace T = -1/tau_b - g F/k, det D = g F (1/(k tau_b) + c).
    3. It swings when T^2 < 4 D, with angular frequency omega = sqrt(D - T^2/4) and damping rate -T/2.
    4. Weak damping (1/tau_b and g F/k small against sqrt(c g F)): period -> 2 pi/sqrt(c g F), the geometric
       mean of the eddy time 1/(g F) and the drain time 1/c, first order in the damping terms.
    5. Fast refill with kappa = c tau_b fixed and tau_b -> 0: b follows b* - kappa F at once, the fixed point
       is unchanged and the motion tends to RC3's one-variable model, first order in tau_b.
    6. In measurable terms (k -> infinity, no eddy self-friction): F = (b* - s_c)/(c tau_b), so
       c g F = sigma_E/tau_b with sigma_E = g (b* - s_c), the eddy growth rate on the eddy-free (radiative)
       state. Weak-damping period -> 2 pi sqrt(tau_b/sigma_E): two numbers the field publishes, the
       radiative relaxation time and the growth rate of eddies on radiative equilibrium. Finite k corrects it
       at first order in 1/k. The damping rate is at least 1/(2 tau_b).
    7. Same equation as the field's BAM oscillator. Moon, Manucharyan and Dijkstra 2021 (arXiv 2102.04277,
       eq. 51, read 2026-12-16) write x'' + (1/r + gamma) x' + (gamma + lambda)/r x = forcing, with r the eddy
       memory time (1-4 days), 1/gamma the seasonal heat-flux damping (about 1.5 months) and lambda the
       diffusive equilibration rate. The linearised RC4 pair is exactly this with
       r = k/(g F), gamma = 1/tau_b, lambda = c k. With gamma -> 0 it is Thompson and Barnes 2014's
       b'' + b'/r + alpha mu b = G (r about 4 days, alpha mu about 0.05 per day^2, as quoted by Moon et al.).
    8. What RC4 adds: the fixed point ties Moon's two fitted constants to the forcing,
       lambda/r = c g F = sigma_E/(tau_b + 1/lambda), so r = (lambda tau_b + 1)/sigma_E.
    9. Exact for every k: det J = D = sigma_E/tau_b. The undamped natural frequency squared of the pair is
       set by the forcing alone, (gamma + lambda)/r = sigma_E/tau_b, with no eddy parameter in it. This is the
       clean form of step 8; comparing r alone needs lambda, which the field infers together with r.

What the action does NOT fix: tau_b, c, g, k, s_c, b*. No Earth numbers; test inputs are AI choices.
"""

from __future__ import annotations

from math import pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp


def fixed_point(bs: float, sc: float, tau: float, c: float, k: float) -> tuple[float, float]:
    F = (bs - sc) / (c * tau + 1.0 / k)
    return sc + F / k, F


def jacobian(bs, sc, tau, c, g, k) -> np.ndarray:
    _, F = fixed_point(bs, sc, tau, c, k)
    return np.array([[-1.0 / tau, -c], [g * F, -g * F / k]])


def swing(bs, sc, tau, c, g, k) -> tuple[float, float]:
    """(angular frequency, damping rate); frequency 0 if overdamped."""
    _, F = fixed_point(bs, sc, tau, c, k)
    T = -1.0 / tau - g * F / k
    D = g * F * (1.0 / (k * tau) + c)
    w2 = D - T * T / 4.0
    return (sqrt(w2) if w2 > 0 else 0.0), -T / 2.0


def weak_damping_period(bs, sc, tau, c, g, k) -> float:
    _, F = fixed_point(bs, sc, tau, c, k)
    return 2.0 * pi / sqrt(c * g * F)


def rhs(t, y, bs, sc, tau, c, g, k):
    b, F = y
    return [(bs - b) / tau - c * F, g * F * (b - sc - F / k)]


def run(y0, t, bs, sc, tau, c, g, k):
    sol = solve_ivp(rhs, (t[0], t[-1]), y0, t_eval=t, args=(bs, sc, tau, c, g, k),
                    method="DOP853", rtol=1e-11, atol=1e-13)
    return sol.y


def run_quasi_static(F0, t, bs, sc, kappa, g, k):
    """RC3 one-variable limit: b = b* - kappa F at every instant."""
    f = lambda _t, y: [g * y[0] * (bs - kappa * y[0] - sc - y[0] / k)]
    sol = solve_ivp(f, (t[0], t[-1]), [F0], t_eval=t, method="DOP853", rtol=1e-11, atol=1e-13)
    return sol.y[0]


def period_measurable(tau: float, sigma_E: float) -> float:
    """Step 6: 2 pi sqrt(tau_b/sigma_E), the k -> infinity weak-damping period."""
    return 2.0 * pi * sqrt(tau / sigma_E)


def moon_parameters(bs, sc, tau, c, g, k) -> tuple[float, float, float]:
    """Step 7: (r, gamma, lambda) of Moon et al. 2021 eq. 51 for the linearised RC4 pair."""
    _, F = fixed_point(bs, sc, tau, c, k)
    return k / (g * F), 1.0 / tau, c * k


def memory_time_from_forcing(lam: float, tau: float, sigma_E: float) -> float:
    """Step 8: r = (lambda tau_b + 1)/sigma_E."""
    return (lam * tau + 1.0) / sigma_E


def natural_frequency_sq(bs, sc, tau, g) -> float:
    """Step 9: D = sigma_E/tau_b, exact for every k."""
    return g * (bs - sc) / tau
