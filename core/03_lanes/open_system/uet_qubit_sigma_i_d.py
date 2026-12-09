"""Wave SD3 (topic 0.13): Sigma, I and D for one qubit that entangles with a small quantum environment, exactly.

Question (author, chat 2026-12-09: "คำนวณคิวบิตพัวพัน", then "คำนวณเลย"): when the system is quantum, how much of the
readable part I can exceed the classical cap k ln 2 (only possible through entanglement), and how do Sigma, I and D
share out in time? Unlike the bead (wave SD2), the environment here is small enough to keep whole, so I and D are
computed exactly, not bounded. System and environment chosen by the AI.

Established models used:
- Esposito, Lindenberg & Van den Broeck 2010 (New J. Phys. 12, 013013; abstract read): system and environment start
  uncorrelated, environment canonical at beta; under the joint unitary
      Sigma = dS_S + beta Q = I(S:E) + D(rho_E || rho_E^eq),    Q = change of the environment's energy.
- Araki-Lieb: I <= 2 S(rho_S) <= 2 ln 2 for a qubit. For a separable state S(SE) >= S(E), so I <= S(rho_S) <= ln 2:
  I > k ln 2 is a witness of entanglement (standard; Nielsen & Chuang [recall]).
- Negativity of the partial transpose as an entanglement measure (Vidal & Werner 2002 [recall]).
- Ptaszynski & Esposito 2019 (PRL 123, 200603; abstract read): I is bounded while Sigma grows, D dominates.
Model (AI choice): qubit S (energy w_S = 1) plus N environment qubits with energies spread evenly over
[1 - W/2, 1 + W/2], exchange coupling H_int = sum_j g_j (s+_S s-_j + h.c.), g_j = g / sqrt(N). Units hbar = k = 1.
S starts excited (pure); each environment qubit starts thermal at beta.

Results [AI derivation; checked in core/05_tests/physics/test_qubit_sigma_i_d.py; g = 0.3, W = 1, N = 4-7]
1. Sigma = I + D holds at every time to 1e-14 (exact, not a bound).
2. Peak I, reached when the qubit is about half decayed (t = 3-4), in units of ln 2:
   beta w = 0.5, 1, 2, 5, 30 -> 1.17, 1.40, 1.73, 1.95, 2.00 (N = 6), all with negativity > 0 (0.17 to 0.50).
   Every case exceeds the classical cap ln 2: the excess is entanglement. N = 4-7 change the peak by under 0.07 ln 2.
3. After the decay (t = 15, before the first recurrence near t = 2 pi (N - 1) / W) I falls back: 0.55 at
   beta w = 1, 0.10 at 5, 0 at 30, while Sigma stays (1.33, 5.05, 30): I / Sigma = 0.41, 0.02, 0. The readable,
   entangled part is transient; D takes over, as Ptaszynski & Esposito found for extended baths.
4. At beta -> infinity the joint state is pure and I = 2 S(rho_S) exactly, while D and Sigma grow as beta Q.
5. SI: the classical cap k ln 2 = 9.57e-24 J/K; the quantum cap 2 k ln 2 = 1.91e-23 J/K.

What this does NOT fix: a finite environment returns energy (recurrences); results are reported before the first
recurrence and scanned in N. The exchange coupling and the band of environment energies are AI choices. Not
UET-distinct: standard quantum thermodynamics; UET adds only the reading of the author's words as Sigma, I, D.
"""

from __future__ import annotations

import math

import numpy as np

LN2 = math.log(2.0)
SM = np.array([[0.0, 1.0], [0.0, 0.0]])  # lowering operator; basis (ground, excited)
N_OP = np.array([[0.0, 0.0], [0.0, 1.0]])


def _op(single: np.ndarray, site: int, n_sites: int) -> np.ndarray:
    out = np.array([[1.0]])
    for k in range(n_sites):
        out = np.kron(out, single if k == site else np.eye(2))
    return out


def hamiltonian(n_env: int, g: float = 0.3, width: float = 1.0, w_s: float = 1.0):
    """Full H, environment H_B and the list of environment energies. Site 0 is the system qubit."""
    sites = n_env + 1
    w_env = np.linspace(w_s - width / 2, w_s + width / 2, n_env) if n_env > 1 else np.array([w_s])
    gj = g / math.sqrt(n_env)
    dim = 2 ** sites
    h_b = np.zeros((dim, dim))
    for j in range(n_env):
        h_b += w_env[j] * _op(N_OP, j + 1, sites)
    h = w_s * _op(N_OP, 0, sites) + h_b
    lower_s = _op(SM, 0, sites)
    for j in range(n_env):
        lower_j = _op(SM, j + 1, sites)
        h += gj * (lower_s.T @ lower_j + lower_j.T @ lower_s)
    return h, h_b, w_env


def initial_state(n_env: int, beta: float, w_env: np.ndarray, p_excited: float = 1.0) -> np.ndarray:
    rho_s = np.diag([1.0 - p_excited, p_excited])
    rho = rho_s
    for w in w_env:
        pe = 1.0 / (1.0 + math.exp(beta * w))
        rho = np.kron(rho, np.diag([1.0 - pe, pe]))
    return rho


def entropy(rho: np.ndarray) -> float:
    ev = np.linalg.eigvalsh(0.5 * (rho + rho.conj().T))
    ev = ev[ev > 1e-15]
    return float(-np.sum(ev * np.log(ev)))


def split(rho: np.ndarray, n_env: int):
    """Reduced states of system (site 0) and environment."""
    r = rho.reshape(2, 2 ** n_env, 2, 2 ** n_env)
    rho_s = np.einsum("aibi->ab", r)
    rho_e = np.einsum("aiaj->ij", r)
    return rho_s, rho_e


def negativity(rho: np.ndarray, n_env: int) -> float:
    r = rho.reshape(2, 2 ** n_env, 2, 2 ** n_env).transpose(2, 1, 0, 3).reshape(rho.shape)
    ev = np.linalg.eigvalsh(0.5 * (r + r.conj().T))
    return float(-np.sum(ev[ev < 0]))


class Run:
    def __init__(self, n_env: int, beta: float, g: float = 0.3, width: float = 1.0, p_excited: float = 1.0):
        self.n_env, self.beta = n_env, beta
        self.h, self.h_b, self.w_env = hamiltonian(n_env, g, width)
        self.evals, self.evecs = np.linalg.eigh(self.h)
        self.rho0 = initial_state(n_env, beta, self.w_env, p_excited)
        self.rho0_eig = self.evecs.T @ self.rho0 @ self.evecs
        rs0, re0 = split(self.rho0, n_env)
        self.s_s0 = entropy(rs0)
        self.e_b0 = float(np.trace(self.h_b @ self.rho0))
        self.log_z = float(np.sum([math.log1p(math.exp(-beta * w)) for w in self.w_env]))
        self.re0 = re0

    def rho(self, t: float) -> np.ndarray:
        ph = np.exp(-1j * self.evals * t)
        r = (ph[:, None] * self.rho0_eig) * ph.conj()[None, :]
        return self.evecs @ r @ self.evecs.T

    def ledger(self, t: float) -> dict:
        rho = self.rho(t)
        rs, re = split(rho, self.n_env)
        s_s, s_e = entropy(rs), entropy(re)
        e_b = float(np.real(np.trace(self.h_b @ rho)))
        q = e_b - self.e_b0
        sigma = (s_s - self.s_s0) + self.beta * q
        s_se = self.s_s0 + entropy(self.re0)  # unitary: joint entropy is constant
        i_mut = s_s + s_e - s_se
        d_rel = -s_e + self.beta * e_b + self.log_z
        return {"t": t, "Sigma": sigma, "I": i_mut, "D": d_rel, "Q": q, "S_S": s_s,
                "p_exc": float(np.real(rs[1, 1])), "neg": negativity(rho, self.n_env)}


def relative_entropy_matrix(rho: np.ndarray, sigma: np.ndarray) -> float:
    """S(rho || sigma) by matrix logarithms (second route for D)."""
    ev, vec = np.linalg.eigh(0.5 * (rho + rho.conj().T))
    ev = np.clip(ev, 0.0, None)
    log_rho = (vec * np.log(np.where(ev > 1e-300, ev, 1.0))) @ vec.conj().T
    es, vs = np.linalg.eigh(sigma)
    log_sig = (vs * np.log(es)) @ vs.conj().T
    return float(np.real(np.trace(rho @ (log_rho - log_sig))))
