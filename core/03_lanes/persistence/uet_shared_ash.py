"""Wave LT1 (topic 0.22): how long do living structures persist on the ash of their dead, and who persists in a mixture?

Question (topic 0.22; AUTHOR_PROPOSITION items 1, 4, 5; author 2026-11-18: a living thing need not use resources for
itself, possibly for its species; author 2026-11-19: the trace changes the environment of later systems): after the
supply stops, dead structures leave usable ash. What does layer 3 give for the survival of one type and of two types
that share that ash?

Established model: starving E. coli feed on carcasses (Schink, Biselli, Ammar and Gerland 2019, read in part: model and
lag sections): supply -alpha dN/dt equals demand beta N, death rate gamma = beta / alpha, and nutrients added as N_UV
killed cells halt death for T = (N_UV / N) / gamma. Biselli et al. 2020 (parts read): beta falls for slowly grown
cells. The single-type law below is therefore theirs. Two types: a preprint (doi 10.64898/2026.05.19.726047) models and
measures this with a shared pool. Only its title, abstract and one truncated passage sentence were seen, after the
two-type formulas below had been worked out by the drafter but before they were written to the repository; no figure,
equation or value of it was read. England 2013 proposed a dissipation bound on growth and decay; Kolchinsky 2024
(arXiv 2404.01130, abstract) argues that decay into waste is a separate process and no such bound exists. Layer 3 sides
with the latter: death here is the exhaustion of a store, not the reverse of capture.

Symbols: N_i structures, P_i burn per structure (beta), F_i usable ash per dead structure (alpha), c_i uptake capacity
per structure, R_i = P_i / c_i the pool level at which uptake pays the burn (the layer-3 R* of this lane).

Results [AI derivation; checked in core/05_tests/physics/test_shared_ash.py]
1. Stock identity. With M = sum F_i N_i + pool, dM/dt = -sum P_i N_i whatever the rule of death. So one type with a
   small pool must decay as N ~ exp(-gamma t), gamma = P / F: tau = F / P of layer 3 at the level of the population,
   with F the RECYCLED store. A structure that lives on its own store alone (no sharing) lives exactly F_own / P: the
   survival curve is then a step (or the spread of the stores), not an exponential. Sharing turns a step into an
   exponential with the same F / P.
2. Two closures of layer 3 agree on 1 and differ on everything else.
   (S) Store closure: a structure holds a store e, de/dt = c R - P, and dies at a rate gamma(e) that falls with e.
       Ash added as N_A dead structures halts death for T = (N_A / N) / gamma.
   (B) Birth closure, the registered layer 3 with recycling: dn/dt = (a R - 1/tau) n with a fraction y of each store
       returned, gamma = (1 - y) / tau. Added ash makes N rise instead, by the factor found numerically below.
   The published lag (seen) has the form (S); (B) as registered does not describe starving cells. This is a limit on
   C_L3_SELECTION_FORMAL, not a failure of the stock identity.
3. Two types, store closure, fast shared pool R = sum F_i gamma_i N_i / sum c_j N_j. Let R_1 < R_2. Type 2 settles at
   c_2 R = P_2, so
       gamma_2 = (P_2 / F_2) (1 + c_1 N_1 / (c_2 N_2)) - F_1 gamma_1 N_1 / (F_2 N_2),
   while type 1 takes a surplus c_1 (R_2 - R_1) per structure and its death rate falls towards zero. The limit is
       gamma_2 / gamma_2(alone) -> 1 + (c_1 / c_2) (N_1 / N_2),     gamma_1 -> 0        (FROZEN PREDICTION A)
   valid until gamma_2 reaches the ceiling gamma(0), or type 1 can no longer store. With N_1 constant the loser follows
       N_2(t) = (N_2(0) + k N_1) exp(-gamma_2(alone) t) - k N_1,   k = c_1 / c_2,
   and would be gone at T = ln(1 + N_2(0) / (k N_1)) / gamma_2(alone) instead of dying exponentially (it is the ceiling
   that ends this). Lowest R* wins in a closed system, and the loser is its resource.
4. Birth closure for two types, fast pool: gamma_i = 1/tau_i - a_i R with R the ash-weighted mean, so the loser's death
   rate stays between its value alone and 1/tau_2 - a_2 y_1 / (a_1 tau_1), a finite limit at any N_1 / N_2
                                                                                        (FROZEN PREDICTION B)
   Without any sharing each type keeps its own gamma (null). A is unbounded and linear in the ratio, B saturates, the
   null is flat: the three can be told apart by the loser's death rate against N_1 / N_2.

What this does not give: P, F and c (measured), the shape of gamma(e) and its ceiling, the origin of life, growth.
Uptake proportional to c_i N_i of one common pool and no waste are AI choices. Not UET-distinct: (S) is the model of
Schink et al. 2019 extended, and the preprint's authors have a shared-pool model.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp


def death_rate(e, ceiling: float, scale: float):
    """Store closure: death rate falling with the store e (exponential form, an illustration)."""
    return ceiling * np.exp(-np.asarray(e, dtype=float) / scale)


def store_at(rate: float, ceiling: float, scale: float) -> float:
    return scale * float(np.log(ceiling / rate))


# one type -------------------------------------------------------------------------------------------------------------
def population_rate(burn: float, ash: float) -> float:
    return burn / ash


def isolated_lifetime(own_store: float, burn: float) -> float:
    return own_store / burn


def lag_from_ash(n_dead: float, n_alive: float, burn: float, ash: float) -> float:
    return (n_dead / n_alive) / population_rate(burn, ash)


def single_store_rhs(t, y, burn, ash, capacity, ceiling, scale, leak):
    """(N, e, R): store closure with an explicit pool R and pool leak."""
    n, e, r = y
    g = death_rate(e, ceiling, scale)
    return [-g * n, capacity * r - burn, ash * g * n - capacity * r * n - leak * r]


# two types, store closure ---------------------------------------------------------------------------------------------
def pool_level(n, gamma, ash, capacity):
    n, gamma, ash, capacity = map(np.asarray, (n, gamma, ash, capacity))
    return float(np.sum(ash * gamma * n) / np.sum(capacity * n))


def store_rhs(t, y, burn, ash, capacity, ceiling, scale):
    """(ln N_1, ln N_2, e_1, e_2) with a fast shared pool."""
    n, e = np.exp(y[:2]), y[2:]
    g = death_rate(e, ceiling, scale)
    r = pool_level(n, g, ash, capacity)
    return np.concatenate([-g, np.asarray(capacity) * r - np.asarray(burn)])


def simulate_store(n0, burn, ash, capacity, ceiling, scale, t_end, e0=None, points=400):
    burn, ash, capacity = map(np.asarray, (burn, ash, capacity))
    if e0 is None:  # monoculture steady stores
        e0 = [store_at(b / a, ceiling, scale) for b, a in zip(burn, ash)]
    t = np.linspace(0, t_end, points)
    sol = solve_ivp(store_rhs, (0, t_end), np.concatenate([np.log(n0), e0]), t_eval=t, method="LSODA",
                    rtol=1e-10, atol=1e-12, args=(burn, ash, capacity, ceiling, scale))
    n, e = np.exp(sol.y[:2]), sol.y[2:]
    return sol.t, n, e, death_rate(e, ceiling, scale)


def loser_rate(n, gamma_winner, burn, ash, capacity):
    """Result 3, type 2 the loser."""
    return (burn[1] / ash[1]) * (1 + capacity[0] * n[0] / (capacity[1] * n[1])) - ash[0] * gamma_winner * n[0] / (ash[1] * n[1])


def prediction_a(ratio, capacity_ratio: float):
    """Loser's death rate over its own alone, against N_1 / N_2."""
    return 1.0 + capacity_ratio * np.asarray(ratio, dtype=float)


def loser_trajectory(t, n1: float, n2: float, rate_alone: float, capacity_ratio: float):
    k = capacity_ratio * n1
    return (n2 + k) * np.exp(-rate_alone * np.asarray(t, dtype=float)) - k


def loser_extinction_time(n1: float, n2: float, rate_alone: float, capacity_ratio: float) -> float:
    return float(np.log1p(n2 / (capacity_ratio * n1))) / rate_alone


# birth closure --------------------------------------------------------------------------------------------------------
def birth_rhs(t, y, a, store, tau, recycled, leak):
    n1, r = y
    return [(a * r - 1 / tau) * n1, recycled * store * n1 / tau - a * store * r * n1 - leak * r]


def birth_pool(n, a, store, tau, recycled):
    n, a, store, tau, recycled = map(np.asarray, (n, a, store, tau, recycled))
    return float(np.sum(recycled * store * n / tau) / np.sum(a * store * n))


def birth_death_rates(n, a, store, tau, recycled):
    """Net death rates of the types (fast pool)."""
    return 1.0 / np.asarray(tau) - np.asarray(a) * birth_pool(n, a, store, tau, recycled)


def prediction_b_limit(a, tau, recycled):
    """Loser's death rate when the winner dominates the pool."""
    return 1.0 / tau[1] - a[1] * recycled[0] / (a[0] * tau[0])
