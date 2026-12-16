"""Wave RC1 (topic 0.10, Q1 reopened by the author 2026-12-16): do heat-transport routes compete for one
temperature contrast the way layer-3 consumers compete for one resource?

Question
    The two-box climate model (Lorenz et al. 2001; module uet_two_box_work_peak, wave WP1) has a warm box
    and a cold box joined by transport F, with Carnot efficiency eta = 1 - T1/T0. Real atmospheres carry F
    by several routes at once (mean overturning, eddies, ocean). Every route works on the SAME eta. Layer 3
    of UET (one store law, R* rule) says: if consumers share one resource, the one that persists at the
    lowest resource level pulls the resource down to its threshold and excludes the rest. Does that carry
    over to transport routes, and when?

Physics in words
    A route is a circulation with its own kinetic energy. It gains power F_i * eta from the heat it carries
    and loses power D_i to friction. It grows when gain beats loss. Write the loss per unit carried heat as
    theta_i + F_i/k_i: theta_i is a fixed cost (a threshold the contrast must exceed before the route runs
    at all, like a critical gradient for an instability) and F_i/k_i is self-limitation (friction that grows
    with the route's own flow, like quadratic drag).
    - Pure threshold (k_i -> infinity): Tilman's case. The route with the lowest theta wins and pins eta at
      theta_min whatever the forcing; more sunshine gives more transport, not more contrast.
    - Pure self-limitation (theta_i = 0): every route coexists with F_i = k_i eta; the routes add like
      parallel conductances and the contrast rises with the forcing.
    AI guess before the run: real eddies sit between the two, so neither pinning nor plain diffusion is exact.

Field anchors (B1)
    - Pinning is the field's "baroclinic adjustment" (Stone 1978, J. Atmos. Sci. 35, 561 [memory]): eddies hold
      the midlatitude gradient near the critical value for baroclinic instability.
    - Plain flux-gradient laws with an emergent, forcing-dependent criticality: Gallet and Ferrari 2020 (arXiv
      2010.10983) and 2021 (arXiv 2109.04091) [abstracts].
    - Self-limitation allowing coexistence is the ecology textbook result (intraspecific competition).
    So the field has both ends. What this wave adds is the bookkeeping that joins them: one route equation
    whose two limits are Tilman's R* rule and diffusive transport, and where each sits against the work peak.
    Not UET-distinct.

Route equation [AI derivation; mapping route = competitor is AI_GUESS, the reason Q1 stays a wave]
    dF_i/dt = g_i F_i (eta(F) - theta_i - F_i/k_i),  F = sum F_i,
    eta(F) = 1 - T1/T0 with the field's boxes T0 = T0* - F/B, T1 = T1* + F/B (e = 1 in WP1).
    1. Inverse: x = F/B = ((1 - eta) a - c)/(2 - eta), a = T0*, c = T1*.
    2. Steady state with finite k: F_i = k_i (eta - theta_i)^+ and eta solves eta = eta(sum F_i(eta)), a
       monotone fixed point (left side rises, right side falls).
    3. Routes with k = infinity: if the finite-route fixed point eta_f exceeds the lowest infinite-k
       threshold theta_inf, eta is pinned at theta_inf and that route carries the rest; otherwise it cannot
       invade.
    4. Steady state gives total work = total friction: F eta = sum F_i (theta_i + F_i/k_i) (Lorenz's W = D).
    5. One self-limited route with theta = 0: k eta^2 - (2k + B a) eta + B (a - c) = 0, the smaller root.
       As k -> infinity, eta -> B (a - c)/(2k), first order in 1/k.
    6. Against the work peak eta_W = eta(F_W): a pinned system sits right of the peak (more transport,
       less contrast) exactly when theta_min < eta_W.

What the action does NOT fix: theta_i, k_i, g_i, the forcing, or whether real eddies are threshold-like. No Earth
numbers are used; test inputs are AI choices.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import inf, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

wp = importlib.import_module("docs.core.03_lanes.persistence.uet_two_box_work_peak")


@dataclass(frozen=True)
class Route:
    theta: float  # fixed loss per unit heat carried (threshold)
    k: float  # self-limitation: loss per unit heat rises by F_i/k; inf = none
    g: float = 1.0  # growth-rate scale (sets the speed only)


def eta_of_F(F: float, T0s: float, T1s: float, B: float) -> float:
    T0, T1 = wp.box_temperatures(F, T0s, T1s, B, 1.0)
    return 1.0 - T1 / T0


def F_of_eta(eta: float, T0s: float, T1s: float, B: float) -> float:
    return B * ((1.0 - eta) * T0s - T1s) / (2.0 - eta)


def _finite_flux(eta: float, routes: list[Route]) -> list[float]:
    return [r.k * max(0.0, eta - r.theta) if r.k != inf else 0.0 for r in routes]


def steady_state(routes: list[Route], T0s: float, T1s: float, B: float) -> tuple[float, list[float]]:
    """(eta, route fluxes) at the stable steady state, from steps 2 and 3."""
    eta0 = 1.0 - T1s / T0s  # contrast with no transport
    fin = [r for r in routes if r.k != inf]
    if fin:
        G = lambda e: e - eta_of_F(sum(_finite_flux(e, fin)), T0s, T1s, B)
        eta_f = brentq(G, 0.0, eta0, xtol=1e-15, rtol=1e-15) if G(eta0) > 0 else eta0
    else:
        eta_f = eta0
    th_inf = min((r.theta for r in routes if r.k == inf), default=inf)
    if eta_f <= th_inf:
        return eta_f, _finite_flux(eta_f, routes)
    eta = th_inf
    flux = _finite_flux(eta, routes)
    j = min((i for i, r in enumerate(routes) if r.k == inf), key=lambda i: routes[i].theta)
    flux[j] = F_of_eta(eta, T0s, T1s, B) - sum(flux)
    return eta, flux


def integrate(routes: list[Route], T0s: float, T1s: float, B: float, F_init: list[float], t_end: float) -> list[float]:
    """Route fluxes after time t_end of the route equation (independent route to the steady state)."""
    inv_k = np.array([0.0 if r.k == inf else 1.0 / r.k for r in routes])
    th = np.array([r.theta for r in routes])
    g = np.array([r.g for r in routes])

    def rhs(_t, y):
        Fi = np.exp(y)  # log variables keep fluxes positive
        return g * (eta_of_F(float(Fi.sum()), T0s, T1s, B) - th - Fi * inv_k)

    sol = solve_ivp(rhs, (0.0, t_end), np.log(F_init), method="LSODA", rtol=1e-11, atol=1e-12)
    return list(np.exp(sol.y[:, -1]))


def total_work(routes: list[Route], flux: list[float], T0s: float, T1s: float, B: float) -> float:
    return sum(flux) * eta_of_F(sum(flux), T0s, T1s, B)


def total_friction(routes: list[Route], flux: list[float]) -> float:
    return sum(F * (r.theta + (0.0 if r.k == inf else F / r.k)) for r, F in zip(routes, flux))


def single_selflimited_eta(k: float, T0s: float, T1s: float, B: float) -> float:
    """Step 5 closed form, theta = 0."""
    p = 2.0 * k + B * T0s
    return (p - sqrt(p * p - 4.0 * k * B * (T0s - T1s))) / (2.0 * k)


def work_peak_eta(T0s: float, T1s: float, B: float) -> float:
    F_W, _ = wp.work_peak_closed_form(T0s, T1s, B)
    return eta_of_F(F_W, T0s, T1s, B)
