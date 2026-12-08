"""Physics tests for wave HR1 (03_lanes/observation/uet_heat_reversal.py)."""

from __future__ import annotations

import importlib.util
import itertools
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import unitary_group

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


hr = load("observation/uet_heat_reversal.py")
fr = load("observation/uet_frame_store.py")
RNG = np.random.default_rng(1203)


def gibbs_start(rng):
    dA, dB = int(rng.integers(2, 4)), int(rng.integers(2, 4))
    EA, EB = np.sort(rng.uniform(0, 2, dA)), np.sort(rng.uniform(0, 2, dB))
    bA, bB = sorted(rng.uniform(0.2, 3, 2))
    return EA, EB, bA, bB, np.kron(hr.gibbs(EA, bA), hr.gibbs(EB, bB))


def zero_marginal_perturbation(rng, dA, dB, rho):
    """Hermitian X with Tr_A X = Tr_B X = 0, scaled so rho + X stays positive."""
    M = rng.normal(size=(dA * dB, dA * dB)) + 1j * rng.normal(size=(dA * dB, dA * dB))
    X = (M + M.conj().T).reshape(dA, dB, dA, dB)
    X = X - np.einsum("ijkj->ik", X)[:, None, :, None] * np.eye(dB)[None, :, None, :] / dB
    X = X - np.eye(dA)[:, None, :, None] * np.einsum("ijil->jl", X)[None, :, None, :] / dA
    X = X.reshape(dA * dB, dA * dB)
    lam = np.linalg.eigvalsh(rho).min() / np.abs(np.linalg.eigvalsh(X)).max()
    return 0.9 * lam * rng.uniform(0, 1) * X


# 1 ledger -------------------------------------------------------------------------------------------------------------------
def test_ledger_identity_for_any_global_unitary():
    for _ in range(30):
        EA, EB, bA, bB, rho0 = gibbs_start(RNG)
        dA, dB = len(EA), len(EB)
        rho0 = rho0 + zero_marginal_perturbation(RNG, dA, dB, rho0)
        U = unitary_group.rvs(dA * dB, random_state=RNG)
        QA, QB, dI, DA, DB = hr.ledger(rho0, U @ rho0 @ U.conj().T, EA, EB)
        lhs, rhs = bA * QA + bB * QB, dI + DA + DB
        assert abs(lhs - rhs) < 1e-10 * max(1.0, abs(lhs))
        assert DA >= -1e-12 and DB >= -1e-12


def test_ledger_terms_are_frame_store_relative_entropies_for_diagonal_states():
    for _ in range(20):
        EA, EB, bA, bB, rho0 = gibbs_start(RNG)
        dA, dB = len(EA), len(EB)
        p = np.real(np.diag(rho0)).reshape(dA, dB)
        q = RNG.dirichlet(np.ones(dA * dB)).reshape(dA, dB)
        r1 = np.diag(q.ravel()).astype(complex)
        assert abs(hr.mutual_info(r1, dA, dB) - fr.mutual_information(q)) < 1e-12
        assert abs(hr.rel_entropy(hr.ptrace(r1, dA, dB, "A"), hr.ptrace(rho0, dA, dB, "A")) - fr.relative_entropy(q.sum(1), p.sum(1))) < 1e-12


# 2 Clausius limit through the general path ----------------------------------------------------------------------------------
def energy_keeping_unitary(rng, EA, EB):
    """Random unitary inside each level of H_A + H_B (equal-spaced levels give degenerate blocks)."""
    Etot = np.add.outer(EA, EB).ravel()
    U = np.zeros((len(Etot), len(Etot)), complex)
    for e in np.unique(np.round(Etot, 12)):
        idx = np.where(np.isclose(Etot, e))[0]
        U[np.ix_(idx, idx)] = unitary_group.rvs(len(idx), random_state=rng) if len(idx) > 1 else np.exp(1j * rng.uniform(0, 6.3))
    return U


def test_uncorrelated_start_sends_heat_hot_to_cold():
    for _ in range(40):
        d = int(RNG.integers(2, 4))
        E = np.arange(d) * RNG.uniform(0.5, 2)
        bA, bB = sorted(RNG.uniform(0.2, 3, 2))
        rho0 = np.kron(hr.gibbs(E, bA), hr.gibbs(E, bB))
        U = energy_keeping_unitary(RNG, E, E)
        QA, QB, dI, DA, DB = hr.ledger(rho0, U @ rho0 @ U.conj().T, E, E)
        assert abs(QA + QB) < 1e-12
        assert dI >= -1e-12 and QA <= 1e-12


# 3 reversal and its bound ---------------------------------------------------------------------------------------------------
def test_reversal_needs_used_up_knowledge_and_obeys_the_bound():
    n_rev = 0
    for _ in range(400):
        bA, bB = sorted(RNG.uniform(0.1, 3, 2))
        g = np.kron(hr.gibbs(hr.E2, bA), hr.gibbs(hr.E2, bB))
        c = np.sqrt(np.real(g[1, 1] * g[2, 2])) * RNG.uniform(0, 0.999) * np.exp(1j * RNG.uniform(0, 2 * np.pi))
        rho0 = hr.correlated_pair(bA, bB, c)
        QA, QB, dI, DA, DB = hr.ledger(rho0, hr.exchange(rho0, RNG.uniform(0, np.pi)), hr.E2, hr.E2)
        assert abs((bB - bA) * QB - (dI + DA + DB)) < 1e-10  # Micadei eq. 5
        if QA > 1e-9:
            n_rev += 1
            assert dI < 0
            assert QA <= hr.reversal_limit(dI, bA, bB) + 1e-12
    assert n_rev > 20


def test_bound_is_reached_when_neither_side_leaves_its_gibbs_state():
    best = 0.0
    for _ in range(3000):
        bA, bB = sorted(RNG.uniform(0.1, 3, 2))
        g = np.kron(hr.gibbs(hr.E2, bA), hr.gibbs(hr.E2, bB))
        c = 1j * np.sqrt(np.real(g[1, 1] * g[2, 2])) * RNG.uniform(0, 0.999)
        rho0 = hr.correlated_pair(bA, bB, c)
        QA, QB, dI, DA, DB = hr.ledger(rho0, hr.exchange(rho0, RNG.uniform(0, 0.05)), hr.E2, hr.E2)
        if QA > 1e-12:
            best = max(best, QA / hr.reversal_limit(dI, bA, bB))
    assert best > 0.999


# 4 classical knowledge and the second route ---------------------------------------------------------------------------------
def test_classical_knowledge_also_reverses_heat_with_frame_store_information():
    d, E = 3, np.arange(3.0)
    idx = list(itertools.product(range(d), range(d)))
    n_rev = 0
    for _ in range(4000):
        bA, bB = sorted(RNG.uniform(0.1, 3, 2))
        P = np.outer(np.diag(np.real(hr.gibbs(E, bA))), np.diag(np.real(hr.gibbs(E, bB))))
        X = RNG.normal(size=(d, d))
        X -= X.mean(0)
        X -= X.mean(1)[:, None]
        P2 = P + 0.999 * np.min(P / np.maximum(np.abs(X), 1e-30)) * RNG.uniform(-1, 1) * X
        perm = list(range(d * d))
        for e in range(2 * d - 1):
            s = [i for i, (a, b) in enumerate(idx) if a + b == e]
            r = list(s)
            RNG.shuffle(r)
            for x, y in zip(s, r):
                perm[x] = y
        f = P2.ravel()
        g = np.zeros_like(f)
        g[perm] = f
        G = g.reshape(d, d)
        QA = (G.sum(1) - P2.sum(1)) @ E
        dI = fr.mutual_information(G) - fr.mutual_information(P2)
        if QA > 1e-9:
            n_rev += 1
            assert dI < 0 and QA <= hr.reversal_limit(dI, bA, bB) + 1e-12
    assert n_rev > 20


def test_exchange_heat_closed_form_matches_matrix_evolution():
    for _ in range(30):
        bA, bB = RNG.uniform(0.1, 3, 2)
        g = np.kron(hr.gibbs(hr.E2, bA), hr.gibbs(hr.E2, bB))
        c = np.sqrt(np.real(g[1, 1] * g[2, 2])) * RNG.uniform(0, 1) * np.exp(1j * RNG.uniform(0, 2 * np.pi))
        theta = RNG.uniform(0, np.pi)
        rho0 = hr.correlated_pair(bA, bB, c)
        QA = hr.ledger(rho0, hr.exchange(rho0, theta), hr.E2, hr.E2)[0]
        assert abs(QA - hr.exchange_heat(bA, bB, c, theta)) < 1e-12


def test_classical_correlation_alone_moves_no_extra_heat_in_the_exchange_model():
    for _ in range(20):
        bA, bB = sorted(RNG.uniform(0.1, 3, 2))
        g = np.kron(hr.gibbs(hr.E2, bA), hr.gibbs(hr.E2, bB))
        t = RNG.uniform(-1, 1) * 0.9 * min(np.real(g[1, 1]), np.real(g[2, 2]), np.real(g[0, 0]), np.real(g[3, 3]))
        rho0 = g + np.diag([t, -t, -t, t])
        theta = RNG.uniform(0, np.pi)
        QA = hr.ledger(rho0, hr.exchange(rho0, theta), hr.E2, hr.E2)[0]
        assert abs(QA - hr.exchange_heat(bA, bB, 0.0, theta)) < 1e-12


# 5 size ---------------------------------------------------------------------------------------------------------------------
def test_size_for_micadei_temperatures():
    assert abs(hr.heat_per_nat(4.30, 3.66) - 24.590625) < 1e-9
