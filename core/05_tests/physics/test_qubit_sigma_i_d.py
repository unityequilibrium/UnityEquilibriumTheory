"""Physics tests for wave SD3 (03_lanes/open_system/uet_qubit_sigma_i_d.py)."""

from __future__ import annotations

import importlib.util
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
RNG = np.random.default_rng(37)
# (n_env, beta, t, g, p_excited)
CASES = [(int(RNG.integers(1, 4)), float(RNG.uniform(0.2, 6.0)), float(RNG.uniform(0.0, 12.0)),
          float(RNG.uniform(0.05, 0.6)), float(RNG.uniform(0.5, 1.0))) for _ in range(20)]


def _gibbs_env(run):
    re0 = qb.split(run.rho0, run.n_env)[1]
    diag = np.ones(1)
    for w in run.w_env:
        pe = 1.0 / (1.0 + math.exp(run.beta * w))
        diag = np.kron(diag, np.array([1.0 - pe, pe]))
    return np.diag(diag), re0


@pytest.mark.parametrize("n,beta,t,g,p", CASES)
def test_sigma_equals_i_plus_d_with_matrix_relative_entropy(n, beta, t, g, p):
    """Second route: D from matrix logarithms, I from three entropies, Sigma from heat; Sigma = I + D."""
    run = qb.Run(n, beta, g=g, p_excited=p)
    r = run.ledger(t)
    gibbs, re0 = _gibbs_env(run)
    assert np.allclose(re0, gibbs, atol=1e-14)
    d2 = qb.relative_entropy_matrix(qb.split(run.rho(t), n)[1], gibbs)
    assert d2 == pytest.approx(r["D"], rel=1e-8, abs=1e-10)
    assert r["Sigma"] == pytest.approx(r["I"] + d2, rel=1e-8, abs=1e-10)


@pytest.mark.parametrize("n,beta,t,g,p", CASES)
def test_bounds_second_law_and_araki_lieb(n, beta, t, g, p):
    r = qb.Run(n, beta, g=g, p_excited=p).ledger(t)
    assert r["Sigma"] >= -1e-10 and r["D"] >= -1e-10 and r["I"] >= -1e-10
    assert r["I"] <= 2 * r["S_S"] + 1e-9  # Araki-Lieb: I(S:E) <= 2 S(rho_S) for every state
    assert r["I"] <= 2 * math.log(2.0) + 1e-9


@pytest.mark.parametrize("n,beta,t,g,p", CASES)
def test_energy_and_excitation_number_conserved(n, beta, t, g, p):
    run = qb.Run(n, beta, g=g, p_excited=p)
    rho = run.rho(t)
    assert np.real(np.trace(run.h @ rho)) == pytest.approx(np.real(np.trace(run.h @ run.rho0)), abs=1e-12)
    num = sum(qb._op(qb.N_OP, k, n + 1) for k in range(n + 1))
    assert np.real(np.trace(num @ rho)) == pytest.approx(np.real(np.trace(num @ run.rho0)), abs=1e-12)


def test_information_above_ln2_only_with_entanglement():
    """Separable states have I <= S(rho_S) <= ln 2; every point with I > ln 2 must show negativity > 0."""
    hits = 0
    for beta in (0.5, 1.0, 3.0, 10.0):
        run = qb.Run(3, beta)
        for t in np.linspace(0.0, 10.0, 41):
            r = run.ledger(float(t))
            if r["I"] > math.log(2.0) + 1e-9:
                hits += 1
                assert r["neg"] > 1e-6
    assert hits > 10


@pytest.mark.parametrize("t", [0.5, 2.0, 3.5, 6.0])
def test_pure_limit_i_is_twice_system_entropy(t):
    r = qb.Run(3, 60.0).ledger(t)
    assert r["I"] == pytest.approx(2 * r["S_S"], abs=1e-9)


@pytest.mark.parametrize("t", np.linspace(0.0, 10.0, 11))
def test_resonant_single_partner_is_rabi_oscillation(t):
    """Known limit through the general code: N = 1 at zero temperature, p_exc = cos^2(g t)."""
    g = 0.37
    r = qb.Run(1, 80.0, g=g).ledger(float(t))
    assert r["p_exc"] == pytest.approx(math.cos(g * t) ** 2, abs=1e-12)


def test_no_coupling_gives_no_trace():
    run = qb.Run(3, 1.0, g=0.0)
    for t in (1.0, 5.0, 9.0):
        r = run.ledger(t)
        assert abs(r["Sigma"]) < 1e-12 and abs(r["I"]) < 1e-12 and abs(r["D"]) < 1e-12


def test_early_sigma_is_quadratic_in_time():
    """Second-order perturbation: Sigma(2t) / Sigma(t) -> 4 at short times (p_excited < 1 keeps S_S smooth)."""
    run = qb.Run(3, 1.0, p_excited=0.8)
    s = [run.ledger(t)["Sigma"] for t in (0.01, 0.02, 0.04)]
    assert s[1] / s[0] == pytest.approx(4.0, rel=0.01) and s[2] / s[1] == pytest.approx(4.0, rel=0.01)
