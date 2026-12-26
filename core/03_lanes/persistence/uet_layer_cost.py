"""Wave LC1 (topic 0.26, page R30): what does it cost to open one layer, and who pays?

Question (author: everything sinks through layers all the time, and sinking is going forward in time, confirmed 2026-12-26; 'opening the
map': for time to go one step something must be used up, and it is recorded). Is it the step itself that costs, or something else?

Field. The answer to the second half is known. For a film of a process and the same film run backward, the mean log ratio of their
probabilities is the entropy produced, Sigma (Kawai, Parrondo and Van den Broeck 2007; Feng and Crooks 2008, cited through Seifert 2012,
1205.4176). To say which way the film runs with an error e, the least mean Sigma is k (1 - 2e) ln[(1 - e)/e] (Roldan, Neri, Doerpinghaus,
Meyr and Juelicher 2015, PRL 115, 250602, eq. 9, read in full). Counting ticks with a clock without inertia costs Sigma >= 2 N^2/Var (the
thermodynamic uncertainty relation, C_ONE_SMALL_THING); a clock with inertia (Pietzonka, 2110.02213) or a quantum one (Meier and others,
2407.07948) can count for less (abstracts). A hole that takes in dm gains area dA = 4 L_P^2 dm c^2/(k T_H), and that area grows has been
measured in one merger to between 3.4 and more than 5 sigma (GW250114, search excerpt).
Gain if it only matches: one unit, k, for the author's 'opening' in a falling grain, a star and a black hole, and a plain answer to who pays.

Results [AI derivation; checked in core/05_tests/physics/test_layer_cost.py]
1. Sinking is free. A stone that moves without friction obeys the same law when the film is run backward; nothing is used up and no guess
   about the direction is better than a coin. With friction the backward film breaks the law by twice the friction.
2. Telling before from after is not free, and the payment is made once: to be right 99 times in 100 at least 4.50 k must be produced, so at
   least 4.50 k T0 of usable energy is used up, T0 being the temperature of the surroundings. It does not grow with the number of layers.
   A single step, or watching until one is sure, reaches the bound; many weak steps watched for a fixed time cost 10.8 k.
3. To know the order of each neighbouring pair by itself costs that much for each pair. How many layers went by costs 2 N^2 k/Var for clocks
   without inertia, and has no such floor for others.
   This holds for things in a steady state. If the viewer knows how the film began, the evidence is Sigma + D(end || start): a swing known to
   start on the left tells before from after 99 times in 100 with nothing used up in the film. Such knowledge is a trace from before the
   film; what it cost is not computed here.
4. Anyone may pay. Seen in one film, a stone that uses nothing gets its direction from any neighbour that uses something; filmed apart it
   has none. What is not seen is lost as evidence, never gained.
5. Who pays most. Per kilogram, what falls into a black hole: c^2/(k T_H). The hole in the middle of our galaxy, which is nearly idle, makes
   more than 1e7 times the entropy of all the stars of the galaxy together. What is used up is what falls in; the hole receives it and grows.
   Every horizon opens the same area for the same Sigma, 4 L_P^2 per k; the colder (larger) one opens more of it for one joule.

Where it fails: Sigma is the most evidence there can be, not what an outside viewer gets (what goes into a hole shows only as area). The
bound assumes a steady state, that forward and backward are equally likely beforehand, and reversible microscopic laws. The entropy of a
hole is Bekenstein and Hawking's, not counted in a laboratory. The number of layers is not a physical number, since anyone may slice time
differently; Sigma between the same events is. Why the past had little entropy is not answered (R11). The mapping 'opening a layer' =
'before and after can be told apart' is AI. Not UET-distinct.
"""

from __future__ import annotations

import itertools
from math import atanh, erfc, exp, log, pi, sqrt, tanh

import numpy as np

K_B, HBAR, G, C = 1.380649e-23, 1.054571817e-34, 6.6743e-11, 2.99792458e8
M_SUN, L_SUN, YEAR = 1.98841e30, 3.828e26, 3.15576e7
T_SKY, T_SUN = 2.7255, 5772.0


def least_sigma(err):
    """Least mean entropy produced, in k, for which some guess of the direction has the error err."""
    if err <= 0.0:
        return float("inf")
    return (1.0 - 2.0 * err) * log((1.0 - err) / err)


def least_energy(err, t0):
    """Least usable energy used up, J, among surroundings at t0."""
    return K_B * t0 * least_sigma(err)


# ---- films ------------------------------------------------------------------------------------------------------------------------

def stationary(w):
    """Stationary shares of a chain with step probabilities w[i, j] from i to j."""
    n = len(w)
    a = np.vstack([w.T - np.eye(n), np.ones(n)])
    return np.linalg.lstsq(a, np.append(np.zeros(n), 1.0), rcond=None)[0]


def films(w, steps, start=None):
    """Every film of the given number of steps of the chain w, with its probability; steady unless the shares at the start are given."""
    p0 = stationary(w) if start is None else np.asarray(start, float)
    out = {}
    for path in itertools.product(range(len(w)), repeat=steps + 1):
        p = p0[path[0]]
        for i, j in zip(path, path[1:]):
            p *= w[i, j]
        if p > 0.0:
            out[path] = p
    return out


def seen_as(films_, look):
    """The films as seen by someone to whom the state s looks like look(s)."""
    out = {}
    for path, p in films_.items():
        q = tuple(look(s) for s in path)
        out[q] = out.get(q, 0.0) + p
    return out


def evidence(films_):
    """Mean log ratio of a film to the same film run backward, in k."""
    return sum(p * log(p / films_[path[::-1]]) for path, p in films_.items())


def best_error(films_):
    """Error of the best guess of the direction when both are equally likely beforehand."""
    return 0.5 * sum(min(p, films_.get(path[::-1], 0.0)) for path, p in films_.items())


def used_per_step(w):
    """Entropy produced per step, in k, from the flows between the states: heat over temperature by local detailed balance."""
    p = stationary(w)
    n = len(w)
    return sum((p[i] * w[i, j] - p[j] * w[j, i]) * log(w[i, j] / w[j, i]) for i in range(n) for j in range(i + 1, n))


def used_from(w, steps, start):
    """(entropy produced in k, shares at the end) when the chain runs from the given start: heat over temperature and the thing's own."""
    p, total, n = np.asarray(start, float), 0.0, len(w)
    for _ in range(steps):
        q = p @ w
        total += sum(p[i] * w[i, j] * log(p[i] * w[i, j] / (q[j] * w[j, i])) for i in range(n) for j in range(n) if p[i] * w[i, j] > 0.0)
        p = q
    return total, p


def told_by_the_start(start, end):
    """Evidence, in k, that comes from knowing the start alone: how far the shares at the end are from those at the start."""
    return float(sum(e * log(e / s) for s, e in zip(start, end) if e > 0.0))


def side_by_side(w1, w2):
    """Two chains that do not touch, filmed together: state (i, j) is i * len(w2) + j."""
    return np.kron(w1, w2)


def ring(affinity, stay=0.2, size=3):
    """A thing going round a ring of places, with odds exp(affinity) to go on rather than back at each step."""
    w = np.eye(size) * stay
    on = (1.0 - stay) / (1.0 + exp(-affinity))
    for i in range(size):
        w[i, (i + 1) % size] += on
        w[i, (i - 1) % size] += (1.0 - stay) - on
    return w


# ---- three ways of paying ---------------------------------------------------------------------------------------------------------

def one_step(affinity):
    """(entropy, error) of a single step with odds exp(affinity) to go on."""
    return affinity * tanh(affinity / 2.0), 1.0 / (1.0 + exp(affinity))


def fixed_watch(affinity, steps):
    """(entropy, error) of a fixed number of steps, the guess being the side the walk ends on."""
    p = 1.0 / (1.0 + exp(-affinity))
    pmf = np.array([1.0])
    for _ in range(steps):
        pmf = np.convolve(pmf, [1.0 - p, p])
    net = 2 * np.arange(steps + 1) - steps
    return steps * affinity * tanh(affinity / 2.0), float(pmf[net < 0].sum() + 0.5 * pmf[net == 0].sum())


def fixed_watch_many(sigma):
    """Error after many weak steps that produce sigma in all: the log ratio is normal with mean sigma and variance 2 sigma."""
    return 0.5 * erfc(sqrt(sigma) / 2.0)


def watch_until_sure(affinity, lead):
    """(entropy, error) when one watches until the walk is ahead by lead steps on either side; solved from the walk itself."""
    p = 1.0 / (1.0 + exp(-affinity))
    m = 2 * lead - 1
    a = np.eye(m)
    for i in range(m):
        if i + 1 < m:
            a[i, i + 1] = -p
        if i > 0:
            a[i, i - 1] = -(1.0 - p)
    lose = np.zeros(m)
    lose[0] = 1.0 - p
    steps = np.linalg.solve(a, np.ones(m))[lead - 1]
    return float(steps) * affinity * tanh(affinity / 2.0), float(np.linalg.solve(a, lose)[lead - 1])


def count_cost(n_layers, affinity, parts):
    """(entropy, variance of the count) of a clock without inertia whose layer is made of parts small steps."""
    return n_layers * parts * affinity, n_layers / (parts * tanh(affinity / 2.0))


# ---- a stone ----------------------------------------------------------------------------------------------------------------------

def stone(v0, g, drag, span, n):
    """Heights at n + 1 equal times of a stone thrown up with v0; air holds it back in proportion to its speed."""
    t = np.linspace(0.0, span, n + 1)
    if drag == 0.0:
        return v0 * t - 0.5 * g * t**2
    vt = g / drag
    return (v0 + vt) / drag * -np.expm1(-drag * t) - vt * t


def breaks_the_law(x, span, g, drag):
    """How far a film is from the law of motion at each inner frame, m/s^2."""
    h = span / (len(x) - 1)
    return (x[2:] - 2 * x[1:-1] + x[:-2]) / h**2 + g + drag * (x[2:] - x[:-2]) / (2 * h)


# ---- who pays ---------------------------------------------------------------------------------------------------------------------

def hole_temperature(m):
    return HBAR * C**3 / (8.0 * pi * G * m * K_B)


def hole_area(m):
    return 16.0 * pi * G**2 * m**2 / C**4


def area_per_k():
    """Area any horizon opens for each k of entropy, m^2."""
    return 4.0 * HBAR * G / C**3


def area_per_joule(m):
    """Area a hole of mass m opens for each joule taken in, m^2; no quantum constant is left in it."""
    return 32.0 * pi * G**2 * m / C**6


def sigma_into_hole(energy, m):
    """Entropy made, in k, when a small energy falls into a hole of mass m (its own entropy, much smaller, left out)."""
    return energy / (K_B * hole_temperature(m))


def sigma_by_shining(energy, t_star, t_end):
    """Entropy made, in k, when heat of a star at t_star ends as heat radiation at t_end."""
    return energy / K_B * (4.0 / 3.0 / t_end - 1.0 / t_star)


def affinity_for(err):
    """Odds of one step, as a logarithm, that leave the error err."""
    return 2.0 * atanh(1.0 - 2.0 * err)
