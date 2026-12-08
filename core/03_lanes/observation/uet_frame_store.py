"""Wave FR1 (topic 0.26, page R11 sections 10-11): the store a thing can count depends on its frame, and widening a frame has a price.

Question (author, chat 2026-12-02: a frame is the set of limits a thing lives under; it can do one thing at a time, each choice costs an
opportunity, each thing has its own frame, frames conflict, frames give bias; chat 2025-11-27 ch. 2 and unit 2.2). With the frame read as the
set of states a thing can tell apart (AI mapping from the author's words, nearest field answer chosen by AI), does the store law give
(a) different stores for different frames looking at the same matter, (b) a widening of the frame that pays for itself at best?

Field (all parts are known). Entropy belongs to the variables an experimenter can observe or control; two gases that differ only in a property
nobody can act on mix with no entropy change and no work, and with the means to tell them apart the work is W = T dS,
dS = -nR[f ln f + (1-f) ln(1-f)] (Jaynes 1992, The Gibbs Paradox, sections 3-5, read through a summarising tool). Work from measurement and
feedback is at most -dF + kT I (Sagawa and Ueda 2008, 0710.0956 eq. 12), and measurement plus erasure cost at least kT I (Sagawa and Ueda 2009,
0809.4098 eqs. 2-4). Store = kT D(p || p_eq) (Esposito and Van den Broeck 1104.5165, abstract; TR1 C_TRACE_STORE). Gain if it only matches:
frame, bias and the price of a choice enter the same store ledger as traces and burning.

Units k = 1 (nats) except molar_mixing_work, which is SI. A system has microstates; p is its state and q the equilibrium it relaxes to under
what is conserved (q = Gibbs state, or for labelled gases the product of label fractions and volume fractions). A frame is an integer label per
microstate: the cell the thing can tell the microstate is in.

Results [AI derivation; checked in core/05_tests/physics/test_frame_store.py]
1. Store seen by a frame. A thing that sees only the cells of its frame describes p by the state with the right cell weights and equilibrium
   inside each cell. The store of that description is T D(P || Q), P and Q the cell weights of p and q.
2. A finer frame sees at least as much store (relative entropy cannot rise under coarse-graining); the full frame sees all of it; equality
   when p is already at equilibrium inside every cell of the coarser frame. Two frames on the same matter can count different stores, and
   both are right in their own frame: the author's bias and conflicting frames, as the field already states it.
3. Gibbs mixing. Two gases A (fraction f, in volume fV) and B (in (1-f)V): the frame that tells A from B counts the store
   -NT[f ln f + (1-f) ln(1-f)] per N particles, which is Jaynes' W = T dS; the frame that cannot tell them apart counts zero.
4. Widening a frame by reading. After a reading M of the system, the average store seen in the widened frame is the old store plus T I(X; M).
   A Szilard box read with error eps gives the most work T I = T[ln 2 - h(eps)], found here by moving a piston (numerical p dV integral) and
   optimising its end position, a second route to the same number.
5. The price. Resetting the memory that holds M costs at least T H(M) (Landauer) and H(M) >= I(X; M), so a full cycle gains at most nothing;
   the shortfall is T H(M | X), so it breaks even only when the reading is a sure function of the state (no reading error). One choice of frame always has a cost: the author's opportunity cost,
   as the field already states it.
6. Size. One mole, half and half, at 300 K: the frame that tells the gases apart can take RT ln 2 = 1.73 kJ; the other frame can take nothing.

Where it fails: classical, discrete microstates, frames as sharp partitions (no fuzzy readings except through the joint p(x, m)); a frame's own
running cost beyond reading and reset is not counted; the reading cost uses Landauer's bound, not a model of a device. The mapping "frame =
partition of microstates" is AI. Not UET-distinct.
"""

from __future__ import annotations

from math import log

import numpy as np

K_B = 1.380649e-23  # J/K, SI
N_A = 6.02214076e23  # 1/mol, SI


def relative_entropy(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    m = p > 0
    return float((p[m] * np.log(p[m] / q[m])).sum())


def shannon(p):
    p = np.asarray(p, float).ravel()
    p = p[p > 0]
    return float(-(p * np.log(p)).sum())


def cell_weights(p, frame):
    """Weights of the frame's cells: P_c = sum of p over the microstates in cell c."""
    frame = np.asarray(frame, int)
    return np.bincount(frame, weights=np.asarray(p, float))


def described_state(p, q, frame):
    """How a frame describes p: right cell weights, equilibrium q inside each cell."""
    frame = np.asarray(frame, int)
    P, Q = cell_weights(p, frame), cell_weights(q, frame)
    return np.asarray(q, float) * (P[frame] / Q[frame])


def store(p, q, T):
    """Store of p over the equilibrium q at temperature T: T D(p || q) (= F(p) - F_eq for a Gibbs q)."""
    return T * relative_entropy(p, q)


def frame_store(p, q, frame, T):
    """Store a frame counts: T D(P || Q) over its cells."""
    return T * relative_entropy(cell_weights(p, frame), cell_weights(q, frame))


def free_energy(p, E, T):
    p = np.asarray(p, float)
    m = p > 0
    return float((p * np.asarray(E, float)).sum() + T * (p[m] * np.log(p[m])).sum())


def gibbs(E, T):
    w = np.exp(-(np.asarray(E, float) - np.min(E)) / T)
    return w / w.sum()


# 3 Gibbs mixing ---------------------------------------------------------------------------------------------------------
def labelled_gas(f):
    """One particle of two gases before mixing. Microstates (A,L), (A,R), (B,L), (B,R); A fills the left share f of the volume.

    Returns the state p (A left, B right), the equilibrium q (label kept, position uniform over volume) and two frames:
    the frame that tells A from B and left from right, and the frame that sees only left or right.
    """
    p = np.array([f, 0.0, 0.0, 1.0 - f])
    q = np.array([f * f, f * (1 - f), (1 - f) * f, (1 - f) * (1 - f)])
    sees_labels = np.array([0, 1, 2, 3])
    sees_side_only = np.array([0, 1, 0, 1])
    return p, q, sees_labels, sees_side_only


def jaynes_mixing_work(f, T):
    """Jaynes 1992 eqs. 3-5 per particle: W = T dS, dS = -[f ln f + (1-f) ln(1-f)]."""
    return -T * (f * log(f) + (1 - f) * log(1 - f))


def molar_mixing_work(f, T_kelvin):
    """Jaynes' W for one mole, J."""
    return N_A * K_B * jaynes_mixing_work(f, T_kelvin)


# 4 widening a frame by reading --------------------------------------------------------------------------------------------
def mutual_information(joint):
    joint = np.asarray(joint, float)
    px, pm = joint.sum(1), joint.sum(0)
    m = joint > 0
    return float((joint[m] * np.log(joint[m] / np.outer(px, pm)[m])).sum())


def store_after_reading(joint, q, T):
    """Average store of the system seen once the reading m is known: sum_m p(m) T D(p(x|m) || q)."""
    joint = np.asarray(joint, float)
    pm = joint.sum(0)
    return float(sum(pm[k] * store(joint[:, k] / pm[k], q, T) for k in range(joint.shape[1]) if pm[k] > 0))


def piston_work(v0, v1, T, n):
    """Work one ideal-gas particle at T does while its volume share goes from v0 to v1: midpoint rule of the integral of (T/v) dv, n steps."""
    edges = np.linspace(v0, v1, n + 1)
    mid = 0.5 * (edges[1:] + edges[:-1])
    return float((T / mid * np.diff(edges)).sum())


def szilard_work(eps, v, T, n):
    """Average work of a Szilard box read 'left' with error eps; the partition moves from 1/2 to leave share v on the side read.

    With probability 1 - eps the particle is on the side read (expands 1/2 -> v), else on the other side (compressed 1/2 -> 1 - v).
    """
    return (1 - eps) * piston_work(0.5, v, T, n) + eps * piston_work(0.5, 1 - v, T, n)


def best_szilard_work(eps, T, n):
    from scipy.optimize import minimize_scalar

    r = minimize_scalar(lambda v: -szilard_work(eps, v, T, n), bounds=(0.5, 1 - 1e-9), method="bounded", options={"xatol": 1e-12})
    return -r.fun, r.x


def szilard_information(eps):
    """I(X; M) for a fair box read with error eps: ln 2 - h(eps)."""
    return log(2) - shannon([eps, 1 - eps])


# 5 the price ---------------------------------------------------------------------------------------------------------------
def reset_cost(joint, T):
    """Landauer: resetting the memory that holds M costs at least T H(M)."""
    return T * shannon(np.asarray(joint, float).sum(0))


def cycle_net_work(joint, T):
    """Best work from the reading (T I) minus the least reset cost (T H(M)) = -T H(M | X): never above zero."""
    return T * mutual_information(joint) - reset_cost(joint, T)
