"""Wave PS1 (topics 0.9 and 0.14): the store that a boundary holds, and when stores may simply be added.

Question (left open by waves OS1 and OS2: their stores belong to single members and add up). Wave NL1 found F_AB = F_A + F_B + T I(A:B): a
part that belongs to neither. What is the law of that part when systems sit inside systems, who can fill, burn and use it, how late may
the other end be, and how large is it, i.e. when was it right to add stores?

Field (the parts are known): work from correlations and the work deficit (Oppenheim et al. 2002, abstract, NL1); classical correlations can
be used by local operations once the record is there, quantum discord needs the two to interact (Manzano et al. 1805.08184, abstract; discord:
Zurek 2003); mutual information of thermal states is bounded by the contact energy (Wolf et al. 0704.3906, abstract; long range: Kim et al.
2404.04172; high temperature beta^2: Yousefi and Rezakhani 2609.32329, abstracts); records in the environment (Ollivier, Poulin and Zurek
quant-ph/0408125). Gain if it only matches: the store law of OS1/OS2 gets its range of validity in energy units.

Units k = hbar = 1, entropies in nats. States are density matrices on qubits; stores are T times relative entropy to a thermal product.

Results [AI derivation; checked in core/05_tests/physics/test_pair_store.py]
1. Every boundary holds one store. Merging parts X and Y into one system adds T I(X:Y). Merging n parts in any order adds the same total,
   T (sum S_i - S_all): the stores of the nested boundaries of a hierarchy add up to a number that does not depend on the order.
2. Fill and burn. What is done to each side alone (with its own bath) can only lower I; filling needs contact, or parts that met before.
3. Where a burnt one goes. If the world outside A is pure with it, I(A:B) + I(A:E) = 2 S(A): as long as S(A) does not change, what A loses with
   B it gains with E, one for one. "Burnt" is "now shared with the bath", a matter of where the boundary is drawn. With the bath's own
   purifier left out the gain seen is at most the loss.
4. Use. With the record of a measurement on A, B can draw T J(B|A) = T [S(B) - sum p_a S(B|a)] <= T I(A:B); without hearing of it, nothing.
   The rest, T (I - J), is out of reach of one measurement on A and a message.
5. Late message. What B's own bath does before the message comes can only lower J. A fair bit flipped at rate g: its correlation goes as
   e^{-2 g t}, and for a small correlation J as e^{-4 g t}: the use of a pair store has a clock of its own, the delay against 1/(4 g).
6. Size. In thermal equilibrium T I(X:Y) <= tr[H_XY (rho_X x rho_Y - rho_XY)]: the store of a boundary is at most the energy its contact
   gains by being correlated. So the correlation part left out by adding stores (OS1, OS2) is, in equilibrium, at most that: small for
   short contacts of big parts, not small for long-range forces and few-body systems.
7. I does not tell help from harm: shocks of correlation r and -r on two shared stores (R3D) have the same I = -ln(1 - r^2)/2, but
   the chance to last for ever is 1 - exp(-4 g F/(s^2 (1 + r))), lower than without it for r > 0 and higher for r < 0.

Where it fails: one temperature, product thermal reference; results 4 and 5 for measurements on one side and one message; result 6 for global
equilibrium. Does not say why quantum correlations have the strength they have, nor what time is. Not UET-distinct.
"""

from __future__ import annotations

import importlib.util
import sys
from math import exp, log, log1p
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

_spec = importlib.util.spec_from_file_location("uet_shared_store", Path(__file__).with_name("uet_shared_store.py"))
nl1 = sys.modules.setdefault("uet_shared_store", importlib.util.module_from_spec(_spec))
if not hasattr(nl1, "entropy"):
    _spec.loader.exec_module(nl1)
entropy = nl1.entropy


def reduce(rho, keep):
    """State of the qubits in `keep` (in the given order) of an n-qubit state."""
    n = int(round(np.log2(rho.shape[0])))
    rest = [i for i in range(n) if i not in keep]
    r = np.asarray(rho).reshape([2] * (2 * n)).transpose([*keep, *rest, *[n + i for i in keep], *[n + i for i in rest]])
    a, b = 2 ** len(keep), 2 ** len(rest)
    return np.einsum("ikjk->ij", r.reshape(a, b, a, b))


def mutual(rho, X, Y):
    return entropy(reduce(rho, X)) + entropy(reduce(rho, Y)) - entropy(reduce(rho, [*X, *Y]))


def merged(rho, T, tree):
    """Store added by merging parts along a binary tree, e.g. ((0, 1), (2, 3)); returns (members, total added)."""
    if isinstance(tree, int):
        return [tree], 0.0
    (a, sa), (b, sb) = (merged(rho, T, t) for t in tree)
    return [*a, *b], sa + sb + T * mutual(rho, a, b)


def total_correlation(rho, parts):
    return sum(entropy(reduce(rho, [p])) for p in parts) - entropy(reduce(rho, list(parts)))


def apply(rho, kraus, qubit):
    """A channel on one qubit of an n-qubit state."""
    n = int(round(np.log2(rho.shape[0])))
    out = np.zeros_like(rho)
    for k in kraus:
        op = np.kron(np.kron(np.eye(2**qubit), k), np.eye(2 ** (n - qubit - 1)))
        out = out + op @ rho @ op.conj().T
    return out


def dilate(rho, kraus, qubit):
    """The same channel with its environment kept: environment levels appended as qubits at the end (isometry, environment pure at start)."""
    n = int(round(np.log2(rho.shape[0])))
    m = int(np.ceil(np.log2(len(kraus))))
    V = np.zeros((2 ** (n + m), 2**n), complex)
    for j, k in enumerate(kraus):
        op = np.kron(np.kron(np.eye(2**qubit), k), np.eye(2 ** (n - qubit - 1)))
        V[j :: 2**m] += op
    return V @ rho @ V.conj().T


def flip(p):
    return [np.sqrt(1 - p) * np.eye(2, dtype=complex), np.sqrt(p) * nl1.SX]


# --- use by measurement and message (two qubits) --------------------------------------------------------------------
def gain_given(rho, theta, phi):
    """S(B) - sum_a p_a S(B|a) for the measurement of A along (theta, phi)."""
    v = np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])
    got = entropy(reduce(rho, [1]))
    for P in (np.outer(v, v.conj()), np.eye(2) - np.outer(v, v.conj())):
        M = np.kron(P, np.eye(2))
        s = reduce(M @ rho @ M, [1])
        p = np.trace(s).real
        if p > 1e-14:
            got -= p * entropy(s / p)
    return got


def usable(rho):
    """Largest J(B|A) over measurements on A (grid and refinement)."""
    f = lambda x: -gain_given(rho, *x)
    start = [(t, p) for t in np.linspace(0, np.pi, 7) for p in np.linspace(0, np.pi, 6)]
    best = sorted(start, key=f)[:4]
    return -min(minimize(f, x, method="Nelder-Mead", options=dict(xatol=1e-9, fatol=1e-14, maxiter=2000)).fun for x in best)


def bit_gain(c):
    """J of two fair bits with correlation c (nats)."""
    p = np.clip((1 + np.array([c, -c])) / 2, 1e-300, 1)
    return log(2) + float(np.sum(p * np.log(p)))


def late(c, g, t):
    """J after B's bit has been flipped at rate g for a time t before the message comes."""
    return bit_gain(c * exp(-2 * g * t))


# --- size of the store of a boundary --------------------------------------------------------------------------------
def gibbs(H, T):
    w, V = np.linalg.eigh(H)
    p = np.exp(-(w - w.min()) / T)
    return (V * (p / p.sum())) @ V.conj().T


def contact_bound(Hx, Hy, Hxy, T):
    """(T I(X:Y), tr[Hxy (rho_x x rho_y - rho)]) in the equilibrium of Hx + Hy + Hxy at T; Hx, Hy on their own spaces."""
    a, b = Hx.shape[0], Hy.shape[0]
    rho = gibbs(np.kron(Hx, np.eye(b)) + np.kron(np.eye(a), Hy) + Hxy, T)
    r = rho.reshape(a, b, a, b)
    rx, ry = np.einsum("ikjk->ij", r), np.einsum("kikj->ij", r)
    prod = np.kron(rx, ry)
    return T * (entropy(rx) + entropy(ry) - entropy(rho)), np.trace(Hxy @ (prod - rho)).real


# --- help and harm --------------------------------------------------------------------------------------------------
def shock_information(r):
    return -0.5 * log1p(-r * r)


def last_for_ever(g, F, s, r):
    """Two members that share their stores at once; surplus g, store F, noise s each, shocks of correlation r."""
    return 1 - exp(-4 * g * F / (s * s * (1 + r)))
