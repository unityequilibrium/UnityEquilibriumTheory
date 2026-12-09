"""Physics tests for wave SD4 (03_lanes/open_system/uet_qubit_darwinism.py)."""

from __future__ import annotations

import importlib.util
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANE = Path(__file__).resolve().parents[2] / "03_lanes/open_system"


def load(name):
    spec = importlib.util.spec_from_file_location(name, LANE / f"{name}.py")
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


qb = load("uet_qubit_sigma_i_d")
dw = load("uet_qubit_darwinism")
LN2 = math.log(2.0)
RNG = np.random.default_rng(41)
# (n_env, beta, g, t)
LOOK = [(int(RNG.integers(2, 5)), float(RNG.uniform(0.3, 6.0)), float(RNG.uniform(0.2, 4.0)),
         float(RNG.uniform(0.0, 3.0))) for _ in range(20)]
EXCH = [(int(RNG.integers(2, 5)), float(RNG.uniform(0.3, 6.0)), float(RNG.uniform(0.1, 0.6)),
         float(RNG.uniform(0.0, 8.0))) for _ in range(20)]


@pytest.mark.parametrize("n,beta,g,t", EXCH)
def test_reduce_matches_split_and_keeps_trace(n, beta, g, t):
    rho = qb.Run(n, beta, g=g).rho(t)
    rs, re = qb.split(rho, n)
    assert np.allclose(dw.reduce(rho, n + 1, [0]), rs, atol=1e-13)
    assert np.allclose(dw.reduce(rho, n + 1, list(range(1, n + 1))), re, atol=1e-13)
    for k in range(1, n + 1):
        assert np.trace(dw.reduce(rho, n + 1, [k])).real == pytest.approx(1.0, abs=1e-13)


@pytest.mark.parametrize("n,beta,g,t", EXCH)
def test_fragment_information_grows_with_fragment(n, beta, g, t):
    """Strong subadditivity: adding a qubit to F never lowers I(S:F)."""
    rho = qb.Run(n, beta, g=g).rho(t)
    for m in range(1, n):
        for f in itertools.combinations(range(n), m):
            base = dw.fragment_info(rho, n, f)
            for j in set(range(n)) - set(f):
                assert dw.fragment_info(rho, n, f + (j,)) >= base - 1e-10


@pytest.mark.parametrize("n,t", [(3, 1.3), (4, 2.7), (5, 3.1), (4, 6.0), (3, 0.4)])
def test_pure_state_symmetry(n, t):
    """Cold environment (pure global state): I(S:F) + I(S:F') = 2 S_S for every split of the environment."""
    rho = qb.Run(n, 200.0, g=0.3).rho(t)
    s_s = qb.entropy(qb.split(rho, n)[0])
    for m in range(1, n):
        for f in itertools.combinations(range(n), m):
            rest = tuple(sorted(set(range(n)) - set(f)))
            assert dw.fragment_info(rho, n, f) + dw.fragment_info(rho, n, rest) == pytest.approx(2 * s_s, abs=1e-9)


@pytest.mark.parametrize("n,t", [(3, 1.0), (4, 2.75), (5, 2.0), (6, 3.3)])
def test_exchange_single_qubit_information_from_amplitudes(n, t):
    """Second route: cold exchange keeps one excitation, psi = a|1,0..> + sum_j c_j |0,1_j>, so
    I(S:j) = h2(|a|^2) + h2(|c_j|^2) - h2(1 - |a|^2 - |c_j|^2)."""
    run = qb.Run(n, 200.0, g=0.3)
    psi0 = np.zeros(2 ** (n + 1))
    psi0[2 ** n] = 1.0
    psi = run.evecs @ (np.exp(-1j * run.evals * t) * (run.evecs.T @ psi0))
    rho = qb.Run(n, 200.0, g=0.3).rho(t)
    a2 = abs(psi[2 ** n]) ** 2
    for j in range(n):
        c2 = abs(psi[2 ** (n - 1 - j)]) ** 2
        ref = dw.h2(a2) + dw.h2(c2) - dw.h2(max(0.0, 1 - a2 - c2))
        assert dw.fragment_info(rho, n, (j,)) == pytest.approx(ref, abs=1e-9)


@pytest.mark.parametrize("n,beta,g,t", LOOK)
def test_look_only_sigma_equals_i_plus_d(n, beta, g, t):
    """Esposito et al. 2010 for the control coupling, D by matrix logarithms as an independent route."""
    lo = dw.LookOnly(n, beta, g=g)
    r = lo.ledger(t)
    pe = 1.0 / (1.0 + math.exp(beta))
    gibbs = np.diag(np.ones(1))
    for _ in range(n):
        gibbs = np.kron(gibbs, np.diag([1 - pe, pe]))
    d2 = qb.relative_entropy_matrix(qb.split(lo.rho(t), n)[1], gibbs)
    assert d2 == pytest.approx(r["D"], rel=1e-8, abs=1e-10)
    assert r["Sigma"] == pytest.approx(r["I"] + r["D"], rel=1e-9, abs=1e-10)
    assert r["I"] <= 2 * r["S_S"] + 1e-9 and r["Sigma"] >= -1e-10


@pytest.mark.parametrize("n,beta,g,t", LOOK)
def test_look_only_keeps_system_energy(n, beta, g, t):
    """n_S commutes with H: the system's populations never change, only its coherence."""
    rs = qb.split(dw.LookOnly(n, beta, g=g).rho(t), n)[0]
    assert rs[1, 1].real == pytest.approx(0.5, abs=1e-12)


@pytest.mark.parametrize("n,h", [(2, 0.05), (3, 0.1), (4, 0.2), (5, 0.33), (4, 0.01), (6, 0.45)])
def test_hazy_environment_limit(n, h):
    """Known limit through the general path: w_E = 0, g t = pi/2 makes perfect turns, so a fragment of m < N
    qubits holds I(X; Y^m) of m noisy copies (Zwolak, Quan & Zurek 2009 setting)."""
    lo = dw.LookOnly(n, 1.0, g=1.0, w_e=0.0, h=h)
    curve = dw.partial_information(lo.rho(math.pi / 2), n, average=False)
    for m in range(1, n):
        assert curve[m] == pytest.approx(dw.hazy_copies_info(m, h), rel=1e-9, abs=1e-12)


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_perfect_copies_give_plateau_and_full_redundancy(n):
    lo = dw.LookOnly(n, 1.0, g=1.0, w_e=0.0, h=0.0)
    curve = dw.partial_information(lo.rho(math.pi / 2), n, average=False)
    assert np.allclose(curve[1:n], LN2, atol=1e-10)
    assert curve[n] == pytest.approx(2 * LN2, abs=1e-10)
    assert dw.redundancy(curve, LN2) == pytest.approx(n)


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_hot_environment_holds_no_copy(n):
    """h = 1/2: turns do nothing to a maximally mixed qubit; no proper fragment learns anything."""
    lo = dw.LookOnly(n, 1.0, g=1.0, w_e=0.0, h=0.5)
    curve = dw.partial_information(lo.rho(math.pi / 2), n, average=False)
    assert np.allclose(curve[1:n], 0.0, atol=1e-10)
    assert curve[n] == pytest.approx(LN2, abs=1e-10)


@pytest.mark.parametrize("n,beta", [(2, 1.0), (3, 2.0), (4, 5.0), (3, 0.5), (5, 3.0)])
def test_record_cost_formula_in_strong_coupling_limit(n, beta):
    """g >> w_E: Sigma -> ln 2 + N c(h) and a single copy holds a(h) = ln 2 - h2(h)."""
    lo = dw.LookOnly(n, beta, g=2000.0)
    t = lo.t_star()
    h = 1.0 / (1.0 + math.exp(beta))
    r = lo.ledger(t)
    assert r["Sigma"] == pytest.approx(LN2 + n * dw.copy_cost(h), abs=1e-4)
    assert dw.fragment_info(lo.rho(t), n, (0,)) == pytest.approx(dw.copy_info(h), abs=1e-4)


def test_copy_information_at_most_half_its_cost():
    hs = np.linspace(1e-4, 0.5 - 1e-4, 4001)
    ratio = np.array([dw.copy_info(h) / dw.copy_cost(h) for h in hs])
    assert np.all(ratio <= 0.5 + 1e-9)
    assert ratio[-1] == pytest.approx(0.5, abs=1e-6)


def test_cold_exchange_has_no_plateau_and_single_share_falls_with_n():
    shares = []
    for n in (3, 4, 5):
        best, curve = dw.exchange_curve(n, 30.0)
        assert dw.redundancy(curve, best["S_S"]) <= 2.0 + 1e-12
        shares.append(curve[1] / best["S_S"])
    assert shares[0] > shares[1] > shares[2]
