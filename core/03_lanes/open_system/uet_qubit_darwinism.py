"""Wave SD4 (topic 0.13): does the SD3 qubit leave copies of itself in its environment (quantum Darwinism)?

Question (author, chat 2026-12-09: "หา plateau ใน SD3", then "คำนวณเลย"): when the qubit of wave SD3 entangles with
its environment, is the readable part I(S:F) held in many small pieces of the environment (a plateau at H(S), many
copies) or only by the environment as a whole? A "look-only" control coupling is computed beside it, and for the
control the ledger Sigma = I + D shows what the records cost.

Established models used:
- Zurek 2009 (Nature Phys. 5, 181; abstract read) and Ollivier, Poulin & Zurek 2004 [recall]: partial information
  I(S:F) against fragment size; a plateau at H(S) reached by small fragments means redundant records,
  redundancy R_delta = N / m_delta, m_delta the smallest fragment with I >= (1 - delta) H(S); delta = 0.1 is the
  field's usual choice.
- Blume-Kohout & Zurek 2004 [snippet]: an energy-exchanging bath can hold the information globally, without a plateau.
- Zwolak, Quan & Zurek 2009 [snippet]: a "hazy" (mixed) environment lowers each copy to ln 2 - h2(h).
- Esposito, Lindenberg & Van den Broeck 2010 (abstract read): Sigma = dS_S + beta Q = I(S:E) + D(rho_E || rho_E^eq).
- Pure global state: I(S:F) + I(S:F') = 2 S(rho_S) for F' the rest of the environment (standard identity [recall]).

Models (AI choices), units hbar = k = 1, N environment qubits:
- Exchange (wave SD3): S starts excited, environment thermal at beta, energies over [1 - W/2, 1 + W/2],
  H_int = sum_j (g / sqrt N)(s+_S s-_j + h.c.). Fragments of size m are averaged over all subsets.
- Look-only control: S starts in (|0> + |1>)/sqrt 2, environment qubits all at energy w_E, thermal at beta
  (excited share h = 1 / (1 + e^{beta w_E})), H = w_S n_S + w_E sum_j n_j + g n_S sum_j sigma_x^j: each environment
  qubit turns only when S is 1. n_S is conserved, so S's energy never changes; the records are made of
  environment flips. Reported at t* = pi / (2 Omega), Omega = sqrt(g^2 + w_E^2 / 4), the first full turn.
[AI derivation] If the environment starts diagonal in its own energy basis (thermal) and [H_int, H_B] = 0 with a
non-degenerate H_B, nothing changes in the environment and no record forms: with a thermal environment a record
needs H_int that moves environment energy, so Q != 0 is part of making a record in these models.

Results [AI derivation; scan() with N = 4-7, beta w = 0.5, 1, 2, 5, 30; checked in
core/05_tests/physics/test_qubit_darwinism.py]. Note: for a pure global state I(S:F) + I(S:F') = 2 S_S, so a
half-size fragment always holds S_S and R_delta >= 2 is automatic for even N; a plateau means R_delta > 2.
1. Exchange (SD3) has no plateau in any case: R_delta <= 2 everywhere. Cold (beta w = 30) the mean share of one
   environment qubit, I(S:F_1) / S_S, falls with N: 0.59, 0.50, 0.44, 0.39 for N = 4, 5, 6, 7; hot (beta w = 0.5)
   it is 0.12-0.07 and I grows almost linearly with m. The energy quantum is shared out, not copied
   (as Blume-Kohout & Zurek 2004 describe).
2. Look-only, cold (beta w_E >= 5) and strong (g >= 3 w_E): plateau at 1 bit from one qubit on
   (I(S:F_1) = 0.92-0.998 ln 2), R_delta = N (4 to 7). At g = w_E the copies are partial (0.80-0.86 ln 2),
   R = N / 2. At beta w_E = 2 the copies are hazy (0.47 ln 2 each), R = 1.2-1.4; at beta w_E <= 1 no plateau,
   each copy 0.04-0.16 ln 2 = ln 2 - h2(h) (Zwolak, Quan & Zurek's hazy environment).
3. Cost of the records (look-only, perfect turns): Sigma = ln 2 + N c(h), c(h) = (1/2)(1 - 2h) ln((1 - h)/h) per
   copy, while the whole environment's I stays at 2 ln 2. At N = 7, beta w_E = 5: Sigma = 17.9, I = 1.39,
   I / Sigma = 0.08; at beta w_E = 30: Sigma = 105, I / Sigma = 0.013. The redundant copies are paid for in D:
   I(S:E) counts the record once, Sigma counts every copy.
4. One copy's own information a(h) = ln 2 - h2(h) never exceeds c(h) / 2 on the tested grid, approaching 1/2 only
   in the hot limit where a copy holds almost nothing (a / c = 0.49 at beta w_E = 0.5, 0.26 at 5, 0.05 at 30):
   cleaner copies cost more per bit.

What this does NOT fix: finite N (4-7); the couplings, energies and the "look-only" form are AI choices; results are
at one time per model. Not UET-distinct: standard decoherence theory and quantum Darwinism.
"""

from __future__ import annotations

import itertools
import math

import numpy as np

try:  # loaded as a package module or by file path in tests
    from . import uet_qubit_sigma_i_d as qb  # type: ignore
except ImportError:  # pragma: no cover
    import importlib.util
    import sys
    from pathlib import Path

    _p = Path(__file__).resolve().parent / "uet_qubit_sigma_i_d.py"
    _spec = importlib.util.spec_from_file_location("uet_qubit_sigma_i_d", _p)
    qb = sys.modules.setdefault("uet_qubit_sigma_i_d", importlib.util.module_from_spec(_spec))
    _spec.loader.exec_module(qb)

LN2 = math.log(2.0)
SX = np.array([[0.0, 1.0], [1.0, 0.0]])


def h2(p: float) -> float:
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -p * math.log(p) - (1 - p) * math.log(1 - p)


def reduce(rho: np.ndarray, n_sites: int, keep: list[int]) -> np.ndarray:
    """Reduced state on the sites in keep (in that order); every other site is traced out."""
    keep = list(keep)
    rest = [k for k in range(n_sites) if k not in keep]
    dk, dr = 2 ** len(keep), 2 ** len(rest)
    perm = keep + rest
    t = rho.reshape([2] * (2 * n_sites)).transpose(perm + [p + n_sites for p in perm])
    return np.einsum("aibi->ab", t.reshape(dk, dr, dk, dr))


def fragment_info(rho: np.ndarray, n_env: int, fragment) -> float:
    """I(S:F) = S(S) + S(F) - S(SF); site 0 is the system, environment qubit j is site j + 1."""
    sites = n_env + 1
    f = [j + 1 for j in fragment]
    if not f:
        return 0.0
    return (qb.entropy(reduce(rho, sites, [0])) + qb.entropy(reduce(rho, sites, f))
            - qb.entropy(reduce(rho, sites, [0] + f)))


def partial_information(rho: np.ndarray, n_env: int, average: bool = True) -> np.ndarray:
    """Mean I(S:F) over fragments of size m = 0..N (all subsets if average, else the first m qubits)."""
    out = np.zeros(n_env + 1)
    for m in range(1, n_env + 1):
        subs = list(itertools.combinations(range(n_env), m)) if average else [tuple(range(m))]
        out[m] = float(np.mean([fragment_info(rho, n_env, s) for s in subs]))
    return out


def redundancy(curve: np.ndarray, h_s: float, delta: float = 0.1) -> float:
    """R_delta = N / m_delta, m_delta the smallest fragment with I >= (1 - delta) H(S); 0 if none reaches it."""
    n = len(curve) - 1
    if h_s <= 1e-12:
        return 0.0
    for m in range(1, n + 1):
        if curve[m] >= (1 - delta) * h_s - 1e-12:
            return n / m
    return 0.0


class LookOnly:
    """Control: environment qubit j turns (sigma_x) only when the system is 1; system energy is conserved."""

    def __init__(self, n_env: int, beta: float, g: float = 1.0, w_e: float = 1.0, w_s: float = 1.0,
                 h: float | None = None):
        self.n_env, self.beta, self.g, self.w_e = n_env, beta, g, w_e
        sites = n_env + 1
        dim = 2 ** sites
        self.h_b = np.zeros((dim, dim))
        hint = np.zeros((dim, dim))
        n_s = qb._op(qb.N_OP, 0, sites)
        for j in range(n_env):
            self.h_b += w_e * qb._op(qb.N_OP, j + 1, sites)
            hint += g * n_s @ qb._op(SX, j + 1, sites)
        self.h = w_s * n_s + self.h_b + hint
        self.evals, self.evecs = np.linalg.eigh(self.h)
        self.h_exc = h if h is not None else 1.0 / (1.0 + math.exp(beta * w_e))
        plus = 0.5 * np.ones((2, 2))
        rho = plus
        env1 = np.diag([1.0 - self.h_exc, self.h_exc])
        for _ in range(n_env):
            rho = np.kron(rho, env1)
        self.rho0 = rho
        self.rho0_eig = self.evecs.T @ rho @ self.evecs
        self.e_b0 = float(np.trace(self.h_b @ rho))
        self.s_e0 = n_env * h2(self.h_exc)
        self.log_z = n_env * math.log1p(math.exp(-beta * w_e)) if h is None else float("nan")

    def t_star(self) -> float:
        return math.pi / (2.0 * math.sqrt(self.g ** 2 + self.w_e ** 2 / 4.0))

    def rho(self, t: float) -> np.ndarray:
        ph = np.exp(-1j * self.evals * t)
        return self.evecs @ ((ph[:, None] * self.rho0_eig) * ph.conj()[None, :]) @ self.evecs.T

    def ledger(self, t: float) -> dict:
        rho = self.rho(t)
        rs, re = qb.split(rho, self.n_env)
        s_s, s_e = qb.entropy(rs), qb.entropy(re)
        e_b = float(np.real(np.trace(self.h_b @ rho)))
        q = e_b - self.e_b0
        sigma = s_s + self.beta * q  # S starts pure
        i_mut = s_s + s_e - self.s_e0
        d_rel = -s_e + self.beta * e_b + self.log_z
        return {"t": t, "Sigma": sigma, "I": i_mut, "D": d_rel, "Q": q, "S_S": s_s}


def hazy_copies_info(m: int, h: float) -> float:
    """Classical reference (Zwolak, Quan & Zurek 2009 setting): fair bit X, m copies Y_j = X xor noise(h).
    I(X; Y^m) = H(Y^m) - m h2(h). Equals the fragment information of a perfect look-only record
    (w_E = 0, g t = pi / 2) for m < N."""
    hy = 0.0
    for k in range(m + 1):
        p = 0.5 * (h ** k * (1 - h) ** (m - k) + h ** (m - k) * (1 - h) ** k)
        if p > 0:
            hy -= math.comb(m, k) * p * math.log(p)
    return hy - m * h2(h)


def copy_cost(h: float) -> float:
    """beta Q per environment qubit for a perfect look-only turn: the qubit turns with probability 1/2 (system is 1
    half the time) and each turn raises its mean energy by w_E (1 - 2h); beta w_E = ln((1 - h) / h)."""
    return 0.5 * (1.0 - 2.0 * h) * math.log((1.0 - h) / h)


def copy_info(h: float) -> float:
    """Information one hazy copy holds about a fair bit: ln 2 - h2(h)."""
    return LN2 - h2(h)


def exchange_curve(n_env: int, beta: float, g: float = 0.3, width: float = 1.0, t_grid=None):
    """SD3 exchange model at the time of largest I(S:E) before the first recurrence."""
    run = qb.Run(n_env, beta, g=g, width=width)
    t_grid = np.linspace(0.5, 8.0, 31) if t_grid is None else t_grid
    best = max((run.ledger(float(t)) for t in t_grid), key=lambda r: r["I"])
    rho = run.rho(best["t"])
    curve = partial_information(rho, n_env)
    return best, curve


def scan(n_values=(4, 5, 6, 7), betas=(0.5, 1.0, 2.0, 5.0, 30.0), gs=(0.3, 1.0, 3.0, 10.0)) -> dict:
    out = {"exchange": [], "look_only": []}
    for n in n_values:
        for beta in betas:
            best, curve = exchange_curve(n, beta)
            out["exchange"].append({"N": n, "beta": beta, "t": best["t"], "S_S": best["S_S"],
                                    "curve_ln2": (curve / LN2).round(3).tolist(),
                                    "R": redundancy(curve, best["S_S"])})
            for g in gs:
                lo = LookOnly(n, beta, g=g)
                t = lo.t_star()
                rho = lo.rho(t)
                led = lo.ledger(t)
                curve = partial_information(rho, n, average=False)
                out["look_only"].append({"N": n, "beta": beta, "g": g, "t": t, "S_S": led["S_S"],
                                         "curve_ln2": (curve / LN2).round(3).tolist(),
                                         "R": redundancy(curve, led["S_S"]),
                                         "Sigma": led["Sigma"], "I": led["I"], "D": led["D"], "Q": led["Q"]})
    return out


if __name__ == "__main__":  # pragma: no cover
    import json
    import sys as _sys

    ns = tuple(int(x) for x in _sys.argv[1:]) or (4, 5, 6, 7)
    print(json.dumps(scan(n_values=ns), indent=1))
