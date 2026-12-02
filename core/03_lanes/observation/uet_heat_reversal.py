"""Wave HR1 (topic 0.26, page R11 section 12): two things that know each other can run heat backwards, and only as far as that knowledge pays.

Question (author, chat 2025-11-27 ch. 2: each thing has its own frame and frames conflict; 2026-12-01: time is the point still open in
physics). FR1 (C_FRAME_STORE) found that what two things know of each other is a store T I. Can that store make heat run from cold to hot,
so that the two things see a local arrow of time opposite to the usual one, and how far?

Field (all parts are known). Two spins, each in its own Gibbs state at beta_A, beta_B but correlated, joined by a global unitary:
beta_A Q_A + beta_B Q_B >= dI(A:B), and with energy conserved (beta_B - beta_A) Q_B = dI + S(rho_A' || rho_A) + S(rho_B' || rho_B)
(Micadei et al. 2019, Nat. Commun. 10:2456, PMC6549171, eqs. 2 and 5, read from the text). Heat ran from the cold spin to the hot one for
0 < tau < 2.1 ms while the correlations fell (same paper). Earlier theory: Partovi 2008 (0708.2515), Jennings and Rudolph 2010 (1002.0314),
abstracts. Whether two coupled systems with opposite arrows survive is disputed: Schulman 1999 (cond-mat/9911101, read in full) finds weak
coupling keeps both and strong coupling ruins both; Kupervasser, Nikolic and Zlatic (1011.4173, abstract) find decay to one arrow.
Gain if it only matches: the local reversal of the arrow enters the same store ledger as frames (FR1) and traces (TR1).

Units k = 1 (nats). Energies in any unit; beta = 1/T in the inverse unit. A is the hot side (beta_A < beta_B) where it matters.

Results [AI derivation; checked in core/05_tests/physics/test_heat_reversal.py]
1. Ledger. For any state whose two parts start in their own Gibbs states and any global unitary,
   beta_A Q_A + beta_B Q_B = dI + D(rho_A' || rho_A) + D(rho_B' || rho_B). Steps: the unitary keeps the total entropy, so
   dS_A + dS_B = dI; for a Gibbs start D(rho' || rho) = beta Q - dS. Both D are stores in the sense of FR1 and TR1 (T D), so never negative.
2. With the total energy kept (Q_A = -Q_B) and no correlations at the start (dI >= 0 because I starts at 0), heat runs hot to cold:
   Clausius, through the same general code.
3. Reversal. Heat into the hot side, Q_A > 0, needs dI < 0, and Q_A <= -dI / (beta_B - beta_A): the entropy the backward flow removes,
   Q_A (beta_B - beta_A), is at most the knowledge used up. The bound is reached when neither part is pushed off its own Gibbs state.
4. Classical knowledge works too. With diagonal states and an energy-keeping permutation of joint states (qutrit pairs), heat also runs
   backwards; I there is FR1's mutual_information itself. In the two-qubit exchange model only the coherence moves heat:
   Q_A = sin^2(theta)(p01 - p10) + sin(2 theta) Im c (unit gap), a second route checked against the matrix evolution.
5. Size. Micadei's correlated case, 1/beta_A = 4.30 peV, 1/beta_B = 3.66 peV: at most 24.6 peV of heat moves backwards per nat of
   knowledge used.

Where it fails: closed pairs under one unitary, Gibbs starts only; no bath, no time scale (how long a reversal lasts is not derived);
says nothing on whether large opposite-arrow regions survive (the Schulman dispute). The mapping "knowing each other = mutual information,
two arrows = sign of heat flow" is AI. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm


def vn_entropy(rho):
    w = np.linalg.eigvalsh(np.asarray(rho))
    w = w[w > 1e-15]
    return float(-(w * np.log(w)).sum())


def rel_entropy(rho, sigma):
    """D(rho || sigma) = Tr rho (ln rho - ln sigma), through eigen-decompositions (sigma full rank)."""
    wr, vr = np.linalg.eigh(rho)
    ws, vs = np.linalg.eigh(sigma)
    log_r = (vr * np.log(np.clip(wr, 1e-300, None))) @ vr.conj().T
    log_s = (vs * np.log(ws)) @ vs.conj().T
    return float(np.real(np.trace(rho @ (log_r - log_s))))


def ptrace(rho, dA, dB, keep):
    r = np.asarray(rho).reshape(dA, dB, dA, dB)
    return np.einsum("ijkj->ik", r) if keep == "A" else np.einsum("ijil->jl", r)


def gibbs(E, beta):
    w = np.exp(-beta * (np.asarray(E, float) - np.min(E)))
    return np.diag(w / w.sum()).astype(complex)


def mutual_info(rho, dA, dB):
    return vn_entropy(ptrace(rho, dA, dB, "A")) + vn_entropy(ptrace(rho, dA, dB, "B")) - vn_entropy(rho)


def local_hamiltonians(EA, EB):
    dA, dB = len(EA), len(EB)
    return np.kron(np.diag(EA), np.eye(dB)), np.kron(np.eye(dA), np.diag(EB))


def ledger(rho0, rho1, EA, EB):
    """Heat into each side and the three ledger terms: Q_A, Q_B, dI, D_A, D_B."""
    dA, dB = len(EA), len(EB)
    HA, HB = local_hamiltonians(EA, EB)
    QA = float(np.real(np.trace(HA @ (rho1 - rho0))))
    QB = float(np.real(np.trace(HB @ (rho1 - rho0))))
    dI = mutual_info(rho1, dA, dB) - mutual_info(rho0, dA, dB)
    DA = rel_entropy(ptrace(rho1, dA, dB, "A"), ptrace(rho0, dA, dB, "A"))
    DB = rel_entropy(ptrace(rho1, dA, dB, "B"), ptrace(rho0, dA, dB, "B"))
    return QA, QB, dI, DA, DB


def reversal_limit(dI, beta_hot, beta_cold):
    """Most heat into the hot side: -dI / (beta_cold - beta_hot)."""
    return -dI / (beta_cold - beta_hot)


# two-qubit exchange model (unit gap) ---------------------------------------------------------------------------------------
E2 = np.array([0.0, 1.0])
EXCHANGE = np.zeros((4, 4))
EXCHANGE[1, 2] = EXCHANGE[2, 1] = 1.0  # |01> <-> |10>, keeps H_A + H_B


def correlated_pair(beta_A, beta_B, c):
    """Gibbs x Gibbs plus a coherence c between |01> and |10>; both reduced states stay Gibbs. Needs |c|^2 <= p01 p10."""
    rho = np.kron(gibbs(E2, beta_A), gibbs(E2, beta_B))
    rho[1, 2] += c
    rho[2, 1] += np.conj(c)
    return rho


def exchange(rho, theta):
    U = expm(-1j * theta * EXCHANGE)
    return U @ rho @ U.conj().T


def exchange_heat(beta_A, beta_B, c, theta):
    """Closed form of Q_A in the exchange model: sin^2(theta)(p01 - p10) + sin(2 theta) Im c."""
    rho = np.kron(gibbs(E2, beta_A), gibbs(E2, beta_B))
    p01, p10 = np.real(rho[1, 1]), np.real(rho[2, 2])
    return float(np.sin(theta) ** 2 * (p01 - p10) + np.sin(2 * theta) * np.imag(c))


def heat_per_nat(T_hot, T_cold):
    """Size of the reversal bound per nat of knowledge used: T_hot T_cold / (T_hot - T_cold)."""
    return T_hot * T_cold / (T_hot - T_cold)
