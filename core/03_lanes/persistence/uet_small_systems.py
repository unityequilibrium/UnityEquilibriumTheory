"""Wave SM1 (paper 1): how big must one thing be before the six premises can be said of that one thing?

Question (left open by wave PL1): in a very small thing the shaking of the surroundings, of size kT, can raise its usable energy by chance, so
the balance (premise 1) holds on average only. When may the results be said of a single thing? Chosen by the AI from the list of open
questions, on the author's word to go on with them.

Physics first. Energy is burnt in packets: a molecule of fuel, a photon, one step of a motor. Each packet worth A kT goes the wrong way, back
to the store, once for every e^A times that it goes the right way. A big thing burns so many packets that the luck averages out. A small one
may last longer than its store allows, or end although it is fed enough. Guess made before the calculation: F0/kT decides alone. That is
only half right: the number of packets decides too (S5).

Relations (energies in units of kT, T fixed) [AI derivation; core/05_tests/physics/test_small_systems.py]
S1. Unsure burn. What a steady process has burnt after a while is unsure by at least Var(B) >= 2 <B> (Barato and Seifert 2015). Stronger, for all z:
    ln<e^(zB)> >= <B> z (1 + z) at long times (Gingrich and others 2016), with equality at z = -1.
S2. Life. With a supply that does not fluctuate, or fluctuates by itself, a store F0 that lasts N rounds has at long times
        (spread of life / mean life)^2 >= 2 N kT / F0 .
    The mean life is still F0/p for N = 1. More rounds on the same store make the end LESS sure: the luck adds up, the store does not grow.
S3. Gain from nothing. With no supply the chance that the store ever stands x above its start is at most e^(-x/kT), for any size of thing.
S4. Enough on average. Fed at S = (1 + m) p, m > 0, it still ends some day with a chance of about e^(-theta F0/kT) with theta <= m. So m F0/kT must be
    large as well. At m = 0 it ends for sure. A thing that adjusts its burn or its supply to its store is outside this.
S5. Packets. For equal packets of A kT, spread^2 = N (kT/F0) A coth(A/2) >= max(2 N kT/F0, N/n0), n0 = F0/(A kT) the number of packets in the store.
    A nucleus that decays in one step holds some 10^8 kT, yet its life is as unsure as a life can be: it holds one packet.
S6. Many share. k equal things that pool their stores have k times F0 and k times n0, so the spread falls as k^(-1/2). A group can be sure where
    its members are not, but only if what is stored can pass between them.

What each result becomes for one small thing. R1 holds in every single run. R2, R5, R7: right on average, for one thing up to the spread of S2.
R4: right for the run that happened; what will happen can only be given as a chance (S4). R6: its limits need the spread added. R10: on average.

Where the lower limits on luck fail. They were proved for processes without inertia, driven steadily. A pendulum clock is surer than S1 allows
(Pietzonka 2022), and so can a thing be that is driven by an outside rhythm (Barato and Seifert 2016). S3 is the fluctuation theorem and does not need this.
kT sets only the least spread. Real things are mostly less sure for other reasons: uneven supply, accidents, differences between them.

Field. Thermodynamic uncertainty relations, also for first-passage times (Gingrich and Horowitz 2017; Pal, Reuveni and Rahav 2021); entropy
production as a martingale (Neri 2022); ruin theory (Cramer, Lundberg). The nearest: Brittain, Jones and Ouldridge 2019, who ask for the
starting reserve that a molecular machine needs against bad luck, by simulation. Putting the rounds N and the premises to it is ours; it follows in a few lines
and has not been searched for exhaustively. Gain if it only matches: the six premises get a stated lower size. Not UET-distinct.

Left out: packets whose worth changes as the store empties; a store so small that its own shape matters; quantum effects; learning from luck.
"""

from __future__ import annotations

import numpy as np

K_B = 1.380649e-23


# --- any steady process without inertia: rates k[i, j] from i to j ------------------------------------------------
def tilted(k, z):
    """Matrix whose largest eigenvalue is the growth rate of <e^(zB)>, B the heat given off in units of kT, ln k_ij/k_ji per jump."""
    k = np.asarray(k, float)
    M = np.zeros_like(k)
    on = k > 0
    M[on] = k[on] * (k[on] / k.T[on]) ** z
    return M - np.diag(k.sum(1))


def growth(k, z):
    return np.linalg.eigvals(tilted(k, z)).real.max()


def steady_burn(k):
    k = np.asarray(k, float)
    L = k - np.diag(k.sum(1))
    p = np.linalg.lstsq(np.vstack([L.T, np.ones(len(k))]), np.r_[np.zeros(len(k)), 1.0], rcond=None)[0]
    on = k > 0
    return float((p[:, None] * k)[on] @ np.log(k[on] / k.T[on]))


# --- equal packets of A kT, taken at rate a and put back at rate a e^-A -------------------------------------------
def least_spread2(F0, rounds=1.0):
    return 2 * rounds / F0


def packet_spread2(n0, A, rounds=1.0):
    """S5: (spread of life / mean life)^2; long lives if rounds > 1, exact for any n0 if rounds = 1."""
    return rounds / (n0 * np.tanh(A / 2))


def ending(n0, A, a=1.0, s=0.0, top=None):
    """Exact mean and variance of the time to the empty store, packets arriving at random at rate s, by solving the walk on 0..top."""
    b = a * np.exp(-A) + s
    top = top or 12 * n0 + 200
    n = np.arange(1, top + 1)
    M = np.diag(np.where(n < top, -(a + b), -a)) + np.diag(np.full(top - 1, b), 1) + np.diag(np.full(top - 1, a), -1)
    t1 = np.linalg.solve(M, -np.ones(top))
    t2 = np.linalg.solve(M, -2 * t1)
    return t1[n0 - 1], t2[n0 - 1] - t1[n0 - 1] ** 2


def ever_ends(n0, A, margin):
    """S4 for packets that arrive at random at rate (1 + margin) times the mean net burn: the chance that it ends some day."""
    b = np.exp(-A)
    return float(min(1.0, (1 / (b + (1 + margin) * (1 - b))) ** n0))


def ever_gains(m, A):
    """S3 for packets: the chance that the store ever stands m packets above its start, nothing coming in, before it ends (large store)."""
    return np.exp(-m * A)


def outlast_exponent(c, A):
    """-ln(chance of lasting c times the mean life) per kT of store, for a large store of packets."""
    a, b = 1.0, np.exp(-A)
    j = (a - b) / c
    r = np.sqrt(j * j + 4 * a * b)
    return (a + b - r + j * np.log((j + r) / (2 * a))) / j / A


def outlast_most(c):
    """The most that exponent can be for any steady process without inertia (from S1)."""
    return (c - 1) ** 2 / (4 * c)


def clock_product(A, r):
    """Pietzonka 2022, eq. 11: spread^2 x energy burnt/kT for a counter of packets A kT gated by a swing whose ticks have dispersion r."""
    return 2 * A * (1 / np.sinh(A) + r * np.tanh(A / 2))
