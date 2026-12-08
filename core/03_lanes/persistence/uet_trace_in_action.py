"""The author's trace written into a closed action: write, delay, read (wave TR1)

Question (author, 2026-11-29: "Write trace into action"; topics/0.23_Unity_Scale_Link/Doc/STRESS_16_AUTHOR_IDEAS_IN_CARD_V2.md
option 1). AUTHOR_PROPOSITION items 7-9 and the rows of 2026-11-17, 2026-11-19 and 2026-11-22 ask for a trace that
(a) is written when a system uses energy, (b) is held by what mass makes (radiation, heat, matter: "space of the
second kind"), not by the vacuum, (c) is observed only later, inside the light cone, (d) does not push the writer, but
(e) changes the conditions of systems that come later. Can one closed action do all five, and what limits the trace?

Model [AI choice of the smallest action; derivation checked in core/05_tests/physics/test_trace_in_action.py].
Closed, classical, harmonic: a writer (mass M1, spring K1 to a fixed point) is joined by a spring of strength k to
the end of a long chain of masses m and springs k (the shared environment that mass makes; any linear medium, e.g.
phonons or radiation modes, behaves the same), and a later system (M2, K2) is joined by a weak spring kc2 to site d.
    L = sum (1/2) m_i xdot_i^2 - (1/2) x^T K x          (one Lagrangian, no dissipation put in by hand)
Results.
1. Closed bookkeeping: total energy is conserved exactly (normal-mode solution, roundoff only).
2. Writing = using energy. For a heavy, slow writer the chain acts on it as a dashpot of impedance Z = sqrt(k m), so
   its energy decays at Gamma = Z / M1 (Rubin 1960; Caldeira-Leggett): the friction and the trace are one process,
   and every joule the writer loses is in the outgoing wave.
3. Seen later. Signals in the chain move no faster than c = sqrt(k / m) sites per unit time, so the later system at
   distance d receives nothing before t = d / c (numerically: below 1e-8 of what it later receives).
4. Feedback without push. The trace reaches the later system as a drive it then holds; the writer is not pushed back
   (the chain carries the wave away; for t < 2 N / c nothing returns).
5. How much of a trace can be read. Against a thermal background at T, one mode carrying trace energy E holds at most
   log2(1 + x) readable bits, x = E / (k_B T) (Shannon capacity of a Gaussian mode), while Landauer reversed (author
   item 8) counts x / ln 2 bits written. The readable fraction is r(x) = ln(1 + x) / x: about 1 for traces near k_B T
   and falling as ln(x) / x for large ones, so a strong burn writes mostly heat and little record.
Nearest known theory: Rubin's harmonic-chain bath and Caldeira-Leggett dissipation; causality of lattice waves;
Shannon capacity and information thermodynamics (Sagawa and Ueda 2008/2012; Barato and Seifert 2014 information
reservoirs; Muruga et al. 2026, work from environmental memory). Not UET-distinct: the composition (author items 7-9
in one closed action) is the result.
Link to layer 3 (C_L3_TRACE_FEEDBACK) [AI derivation from results 2 and 5]: the trace write rate per unit resource is
fixed, w = r(x) / (k_B T ln 2) readable bits per joule. The switch supply S_c depends on the product w beta_2, and
beta_2 (what one bit does for a later type) is not fixed by thermodynamics when the trace acts as a catalyst (it
lowers a barrier, supplies no energy). Only a trace that the later type uses up as fuel is bounded, by Sagawa-Ueda:
its help is at most k_B T ln 2 per readable bit, i.e. at most r Q for a trace written with energy Q.
Not done here: nonlinear media that scramble the trace (thermalisation) and a model of how a later system reads it.
"""

from __future__ import annotations

import math

import numpy as np


def build(N: int, M1: float, K1: float, d: int, M2: float, K2: float, kc2: float, k: float = 1.0, m: float = 1.0):
    """Mass vector and stiffness matrix; dof order: writer, chain sites 0..N-1, later system."""
    n = N + 2
    masses = np.full(n, m)
    masses[0], masses[-1] = M1, M2
    K = np.zeros((n, n))

    def spring(i, j, s):
        K[i, i] += s; K[j, j] += s; K[i, j] -= s; K[j, i] -= s  # noqa: E702

    K[0, 0] += K1                     # writer's own spring to a fixed point
    spring(0, 1, k)                   # writer joined to the chain end
    for i in range(1, N):
        spring(i, i + 1, k)           # chain
    K[-1, -1] += K2                   # later system's own spring
    if kc2 > 0:
        spring(1 + d, n - 1, kc2)     # later system joined at chain site d
    return masses, K


class Solution:
    """Exact normal-mode solution of M xddot = -K x."""

    def __init__(self, masses, K, x0, v0):
        s = 1.0 / np.sqrt(masses)
        A = (K * s[:, None]) * s[None, :]
        w2, U = np.linalg.eigh(A)
        self.w = np.sqrt(np.clip(w2, 0.0, None))
        self.U, self.s, self.masses, self.K = U, s, masses, K
        y0, yd0 = (U.T @ (x0 / s)), (U.T @ (v0 / s))
        self.a, self.b = y0, np.where(self.w > 0, yd0 / np.where(self.w > 0, self.w, 1.0), 0.0)

    def state(self, t: float):
        c, sn = np.cos(self.w * t), np.sin(self.w * t)
        y = self.a * c + self.b * sn
        yd = -self.a * self.w * sn + self.b * self.w * c
        return self.s * (self.U @ y), self.s * (self.U @ yd)

    def total_energy(self, t: float) -> float:
        x, v = self.state(t)
        return 0.5 * float(np.sum(self.masses * v * v)) + 0.5 * float(x @ self.K @ x)


def writer_energy(sol: Solution, t: float, K1: float) -> float:
    x, v = sol.state(t)
    return 0.5 * sol.masses[0] * v[0] ** 2 + 0.5 * K1 * x[0] ** 2


def later_energy(sol: Solution, t: float, K2: float) -> float:
    x, v = sol.state(t)
    return 0.5 * sol.masses[-1] * v[-1] ** 2 + 0.5 * K2 * x[-1] ** 2


def writer_decay_rate(M1: float, K1: float = 1.0, N: int = 1200, t_end_factor: float = 2.5) -> float:
    """Fitted energy decay rate of a kicked writer on the chain (no later system)."""
    masses, K = build(N, M1, K1, 0, 1.0, 0.0, 0.0)
    x0 = np.zeros(N + 2); x0[0] = 1.0  # noqa: E702
    sol = Solution(masses, K, x0, np.zeros(N + 2))
    ts = np.linspace(0.3 * M1, t_end_factor * M1, 400)
    # cycle-averaged energy: average over many samples per period
    period = 2 * math.pi * math.sqrt(M1 / (K1 + 1.0))
    E = []
    for t in ts:
        sub = np.linspace(t, t + period, 24, endpoint=False)
        E.append(np.mean([writer_energy(sol, u, K1) for u in sub]))
    return -float(np.polyfit(ts, np.log(E), 1)[0])


def impedance(k: float = 1.0, m: float = 1.0) -> float:
    return math.sqrt(k * m)


def readable_bits(x: float) -> float:
    """Shannon capacity of one Gaussian mode with trace energy x k_B T over a thermal background (two quadratures)."""
    return math.log2(1.0 + x)


def written_bits(x: float) -> float:
    """Landauer reversed (author item 8): energy x k_B T used writes x / ln 2 bits."""
    return x / math.log(2.0)


def readable_fraction(x: float) -> float:
    return readable_bits(x) / written_bits(x)
