"""Wave NL1 (topic 0.9): where is the part of a store that two systems hold together?

Question (topic 0.9: why do Bell correlations occur; January 2026 picture: entanglement is a "shared address"; AUTHOR_PROPOSITION
item 7 and R3: a trace is a record). Layer 2 gives every system a store F_rel = T S(rho || rho_T) that burns. For two
systems A and B, how is the store divided, who can burn the shared part, and what does Bell nonlocality cost?

Field (it has answered most of this; abstracts read): work from correlations and the work deficit (Oppenheim, Horodecki,
Horodecki and Horodecki 2002, quant-ph/0112074; Perarnau-Llobet et al. 2015, 1407.7765); nonlocality dies before entanglement, and both before
discord-type correlations, under local noise (Costa, Beims and Angelo 2016, 1311.5702; Pramanik et al. 2019, 1910.06483). Bell
values are computed with the Horodecki formula and entanglement with the Wootters concurrence (standard). Gain if it only
matches: the same store that defines lifetimes in layer 2 also covers correlation, and the trace I of R3 turns out to be it.

Units k = 1, entropies in nats.

Results [AI derivation; checked in core/05_tests/physics/test_shared_store.py]
1. With a product reference, F_AB = F_A + F_B + T I(A:B). The term T I belongs to neither part: no measurement on A
   alone or B alone can tell it from zero. It is a store without an address, and it is the record term I of R3 (writer and
   environment) with B in the place of the environment: a trace is a store shared with the one who holds the record.
2. A bath at A alone burns F_A and T I and leaves rho_B, so F_B and everything seen at B, unchanged: no signal. The
   shared store can thus be destroyed from one side at a distance, and B cannot know it without hearing from A.
3. Nonlocality must be paid for. For any two-qubit state the CHSH value obeys
       B <= 2 + 4 sqrt(I),    so    I >= (B - 2)^2 / 16   (Pinsker and |CHSH operator| <= 2 sqrt 2);
   the Tsirelson value 2 sqrt 2 needs I >= 0.043 from this bound, and the singlet has I = 2 ln 2 = 1.386. The bound is
   loose: random mixed states gave I / (B - 2)^2 above 2. Among Bell-diagonal states the least I with B > 2 is 0.553 (numerical), below the ln 2 of a classical
   perfect correlation. Pure states violate at any I > 0: B = 2 sqrt(1 + C^2), so there is no threshold, only a price.
4. Order of death. A singlet whose two halves sit in baths at temperature T (amplitude damping at finite T) loses CHSH
   violation first, then entanglement, both at finite times, while T I decays only asymptotically. Example, level splitting
   equal to T, time in units of the zero-temperature decay time: B = 2 at 0.160, entanglement gone at 0.456 (computed). So "nonlocal" is the young part of the shared store, not a separate substance.

What this does not give: why quantum correlations reach 2 sqrt 2 and no more, why measurement gives one result, any
space-time mechanism (no "thread" is found or needed by the ledger); result 3 holds for the CHSH test only. Reading the shared
address as T I is AI. Not UET-distinct.
"""

from __future__ import annotations

from math import log, sqrt

import numpy as np

SX = np.array([[0, 1], [1, 0]], dtype=complex)
SY = np.array([[0, -1j], [1j, 0]])
SZ = np.diag([1.0 + 0j, -1.0])
ID = np.eye(2, dtype=complex)


def entropy(rho) -> float:
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-15]
    return float(-np.sum(w * np.log(w)))


def relative_entropy(rho, sigma) -> float:
    w, v = np.linalg.eigh(sigma)
    log_sigma = (v * np.log(w)) @ v.conj().T
    return float(-entropy(rho) - np.trace(rho @ log_sigma).real)


def reduce(rho, keep: int):
    r = np.asarray(rho).reshape(2, 2, 2, 2)
    return np.einsum("ikjk->ij", r) if keep == 0 else np.einsum("kikj->ij", r)


def mutual_information(rho) -> float:
    return entropy(reduce(rho, 0)) + entropy(reduce(rho, 1)) - entropy(rho)


def thermal(gap: float, t: float):
    w = np.exp(-np.array([gap, 0.0]) / t)  # basis: excited, ground
    return np.diag(w / w.sum()).astype(complex)


def store(rho, ref, t: float) -> float:
    return t * relative_entropy(rho, ref)


def singlet():
    v = np.array([0, 1, -1, 0], dtype=complex) / sqrt(2)
    return np.outer(v, v.conj())


def correlation_matrix(rho):
    p = (SX, SY, SZ)
    return np.array([[np.trace(rho @ np.kron(a, b)).real for b in p] for a in p])


def chsh(rho) -> float:
    """Largest CHSH value (Horodecki, Horodecki and Horodecki 1995)."""
    s = np.sort(np.linalg.eigvalsh(correlation_matrix(rho).T @ correlation_matrix(rho)))
    return 2 * sqrt(s[-1] + s[-2])


def concurrence(rho) -> float:
    yy = np.kron(SY, SY)
    w = np.sort(np.sqrt(np.maximum(np.linalg.eigvals(rho @ yy @ rho.conj() @ yy).real, 0)))[::-1]
    return float(max(0.0, w[0] - w[1] - w[2] - w[3]))


def kraus_thermal(time: float, gap: float, t: float):
    """Generalised amplitude damping at zero-temperature decay rate 1 and bath occupation N = 1/(e^{gap/t} - 1)."""
    n = 1 / np.expm1(gap / t)
    p_down = (n + 1) / (2 * n + 1)
    eta = 1 - np.exp(-(2 * n + 1) * time)
    lower = np.array([[0, 0], [1, 0]], dtype=complex)  # excited -> ground
    e0 = np.diag([sqrt(1 - eta), 1.0]).astype(complex)
    g0 = np.diag([1.0, sqrt(1 - eta)]).astype(complex)
    return [sqrt(p_down) * e0, sqrt(p_down * eta) * lower, sqrt(1 - p_down) * g0, sqrt((1 - p_down) * eta) * lower.T]


def apply(rho, kraus, side: int):
    out = np.zeros_like(rho)
    for k in kraus:
        op = np.kron(k, ID) if side == 0 else np.kron(ID, k)
        out += op @ rho @ op.conj().T
    return out


def decayed(rho, time: float, gap: float, t: float):
    k = kraus_thermal(time, gap, t)
    return apply(apply(rho, k, 0), k, 1)


def bell_price(b: float) -> float:
    return max(0.0, b - 2) ** 2 / 16


def bell_diagonal_information(t1: float, t2: float, t3: float) -> float:
    p = np.array([1 - t1 - t2 - t3, 1 - t1 + t2 + t3, 1 + t1 - t2 + t3, 1 + t1 + t2 - t3]) / 4
    if p.min() < -1e-12:
        return np.inf
    p = p[p > 1e-15]
    return 2 * log(2) + float(np.sum(p * np.log(p)))


def least_bell_diagonal_information(n: int = 400) -> float:
    """Least I among Bell-diagonal states with t1^2 + t2^2 = 1 (CHSH = 2), over the angle and t3."""
    best = np.inf
    for ang in np.linspace(0, np.pi / 4, n):
        for t3 in np.linspace(-1, 1, 2 * n + 1):
            best = min(best, bell_diagonal_information(np.cos(ang), np.sin(ang), t3))
    return best


def death_time(quantity, rho, gap: float, t: float, hi: float = 20.0) -> float:
    """First time at which quantity(rho(time)) <= 0 (bisection; quantity positive at 0 and crossing once)."""
    lo = 0.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if quantity(decayed(rho, mid, gap, t)) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
