"""Physics tests for core/03_lanes/scalar_tensor/uet_unimodular_frame.py: which volume the unimodular constraint fixes."""
import importlib

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
uf = importlib.import_module("core.03_lanes.scalar_tensor.uet_unimodular_frame")
pv = importlib.import_module("core.03_lanes.scalar_tensor.uet_psi_loop_vacuum")


def test_constant_acts_only_when_the_einstein_volume_is_fixed():
    """Derivation: d m_eff^2 / d c0 is 0 with the matter metric's volume fixed and -4 xi with the Einstein one."""
    assert sp.simplify(uf.dmeff2_dc0("matter_metric")) == 0
    assert sp.simplify(uf.dmeff2_dc0("einstein_metric") + 4 * uf.xi) == 0


def test_matter_metric_variant_equals_um1_numerics():
    """Second route at 20 random points: the symbolic UM1 mass equals PM2's numeric finite difference of UM1."""
    expr, (a0, h) = uf.meff2_expression("matter_metric")
    f = sp.lambdify((a0, h, uf.xi, uf.m2, uf.lam, uf.lw, uf.rm0, uf.rr0), expr, "math")
    rng = np.random.default_rng(3)
    for _ in range(20):
        lw, m2, xi, hh = rng.uniform(0, 3), rng.uniform(0.1, 2), rng.uniform(-0.5, 0.5), rng.uniform(0.5, 3)
        rho_m, rho_r = rng.uniform(0, 2), rng.uniform(0, 1)
        model = pv.vd.Model(lambda_eff=lw, m2=m2, lam=0.2, xi=xi)
        assert f(1.0, hh, xi, m2, 0.2, lw, rho_m, rho_r) == pytest.approx(
            pv.meff2_unimodular(model, hh, rho_m, rho_r), rel=1e-6, abs=1e-8)


def test_einstein_volume_variant_is_the_gr_trace_formula():
    """Known limit: fixing the Einstein volume gives m_eff^2 = m2 - xi (rho_m + 4 W(0)) for every H, as GR does."""
    expr, (a0, h) = uf.meff2_expression("einstein_metric")
    gr = uf.m2 - uf.xi * (uf.rm0 / a0 ** 3 + 4 * uf.lw)
    assert sp.simplify(expr - gr) == 0


def test_frames_agree_when_the_coupling_vanishes():
    """Limit through the general path: at xi = 0 (F = 1) the two volumes coincide, so the masses must agree."""
    e1, _ = uf.meff2_expression("matter_metric")
    e2, _ = uf.meff2_expression("einstein_metric")
    assert sp.simplify((e1 - e2).subs(uf.xi, 0)) == 0
