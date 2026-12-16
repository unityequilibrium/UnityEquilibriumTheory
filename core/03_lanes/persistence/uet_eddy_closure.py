"""Wave RC3 (topic 0.10, author chose "Derive the closure" 2026-12-16): an algebraic eddy-flux closure from RC2,
and how long it stays right when the forcing changes.

Question
    A simulation that resolves every eddy is expensive. RC2's route equation suggests a closure: replace the
    eddy dynamics by the eddy flux the route would have at steady state, given the large-scale contrast eta and
    stability S. What is that closure, how fast must the eddies adjust for it to hold, and how large is its
    error when the forcing varies in time?

Physics in words
    Eddies feed on the excess of supercriticality s = eta/S over the critical value s_c and are limited by their
    own friction (the F/k term). At steady state their flux is k times the excess: F = k (s - s_c)^+. The eddies
    reach that value on a relaxation time 1/lambda. If the forcing changes slowly compared with 1/lambda the
    closure is good; if it changes fast the eddies lag and the closure is wrong by about (forcing rate)/lambda.
    AI guess before the run: the error grows linearly with the forcing frequency.

Field anchors (B1): diffusive and flux-gradient eddy closures are standard (Held and Larichev 1996 [memory];
Gallet and Ferrari 2020, arXiv 2010.10983 [abstract]); O'Gorman 2010 (PNAS 107) ties eddy strength to MAPE over
the seasonal cycle [abstract]. This closure is their kind written in the route language of RC1/RC2. Not UET-distinct.

[AI derivation] steps (resources from RC2: eta = eta* - F/B_h, S = S* + gamma F/B_v)
    1. Closure: F_c(eta, S) = k (eta/S - s_c)^+. At the RC2 steady state F* = F_c(eta(F*), S(F*)) identically.
    2. Relaxation rate at the steady state (linearise dF/dt = g F (s(F) - s_c - F/k)):
       lambda = g F* (1/k - s'(F*)),  s'(F) = -(1/B_h + s gamma/B_v)/S.
    3. Slowly varying forcing eta*(t) = eta0 + A sin(omega t): the route lags the quasi-static closure; the
       relative error is first order in omega/lambda.
    4. Limit k -> infinity: F_c -> the threshold flux of RC2 (s -> s_c), first order in 1/k.

Cost note (not a physics claim): the closure is one algebraic evaluation per grid point and step, while the route
ODE needs a time step below 1/lambda. No timing is claimed here.
What the action does NOT fix: k, g, s_c, gamma, B_h, B_v. No Earth numbers; test inputs are AI choices.
"""

from __future__ import annotations

import importlib
from math import inf

import numpy as np
from scipy.integrate import solve_ivp

rc2 = importlib.import_module("docs.core.03_lanes.persistence.uet_two_resource_routes")


def closure(eta: float, S: float, k: float, sc: float) -> float:
    return k * max(0.0, eta / S - sc)


def relaxation_rate(F: float, eta: float, S: float, Bh: float, Bv: float, gam: float, k: float, g: float = 1.0) -> float:
    s = eta / S
    ds = -(1.0 / Bh + s * gam / Bv) / S
    return g * F * (1.0 / k - ds)


def run_forced(eta0, A, omega, S_s, Bh, Bv, gam, sc, k, g, t_end, n_out=2001):
    """Route ODE under eta*(t) = eta0 + A sin(omega t), started on the quasi-static state.
    Returns (t, F_route, F_quasi_static)."""
    eta_s = lambda t: eta0 + A * np.sin(omega * t)

    def rhs(t, y):
        F = np.exp(y[0])
        eta, S = rc2.resources(F, eta_s(t), S_s, Bh, Bv, gam)
        return [g * (eta / S - sc - F / k)]

    F0 = rc2.steady_flux(eta_s(0.0), S_s, Bh, Bv, gam, sc, k)
    t = np.linspace(0.0, t_end, n_out)
    sol = solve_ivp(rhs, (0.0, t_end), [np.log(F0)], t_eval=t, method="LSODA", rtol=1e-11, atol=1e-12)
    Fq = np.array([rc2.steady_flux(eta_s(tt), S_s, Bh, Bv, gam, sc, k) for tt in t])
    return t, np.exp(sol.y[0]), Fq


def threshold_flux(eta_s, S_s, Bh, Bv, gam, sc) -> float:
    return rc2.steady_flux(eta_s, S_s, Bh, Bv, gam, sc, inf)
