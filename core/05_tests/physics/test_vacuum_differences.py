"""Physics tests for wave VD1 (03_lanes/scalar_tensor/uet_vacuum_differences.py)."""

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


vd = load("uet_vacuum_differences")
c1 = load("uet_frw_background")
RNG = np.random.default_rng(53)
CASES = [(float(RNG.uniform(1.5, 2.5)), float(RNG.uniform(0.2, 9.0)), float(RNG.uniform(-0.05, 0.05)),
          float(RNG.uniform(-0.03, 0.05)), float(RNG.uniform(0.1, 1.0)), float(RNG.uniform(0.0, 0.3)),
          float(RNG.uniform(0.0, 3.0)), float(RNG.uniform(0.0, 5.0))) for _ in range(20)]
# (lambda_eff, m2, lam, xi, psi_i, pi_i, rho_v0, gamma)


def test_integration_constant_is_conserved_identically():
    """Derivation check: dC/dt = 0 from the trace-free equations alone, for any state (not only on C = 0)."""
    H, psi, pi, rm, rr, rv, xi, lam_e, m2, lam, g = sp.symbols("H psi pi rho_m rho_r rho_v xi Lambda m2 lam gamma")
    m = vd.Model(lam_e, m2, lam, xi, g)
    y = [H, psi, pi, rr, rv]
    r = vd.rates(m, y, rm)
    c = vd.constant_c(m, y, rm)
    dc = (sp.diff(c, H) * r[0] + sp.diff(c, psi) * r[1] + sp.diff(c, pi) * r[2] + sp.diff(c, rr) * r[3]
          + sp.diff(c, rv) * r[4] + sp.diff(c, rm) * (-3 * H * rm))
    assert sp.simplify(sp.together(dc)) == 0


@pytest.mark.parametrize("le,m2,lam,xi,psi_i,pi_i,rv,g", CASES)
def test_constant_stays_constant_along_solutions(le, m2, lam, xi, psi_i, pi_i, rv, g):
    m = vd.Model(le, m2, lam, xi, g)
    n_i = -math.log(4.0)
    rho_m, rho_r = math.exp(-3 * n_i), 1e-3 * math.exp(-4 * n_i)
    h0 = vd.h_from_constraint(m, psi_i, pi_i, rho_m, rho_r, rv, 0.37)
    N, ys = vd.integrate(m, [h0, psi_i, pi_i, rho_r, rv], n_i, 0.5, steps=3000)
    cs = np.array([vd.constant_c(m, ys[k], math.exp(-3 * N[k])) for k in range(len(N))])
    assert np.max(np.abs(cs - 0.37)) < 1e-7


@pytest.mark.parametrize("le,m2,lam,xi,psi_i,pi_i,rv,g", CASES[:10])
def test_absolute_vacuum_energy_does_not_curve_space(le, m2, lam, xi, psi_i, pi_i, rv, g):
    """Same initial H and fields: a constant added to W, or a vacuum that never decays, changes nothing."""
    n_i = -math.log(3.0)
    rho_r = 1e-3 * math.exp(-4 * n_i)
    base = vd.Model(le, m2, lam, xi, 0.0)
    shifted = vd.Model(le + 1.0e3, m2, lam, xi, 0.0)
    y0 = [2.5, psi_i, pi_i, rho_r, 0.0]
    _, a = vd.integrate(base, y0, n_i, 0.3, steps=1500)
    _, b = vd.integrate(shifted, y0, n_i, 0.3, steps=1500)
    _, c = vd.integrate(base, [2.5, psi_i, pi_i, rho_r, 50.0 + rv], n_i, 0.3, steps=1500)
    assert np.allclose(a[:, :4], b[:, :4], rtol=0, atol=1e-12)
    assert np.allclose(a[:, :4], c[:, :4], rtol=0, atol=1e-12)


@pytest.mark.parametrize("xi,psi_i,mh", [(0.0, 0.5, 1.0), (0.01, 0.4, 2.0), (-0.02, 0.3, 1.5), (0.02, 0.6, 3.0)])
def test_choosing_c_zero_is_wave_c1(xi, psi_i, mh):
    """Second route: wave C1 solves the constraint; the trace-free system with C = 0 from the same start agrees."""
    bg = c1.Background(lambda_eff=2.2, m2=mh * mh, lam=0.0, xi=xi)
    n_c1, y_c1 = c1.integrate(bg, psi_i, z_i=9.0, steps=4000)
    m = vd.Model(2.2, mh * mh, 0.0, xi)
    n_i = n_c1[0]
    h0 = vd.h_from_constraint(m, psi_i, 0.0, math.exp(-3 * n_i), 0.0, 0.0, 0.0)
    _, ys = vd.integrate(m, [h0, psi_i, 0.0, 0.0, 0.0], n_i, 0.0, steps=4000)
    assert np.max(np.abs(ys[:, 1] - y_c1[:, 0])) < 1e-8
    assert np.max(np.abs(ys[:, 2] - y_c1[:, 1])) < 1e-8


@pytest.mark.parametrize("drop", [5.0, 40.0, 300.0])
def test_a_drop_of_vacuum_energy_curves_space(drop):
    """Known limits through the general path: before the drop the expansion rate is sqrt((C + W0 + drop)/3),
    long after it sqrt((C + W0)/3); the drop goes into radiation and dilutes."""
    lam_e, c = 1.0, 0.5
    m = vd.Model(lam_e, 1.0, 0.0, 0.0, gamma=0.0)
    n_i = 2.0  # far future: matter and radiation are negligible
    rho_m = math.exp(-3 * n_i)
    h0 = vd.h_from_constraint(m, 0.0, 0.0, rho_m, 0.0, drop, c)
    assert h0 == pytest.approx(math.sqrt((c + lam_e + drop + rho_m) / 3.0), rel=1e-12)
    m_decay = vd.Model(lam_e, 1.0, 0.0, 0.0, gamma=2.0 * h0)
    N, ys = vd.integrate(m_decay, [h0, 0.0, 0.0, 0.0, drop], n_i, n_i + 20.0, steps=8000)
    assert ys[-1, 0] == pytest.approx(math.sqrt((c + lam_e) / 3.0), rel=1e-6)
    assert ys[-1, 4] < 1e-9 * drop


def test_parent_lambda_splits_into_constant_and_psi_mass():
    """F(psi) Lambda = Lambda + xi Lambda psi^2: only the psi-independent part drops; 2 xi Lambda stays in m2."""
    p, xi, L, mpsi = sp.symbols("psi xi Lambda m_psi")
    W = (1 + xi * p ** 2) * L + mpsi ** 2 * p ** 2 / 2
    dropped = W - W.subs(p, 0)
    assert sp.simplify(sp.diff(dropped, p, 2).subs(p, 0) - (mpsi ** 2 + 2 * xi * L)) == 0
    assert sp.diff(W, L) != 0 and sp.diff(sp.diff(W, p), L) != 0


def test_transition_drop_sizes():
    """Tree-level Higgs depth lambda v^4 / 4 with lambda = m_H^2 / (2 v^2) equals m_H^2 v^2 / 8."""
    r = vd.transition_ratios()
    lam_h = vd.M_H ** 2 / (2 * vd.V_HIGGS ** 2)
    assert r["electroweak_GeV4"] == pytest.approx(lam_h * vd.V_HIGGS ** 4 / 4, rel=1e-12)
    assert 1e54 < r["electroweak_ratio"] < 1e55
    assert 1e43 < r["qcd_ratio"][0] < r["qcd_ratio"][1] < 1e45
