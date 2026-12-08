"""Wave EQ1 (topic 0.14): is there one measure of balance for every layer?

Question (topic 0.14: one measure of equilibrium for many systems; author 2026-11-17: one calculation for many systems).
Layer 2 has the store F_rel = T S(rho || rho_T). Layer 3 has populations on a pool. Is the distance to balance the same quantity in
both, and can one number say both how far from balance a system is and what its balance costs?

Field (it has answered the parts; abstracts read): relative entropy falls in Markov, replicator and reaction dynamics (Baez and
Pollard 2016, arXiv 1512.02742); it is the only continuous, additive, super-additive measure that falls under every data processing
(Wilming, Gallego and Eisert 2017, 1702.08473). Excess and housekeeping heat are separate in steady states (Hatano and Sasa 2001,
from memory). Gain if it only matches: the author's one measure exists for distance, and the limit of it is stated.

Layer 3 (registered model): dn_i/dt = (a_i R - 1/tau_i) n_i, dR/dt = S - delta R - R sum a_i F_i n_i, R_i* = 1/(a_i tau_i), type 1
the lowest. Pool in energy units, so F_i n_i is energy. h(x, y) = x - y - y ln(x / y) = y-weighted relative entropy of y from x.

Results [AI derivation; checked in core/05_tests/physics/test_one_measure.py]
1. Layer 3 has an exact distance: V = h(R, R1*) + F_1 h(n_1, n_1*) + sum_{j>1} F_j n_j, and along every trajectory
       dV/dt = -(delta + a_1 F_1 n_1*) (R - R1*)^2 / R - sum_{j>1} a_j F_j n_j (R_j* - R1*)  <=  0.
   The second term is the price of being the worse user: energy held times the gap of thresholds.
2. The measure is relative entropy in both layers, with its arguments in opposite order. Layer 2: D(state || balance), the
   present state first. Layer 3: D(balance || state), the balance first, because a population grows in proportion to itself.
   Near balance both are the same quadratic form. D(state || balance) is not monotone in layer 3: examples are found where it rises.
3. A different thing again is the cost of the balance. At the layer-3 balance V = 0 but the burn is
       P_hk = n_1* F_1 / tau_1 + delta R1* = S, all of the supply,
   for ever; at the layer-2 balance (contact with one bath) the burn is 0. So V measures distance and P measures upkeep, and no function
   of V alone gives P: two systems with the same V = 0 have any S. In layer 2 the two coincide because the balance is equilibrium.
   Hence one measure for distance: yes. One number for "how well balanced and at what cost": no, two are needed.
4. Units. D is in nats for any system and can be compared across them; it becomes energy only with a temperature. Heart rate, prices or
   climate have D once a balance distribution is given, not a store or a burn.

Where it fails: one shared resource; a balance point must exist and be known (its choice is the hard part in 0.14); no cycles or chaos;
no data. Mapping of topic 0.14 to D: AI. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp


def h(x, y):
    """x - y - y ln(x / y): generalised relative entropy of y from x (>= 0)."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    return x - y - y * np.log(x / y)


def relative_entropy(p, q) -> float:
    p, q = np.asarray(p, dtype=float), np.asarray(q, dtype=float)
    m = p > 0
    return float(np.sum(p[m] * np.log(p[m] / q[m])))


def rates(y, a, tau, f, supply, delta):
    r, n = y[0], np.asarray(y[1:])
    return np.concatenate([[supply - delta * r - r * np.sum(a * f * n)], (a * r - 1 / tau) * n])


def balance(a, tau, f, supply, delta):
    """(R1*, n_1*) of the winner, which must be type 0."""
    rs = 1 / (a * tau)
    if np.argmin(rs) != 0:
        raise ValueError("type 0 must have the lowest threshold")
    return float(rs[0]), float((supply - delta * rs[0]) / (a[0] * f[0] * rs[0]))


def distance(y, a, tau, f, supply, delta) -> float:
    r1, n1 = balance(a, tau, f, supply, delta)
    return float(h(y[0], r1) + f[0] * h(y[1], n1) + np.sum(f[1:] * np.asarray(y[2:])))


def distance_rate(y, a, tau, f, supply, delta) -> float:
    r1, n1 = balance(a, tau, f, supply, delta)
    rs = 1 / (a * tau)
    return float(-(delta + a[0] * f[0] * n1) * (y[0] - r1) ** 2 / y[0] - np.sum(a[1:] * f[1:] * np.asarray(y[2:]) * (rs[1:] - r1)))


def reversed_distance(y, a, tau, f, supply, delta) -> float:
    """The layer-2 order of arguments, D(state || balance), for a single type: x ln(x / y) - x + y."""
    r1, n1 = balance(a, tau, f, supply, delta)
    g = lambda x, z: x * np.log(x / z) - x + z  # noqa: E731
    return float(g(y[0], r1) + f[0] * g(y[1], n1))


def upkeep(a, tau, f, supply, delta) -> float:
    r1, n1 = balance(a, tau, f, supply, delta)
    return n1 * f[0] / tau[0] + delta * r1


def trajectory(y0, a, tau, f, supply, delta, t_end, n=400):
    sol = solve_ivp(lambda t, y: rates(y, a, tau, f, supply, delta), (0, t_end), y0, method="LSODA", rtol=1e-10, atol=1e-14,
                    t_eval=np.linspace(0, t_end, n))
    return sol.t, sol.y.T


def relax(p0, generator, t_end, n=200):
    """Layer 2: master equation dp/dt = generator p."""
    sol = solve_ivp(lambda t, p: generator @ p, (0, t_end), p0, rtol=1e-11, atol=1e-14, t_eval=np.linspace(0, t_end, n))
    return sol.t, sol.y.T
