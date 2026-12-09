"""Physics tests for wave UM1 (03_lanes/scalar_tensor/uet_unimodular_parent.py)."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
LANE = Path(__file__).resolve().parents[2] / "03_lanes/scalar_tensor"


def load(name):
    spec = importlib.util.spec_from_file_location(name, LANE / f"{name}.py")
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


um = load("uet_unimodular_parent")
vd = um.vd
RNG = np.random.default_rng(67)
CASES = [(float(RNG.uniform(1.5, 2.5)), float(RNG.uniform(0.2, 9.0)), float(RNG.uniform(-0.05, 0.05)),
          float(RNG.uniform(-0.03, 0.05)), float(RNG.uniform(0.1, 1.0)), float(RNG.uniform(-0.3, 0.3)),
          float(RNG.uniform(0.0, 0.3)), float(RNG.uniform(-0.5, 0.5))) for _ in range(20)]


def test_tau_and_lambda_equations():
    """Derivation check: varying tau gives dLambda/dt = 0, varying Lambda gives dtau/dt = a^3 (four-volume)."""
    e = um.equations()
    assert sp.simplify(e["tau"] - um.Lam.diff(um.t)) == 0
    assert sp.simplify(e["Lam"] - (um.a ** 3 - um.tau.diff(um.t))) == 0


def test_lapse_equation_is_vd1_constant():
    """Identity: the lapse equation solved for Lambda is VD1's C, symbolically."""
    e = um.equations()["N"]
    h, p = sp.symbols("H p")
    sub = {um.a.diff(um.t): um.a * h, um.psi.diff(um.t): p}
    lam_sol = sp.solve(e.subs(sub), um.Lam)[0]
    F = 1 + um.xi * um.psi ** 2
    W = um.lw + um.m2 * um.psi ** 2 / 2 + um.lam * um.psi ** 4 / 4
    c_vd1 = (3 * F * h ** 2 + 3 * h * sp.diff(F, um.psi) * p
             - (um.rm0 * um.a ** -3 + um.rr0 * um.a ** -4 + p ** 2 / 2 + W))
    assert sp.simplify(lam_sol - c_vd1) == 0


@pytest.mark.parametrize("case", CASES)
def test_lagrangian_history_equals_vd1_trace_free_history(case):
    """Second route: Euler-Lagrange equations of the unimodular action give VD1's H(N) and psi(N)."""
    le, m2, lam, xi, psi0, pi0, rr, c = case
    m = vd.Model(lambda_eff=le, m2=m2, lam=lam, xi=xi)
    h0 = vd.h_from_constraint(m, psi0, pi0, 1.0, rr, 0.0, c)
    n_v, ys_v = vd.integrate(m, [h0, psi0, pi0, rr, 0.0], 0.0, 0.6, steps=600, rho_m_today=1.0)
    _, ys_h, lam_ht = um.integrate_ht(m, 1.0, h0, psi0, pi0, 0.0, 0.6, 600, 1.0, rr)
    assert lam_ht == pytest.approx(c, abs=1e-10)
    assert ys_h[-1, 1] == pytest.approx(ys_v[-1, 0], rel=1e-9)
    assert ys_h[-1, 2] == pytest.approx(ys_v[-1, 1], rel=1e-9, abs=1e-12)
    assert ys_h[-1, 0] == pytest.approx(math.exp(0.6), rel=1e-9)


@pytest.mark.parametrize("case", CASES[:10])
def test_constant_vacuum_term_never_acts(case):
    """Physics of 'only differences': adding c0 to W with the same initial state leaves the history unchanged;
    Lambda absorbs -c0."""
    le, m2, lam, xi, psi0, pi0, rr, c = case
    c0 = float(RNG.uniform(-50.0, 50.0))
    m = vd.Model(lambda_eff=le, m2=m2, lam=lam, xi=xi)
    m_shift = vd.Model(lambda_eff=le + c0, m2=m2, lam=lam, xi=xi)
    h0 = vd.h_from_constraint(m, psi0, pi0, 1.0, rr, 0.0, c)
    _, ys1, l1 = um.integrate_ht(m, 1.0, h0, psi0, pi0, 0.0, 0.5, 300, 1.0, rr)
    _, ys2, l2 = um.integrate_ht(m_shift, 1.0, h0, psi0, pi0, 0.0, 0.5, 300, 1.0, rr)
    assert l2 - l1 == pytest.approx(-c0, rel=1e-10)
    assert np.allclose(ys1, ys2, rtol=1e-10, atol=1e-12)


@pytest.mark.parametrize("case", CASES[:10])
def test_lambda_is_conserved_along_the_lagrangian_history(case):
    """Bianchi identity: the lapse-equation value of Lambda stays fixed along solutions of the a and psi equations."""
    le, m2, lam, xi, psi0, pi0, rr, c = case
    m = vd.Model(lambda_eff=le, m2=m2, lam=lam, xi=xi)
    h0 = vd.h_from_constraint(m, psi0, pi0, 1.0, rr, 0.0, c)
    _, ys, lam_ht = um.integrate_ht(m, 1.0, h0, psi0, pi0, 0.0, 0.8, 800, 1.0, rr)
    for a_, h, p, pi in ys[::200]:
        assert um.lambda_from_data(m, a_, h, p, pi, 1.0, rr) == pytest.approx(lam_ht, abs=1e-8 * (1 + abs(le)))
