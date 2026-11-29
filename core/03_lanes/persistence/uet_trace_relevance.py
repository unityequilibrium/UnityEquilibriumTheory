"""How much of the trace is about what a later system needs: relevance rho from the layer-3 dynamics (wave TR3)

Question (author, 2026-11-29: "derive rho from layer 3"). Wave TR2 (C_TRACE_READING_BETA) bounded the trace's help
by beta <= ln 2 per relevant bit and left rho, the fraction of the trace that is about the state a later system
faces, as a free number. Can the layer-3 dynamics fix rho?

Model [AI choice of the simplest varying environment; the trace dynamics are those of C_L3_TRACE_FEEDBACK]:
- the environment has two states x = +1 / -1 (which resource is supplied) and switches at rate k each way
  (random telegraph);
- the resident uses the resource of the current state, so the trace it writes records x: as in layer 3 the trace is
  written in proportion to the resource used and fades at kappa, dE/dt = w u x - kappa E. In units of its full
  amplitude A = w u / kappa, y = E / A obeys dy/dt = kappa (x - y), with y in (-1, 1);
- a later type reads y (or y with noise) at the start of its generation and bets on x (Kelly model of TR2); the
  state is taken as constant within one generation [AI approximation: generation short against 1 / k].

Results [AI derivation; checked in core/05_tests/physics/test_trace_relevance.py].
1. Stationary joint law. With theta = k / kappa, the zero-flux stationary solution of the two-state Fokker-Planck
   (master) equations is
       P(y) = (1 - y^2)^(theta - 1) / (2^(2 theta - 1) B(theta, theta)),   p(x = +1 | y) = (1 + y) / 2,
   so u = (1 + y) / 2 is Beta(theta, theta) and the trace reading is itself the posterior of the state.
2. Relevance in closed form. I(x; y) = ln 2 - E[h(u)], with E[u ln u] = (1/2)[psi(theta + 1) - psi(2 theta + 1)]
   for Beta(theta, theta), so
       I(theta) = ln 2 - psi(2 theta + 1) + psi(theta + 1)   nats,      rho(theta) = I / ln 2.
   rho -> 1 for a trace that fades fast against the switching (theta -> 0), rho(1) = 1 - 1 / (2 ln 2) = 0.279,
   rho ~ 1 / (4 theta ln 2) for a trace that outlives many switches. By TR2 an optimal reader gains exactly I(theta)
   per generation, so the beta bound becomes beta <= ln 2 rho(theta): the relevance is set by one ratio, how fast
   the environment changes against how fast the trace fades, not by the amount written.
3. Noisy reading. If the later type reads A y plus Gaussian noise of unit size, the amplitude is A = q theta
   (A = w u / kappa, q = w u / (k sigma) is the readout signal-to-noise at kappa = k). A slow fade gives a large but
   stale trace, a fast fade a fresh but faint one, so I(x; z) has a maximum at theta*(q). If the fade rate is itself
   selected through the reader's growth (writer and reader share fate: same lineage or colony) [AI extension], the
   selected trace fades at kappa* = k / theta*, with q theta* -> sqrt(2 ln q) for large q (leading order:
   the fading loss (pi^2 / 6) theta balances the Gaussian tail exp(-A^2 / 2)).
4. Energy, for the record. With thermal readout noise only (TR1), q^2 is of order the energy written per switching
   time over k_B T, which is enormous for living or macroscopic writers; then theta* -> 0 and rho -> 1. As in TR2 the
   reversed-Landauer cost does not bind: rho is set by k / kappa and by non-thermal readout noise.

Nearest known theory: dichotomous (telegraph) noise filtered by a linear relaxation (Horsthemke and Lefever 1984:
the Beta-shaped stationary law), information transmission and optimal filtering of switching signals in cellular
sensing (Wonham filter; Mora and Wingreen 2010; Becker, Mugler and ten Wolde 2015), and the fitness value of
information (Kelly 1956; Rivoire and Leibler 2011). The closed form I(theta) is an AI derivation from these; it is
very likely known. Not UET-distinct.
What this does not fix: k, kappa and q of a real system (they are measured, not derived), environments with more
than two states, and reading costs on the later type's side.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import betaln, digamma, roots_jacobi

LN2 = math.log(2.0)


def relevance_nats(theta: float) -> float:
    """I(x; y) of the fading trace, theta = k / kappa (result 2)."""
    return float(LN2 - digamma(2.0 * theta + 1.0) + digamma(theta + 1.0))


def relevance_fraction(theta: float) -> float:
    """rho = I / ln 2: relevant bits per bit of environment state."""
    return relevance_nats(theta) / LN2


def stationary_density(y, theta: float):
    """P(y) of result 1 (accepts complex y for derivative checks)."""
    return (1.0 - y * y) ** (theta - 1.0) / math.exp((2.0 * theta - 1.0) * LN2 + betaln(theta, theta))


def joint_density(y, theta: float, x: int):
    """p(x, y) = P(y) (1 + x y) / 2."""
    return stationary_density(y, theta) * (1.0 + x * y) / 2.0


def simulate_exact(k: float, kappa: float, chains: int, horizon: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Event-driven exact simulation of the telegraph state and the fading trace; returns (x, y) of independent
    chains at time `horizon`, all started at y = 0. Between switches y relaxes exactly, y -> x + (y - x) e^{-kappa t}."""
    rng = np.random.default_rng(seed)
    x = rng.choice([-1.0, 1.0], size=chains)
    y = np.zeros(chains)
    t = np.zeros(chains)
    active = np.ones(chains, dtype=bool)
    while active.any():
        idx = np.flatnonzero(active)
        step = rng.exponential(1.0 / k, size=idx.size)
        end = np.minimum(t[idx] + step, horizon)
        dt = end - t[idx]
        y[idx] = x[idx] + (y[idx] - x[idx]) * np.exp(-kappa * dt)
        t[idx] = end
        flip = end < horizon
        x[idx[flip]] *= -1.0
        active[idx[~flip]] = False
    return x, y


def binned_information(x: np.ndarray, y: np.ndarray, bins: int) -> float:
    """Plug-in I(x; y) in nats from samples on `bins` equal bins of y in (-1, 1)."""
    edges = np.linspace(-1.0, 1.0, bins + 1)
    H, _, _ = np.histogram2d(x, y, bins=[np.array([-2.0, 0.0, 2.0]), edges])
    P = H / H.sum()
    px, py = P.sum(axis=1, keepdims=True), P.sum(axis=0, keepdims=True)
    m = P > 0
    return float(np.sum(P[m] * np.log(P[m] / (px @ py)[m])))


def noisy_information(theta: float, q: float, nodes: int | None = None, zpoints: int | None = None) -> float:
    """I(x; z) for z = q theta y + N(0, 1) (result 3): Gauss-Jacobi nodes in y, uniform grid in z. By default the
    grids scale with the amplitude A = q theta (node spacing in A y and z step well below the noise width)."""
    A = q * theta
    zmax = A + 9.0
    nodes = nodes if nodes is not None else max(200, int(8 * A))
    zpoints = zpoints if zpoints is not None else max(801, int(2 * zmax / 0.05) + 1)
    yj, wj = roots_jacobi(nodes, theta - 1.0, theta - 1.0)
    wj = wj / wj.sum()
    z = np.linspace(-zmax, zmax, zpoints)
    dz = z[1] - z[0]
    G = np.exp(-0.5 * (z[:, None] - A * yj[None, :]) ** 2) / math.sqrt(2.0 * math.pi)
    pp, pm = G @ (wj * (1.0 + yj)), G @ (wj * (1.0 - yj))
    pz = 0.5 * (pp + pm)

    def ent(p: np.ndarray) -> float:
        p = np.maximum(p, 1e-300)
        return float(-np.sum(p * np.log(p)) * dz)

    return ent(pz) - 0.5 * (ent(pp) + ent(pm))


def best_fade(q: float, nodes: int | None = None, zpoints: int | None = None) -> tuple[float, float]:
    """(theta*, I*) maximising noisy_information over theta (selected fade kappa* = k / theta*). The search runs
    over amplitudes A = q theta from 0.01 to 60 (and theta <= 50); the optimum lies at A of a few."""
    lo, hi = math.log(0.01 / q), math.log(min(50.0, 60.0 / q))
    res = minimize_scalar(lambda lt: -noisy_information(math.exp(lt), q, nodes, zpoints),
                          bounds=(lo, hi), method="bounded",
                          options={"xatol": 1e-7})
    return math.exp(res.x), -float(res.fun)


def best_fade_leading_order(q: float) -> float:
    """Leading-order theta* for large q: q theta* = sqrt(2 ln q)."""
    return math.sqrt(2.0 * math.log(q)) / q
