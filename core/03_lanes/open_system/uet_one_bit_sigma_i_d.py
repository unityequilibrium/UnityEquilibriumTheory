"""Wave SD2 (topic 0.13): Sigma, I and D through one cycle of a one-bit memory (read, use, erase).

Question (author, chat 2026-12-09: "หน่วยความจำ 1 บิต", then "คำนวณเลย"): in a system where the readable information
is not negligible, how large are I, Sigma and D against each other, and how does the split depend on how fast the
bit is erased? Contrast: for the Sun I / Sigma <= 4e-8 (wave SD1). System chosen by the AI after Berut et al. 2012
(Nature 483, 187; abstract read): one colloidal bead in a double-well trap in water at T.

Established models used:
- Measurement with symmetric error eps on a uniform bit: I = k [ln 2 - h(eps)], h the binary entropy in nats; the work
  that feedback can extract is at most k T I (Sagawa & Ueda 2008, PRL 100, 080403 [recall]); erasing the record
  costs at least k T H(M) (Landauer 1961; Sagawa & Ueda 2009, PRL 102, 250602 [recall]).
- Erasure as a two-state Markov jump process with detailed-balance rates k01 = G exp(-b dE / 2),
  k10 = G exp(+b dE / 2), dE = E1 - E0 (standard stochastic thermodynamics; Seifert 2012 review [recall]).
  Protocol (AI choice): start p1 = 1/2 with E1 = E0 = 0; raise E1 linearly to Emax over time tau; then return E1 to 0
  in one quench. Work W = int p1 dE1 - p1(tau) Emax; the energy is the same at start and end, so the heat to the
  water is Q = W, and Sigma = dS_bit + Q / T with dS_bit = k [h(p1(tau)) - ln 2].
- Esposito, Lindenberg & Van den Broeck 2010: Sigma = I(bit:water) + D(water). The Markov model does not resolve the
  water, so only bounds follow: for a classical bit I(bit:water) <= H(bit) <= k ln 2, hence D >= Sigma - k ln 2.

Results [AI derivation; checked in core/05_tests/physics/test_one_bit_sigma_i_d.py]
1. Quasistatic limit (tau -> infinity): W_qs = k T [ln(2 / (1 + e^{-b Emax})) - b Emax / (1 + e^{b Emax})] and
   Sigma = 0 exactly; with Emax = 10 k T the bit is erased to p1 = 4.5e-5 and W_qs = 0.6927 k T (ln 2 = 0.6931).
2. Finite time (Emax = 10 k T, time in units 1/G): Sigma = 1.02 k at tau = 1, 0.179 k at 10, 0.0195 k at 100,
   0.00196 k at 1000; tau Sigma -> B = 1.96 k / G, so Sigma ~ B / tau at slow erasure (the 1/tau law Berut measured).
   Sigma reaches k ln 2, the most a classical bit can share with the water, at tau* = 1.84 / G. Slower: the bound
   leaves I and D undetermined (I may be all of Sigma). Faster: D >= Sigma - k ln 2 carries the larger part.
3. Full cycle with a record of error eps, use at the Sagawa-Ueda bound, quasistatic erasure: the record carries
   I = k [ln 2 - h(eps)] and the cycle's entropy production equals k h(eps) (0 for a perfect record, k ln 2 for a
   useless one); with finite-time erasure the erasure's Sigma adds to it (tau = 10: 0.179 k more).
4. SI: k T ln 2 at 300 K = 2.87e-21 J; I of one perfect bit = k ln 2 = 9.57e-24 J/K. Here I and Sigma are of the same
   order, unlike the Sun.

What this does NOT fix: the true I between the bead and the water (only bounded); mapping G to Berut's seconds (the
time unit is 1/G; Berut's numbers set scale only, no comparison is made); the linear ramp is one protocol, not the
optimal one. Not UET-distinct: standard information thermodynamics; UET adds only the reading of the author's words
as Sigma, I, D.
"""

from __future__ import annotations

import math

K_B = 1.380649e-23
LN2 = math.log(2.0)


def h(p: float) -> float:
    """Binary entropy in nats."""
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -p * math.log(p) - (1.0 - p) * math.log1p(-p)


def record_information(eps: float) -> float:
    """Mutual information (nats) between a uniform bit and a record read with symmetric error eps."""
    return LN2 - h(eps)


def _rhs(p1: float, e1: float, gamma: float) -> float:
    k01 = gamma * math.exp(-0.5 * e1)
    k10 = gamma * math.exp(0.5 * e1)
    return k01 * (1.0 - p1) - k10 * p1


def erase(tau: float, emax: float = 10.0, gamma: float = 1.0, n: int = 4000) -> dict:
    """Linear-ramp erasure in units k T = 1, time unit 1/gamma. RK4 for p1, Simpson-consistent work integral.

    Returns p1 at the end, work W, heat Q (= W), bit entropy change dS, and Sigma = dS + Q (all in k T or k).
    """
    n = max(n, math.ceil(tau * gamma * 2.0 * math.cosh(0.5 * emax) / 0.25))  # step well inside RK4 stability
    dt = tau / n
    rate = emax / tau
    p1, work = 0.5, 0.0
    for j in range(n):
        t = j * dt
        e = rate * t
        a1 = _rhs(p1, e, gamma)
        a2 = _rhs(p1 + 0.5 * dt * a1, rate * (t + 0.5 * dt), gamma)
        a3 = _rhs(p1 + 0.5 * dt * a2, rate * (t + 0.5 * dt), gamma)
        a4 = _rhs(p1 + dt * a3, rate * (t + dt), gamma)
        p_next = p1 + dt * (a1 + 2 * a2 + 2 * a3 + a4) / 6.0
        # Simpson on p1 dE/dt; midpoint from cubic Hermite interpolation of p1 (fourth order).
        p_mid = 0.5 * (p1 + p_next) + dt * (a1 - _rhs(p_next, rate * (t + dt), gamma)) / 8.0
        work += rate * dt * (p1 + 4.0 * p_mid + p_next) / 6.0
        p1 = p_next
    work -= p1 * emax
    ds = h(p1) - LN2
    return {"p1": p1, "W": work, "Q": work, "dS": ds, "Sigma": ds + work}


def quasistatic_work(emax: float) -> float:
    """W_qs in k T for the same protocol run infinitely slowly."""
    return math.log(2.0 / (1.0 + math.exp(-emax))) - emax / (1.0 + math.exp(emax))


def crossover_tau(emax: float = 10.0, gamma: float = 1.0, lo: float = 1e-2, hi: float = 1e5) -> float:
    """Erasure time at which Sigma equals ln 2 (bisection in log tau)."""
    f = lambda tau: erase(tau, emax, gamma)["Sigma"] - LN2
    a, b = math.log(lo), math.log(hi)
    for _ in range(60):
        m = 0.5 * (a + b)
        if f(math.exp(m)) > 0.0:
            a = m
        else:
            b = m
    return math.exp(0.5 * (a + b))


def cycle(eps: float, tau: float = math.inf, emax: float = 10.0) -> dict:
    """Read with error eps, use at the Sagawa-Ueda bound, erase the uniform record. Units k T and k.

    The record starts in 0 (entropy 0) and ends with residual entropy h(p1) because erasure to finite Emax is not
    complete; the cycle's entropy production is the net work in over T plus that residual.
    """
    i_rec = record_information(eps)
    w_out = i_rec
    if math.isinf(tau):
        w_erase = quasistatic_work(emax)
        p1 = 1.0 / (1.0 + math.exp(emax))
        sig_erase = 0.0
    else:
        r = erase(tau, emax)
        w_erase, sig_erase, p1 = r["W"], r["Sigma"], r["p1"]
    return {"I": i_rec, "W_out": w_out, "W_erase": w_erase, "net_work_in": w_erase - w_out,
            "Sigma_cycle": w_erase - w_out + h(p1), "Sigma_erase": sig_erase}
