"""Physics tests for wave GF1 (03_lanes/open_system/uet_ledger_any_matter.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import pi
from pathlib import Path

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


gf = load("open_system/uet_ledger_any_matter.py")
RNG = np.random.default_rng(31)
DIMS = (1, 1.5, 2, 3)


@pytest.mark.parametrize("dim", DIMS)
@pytest.mark.parametrize("w,a", [tuple(x) for x in RNG.uniform([0.2, 0.5], [2, 3], size=(5, 2))])
def test_response_closed_form_and_one_temperature(w, a, dim):
    assert gf.response(w, a, dim) == pytest.approx(gf.response_numeric(w, a, dim), rel=1e-8, abs=0)
    assert gf.response(-w, a, dim) == pytest.approx(gf.response_numeric(-w, a, dim), rel=1e-8, abs=0)
    ratio = gf.response_numeric(w, a, dim) / gf.response_numeric(-w, a, dim)
    assert np.log(ratio) == pytest.approx(-2 * pi * w / a, rel=1e-8)


@pytest.mark.parametrize("dim", DIMS)
@pytest.mark.parametrize("w,a", [tuple(x) for x in RNG.uniform([0.2, 0.5], [2, 3], size=(5, 2))])
def test_friction_depends_on_the_field(w, a, dim):
    assert gf.friction(w, a, dim) == pytest.approx(gf.friction_closed(w, a, dim), rel=1e-10)


def test_scalar_case_is_the_tb1_bath():
    tb = load("open_system/uet_horizon_ledger.py")
    for w, a in ((0.5, 1.0), (1.3, 2.2)):
        assert gf.response(w, a, 1) / (4 * pi**2) == pytest.approx(tb.response(w, a), rel=1e-10)


def test_dimensions_of_the_electric_field_and_of_the_dirac_density_from_the_minkowski_vacuum():
    t, x, y, z = sp.symbols("t x y z", real=True)
    s, a = sp.symbols("s a", positive=True)
    d = 1 / (x**2 + y**2 + z**2 - t**2)
    # separation (t, x) of two points: d/dt' = -d/dt. <F_tx F_tx'> = d_t d_t' <A_x A_x> + d_x d_x' <A_t A_t>, eta = (-, +)
    along = -sp.diff(d, t, 2) + sp.diff(d, x, 2)
    path = {t: 2 / a * sp.sinh(a * s / 2), x: 0, y: 0, z: 0}  # symmetric points on the hyperbola, frame at the middle
    val = sp.simplify(along.subs(path) * sp.sinh(a * s / 2) ** 4 / a**4)
    assert val.is_number and val != 0  # sinh^-4: D = 2
    g = [sp.Matrix(m) for m in (
        [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]],
        [[0, 0, 0, 1], [0, 0, 1, 0], [0, -1, 0, 0], [-1, 0, 0, 0]],
        [[0, 0, 0, -sp.I], [0, 0, sp.I, 0], [0, sp.I, 0, 0], [-sp.I, 0, 0, 0]],
        [[0, 0, 1, 0], [0, 0, 0, -1], [-1, 0, 0, 0], [0, 1, 0, 0]])]
    sep = (t, x, y, z)
    prop = sum((g[i] * sp.diff(d, sep[i]) for i in range(4)), sp.zeros(4))  # S ~ gamma . d D
    back = sum((g[i] * -sp.diff(d, sep[i]) for i in range(4)), sp.zeros(4))
    dens = sp.simplify(-(prop * back).trace())
    val = sp.simplify(dens.subs(path) * sp.sinh(a * s / 2) ** 6 / a**6)
    assert val.is_number and val != 0  # sinh^-6: D = 3


@pytest.mark.parametrize("dim", DIMS)
@pytest.mark.parametrize("p,w,a", [tuple(x) for x in RNG.uniform([0.02, 0.2, 0.5], [0.98, 2, 3], size=(6, 3))])
def test_burn_is_t_sigma_for_every_field(p, w, a, dim):
    ts, df = gf.burn(p, w, a, dim)
    assert ts == pytest.approx(df, rel=1e-9) and ts >= 0
    eq = 1 / (1 + np.exp(2 * pi * w / a))
    assert gf.burn(eq, w, a, dim)[0] == pytest.approx(0, abs=1e-15)
    # entropy of space: heat / T plus the change of system entropy is sigma
    t = a / (2 * pi)
    net = gf.response(-w, a, dim) * p - gf.response(w, a, dim) * (1 - p)
    ds_sys = -net * np.log((1 - p) / p)
    assert (w * net / t + ds_sys) * t == pytest.approx(ts, rel=1e-9)


@pytest.mark.parametrize("seed", range(20))
def test_maxwell_null_flux_is_a_square(seed):
    r = np.random.default_rng(seed)
    m = r.normal(size=(4, 4))
    f = m - m.T
    n = r.normal(size=3)
    k = np.concatenate([[1.0], n / np.linalg.norm(n)])
    eta = np.diag([-1.0, 1, 1, 1])
    flux = gf.maxwell_flux(f, k, eta)
    fk = k @ f
    assert flux >= -1e-12
    # k . (k F) = 0, so F_k is spacelike or along k: the flux is the square of its transverse part
    e1 = np.linalg.svd(n[None, :])[2][1:]
    assert flux == pytest.approx(float(np.sum((e1 @ fk[1:]) ** 2)), rel=1e-9, abs=1e-12)
