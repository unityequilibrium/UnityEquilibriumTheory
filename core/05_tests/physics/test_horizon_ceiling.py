"""Physics tests for wave CE1 (03_lanes/observation/uet_horizon_ceiling.py).

(a) Derivation check: dark energy alone with constant w gives H R_E = -2/(1 + 3w) at 20 random w.
(b) Independent second route: today's event horizon by direct quadrature of int_0^inf da/(a^2 H) at 20
    random (w0, wa, future) agrees with the backward ODE.
(c) Identity: dR_E/dt = H R_E - 1 along a history (finite difference on the code's grid).
(d) Known limit through the general path: as w0 -> -1, wa -> 0 the fill today tends to LambdaCDM's,
    linearly; LambdaCDM fills 0.907 today (R14) and reaches 1 only asymptotically.
(e) Convergence of H0 R_E with the integrator tolerance.
(f) Physics: constant w != -1 forever fails (overfill above -1, shrinking area below); CPL continued
    with wa < 0 has no event horizon; a temporary past phantom passes with w = -1 from today; the
    DESI-like point's verdict flips with the future choice; the overfill edge with w = -1 from today.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


ce = load("observation/uet_horizon_ceiling.py")
RNG = np.random.default_rng(1203)


@pytest.mark.parametrize("i", range(20))
def test_constant_w_dark_energy_alone(i):
    w = float(RNG.uniform(-1.5, -0.45))
    c = ce.ceiling(ce.Model(w, 0.0, "freeze", om=0.0, orad=0.0))
    assert abs(c["HR_today"] / ce.hr_constant_w(w) - 1.0) < 1e-9
    assert abs(c["fill_today"] / ce.hr_constant_w(w) ** 2 - 1.0) < 1e-9


def _direct_horizon_today(m):
    f = lambda N: np.exp(-N) / float(m.E(N))
    v1, _ = quad(f, 0.0, 10.0, epsabs=0, epsrel=1e-12, limit=400)
    v2, _ = quad(f, 10.0, 60.0, epsabs=0, epsrel=1e-12, limit=400)
    return v1 + v2


@pytest.mark.parametrize("i", range(20))
def test_horizon_today_matches_direct_quadrature(i):
    rng = np.random.default_rng(500 + i)
    w0, wa = float(rng.uniform(-1.2, -0.7)), float(rng.uniform(-1.5, 0.3))
    fut, k = [("lambda", 0.0), ("relax", float(rng.uniform(2.0, 8.0))), ("freeze", 0.0)][i % 3]
    m = ce.Model(w0, wa, fut, k)
    h = ce.horizon(m)
    chi0 = float(h.sol(0.0)[0])
    assert abs(chi0 / _direct_horizon_today(m) - 1.0) < 1e-9


def test_area_rate_identity():
    m = ce.Model(-0.9, -0.5, "relax", 4.0)
    h = ce.horizon(m)
    R = np.exp(h.N) * h.chi
    H = m.E(h.N)
    dRdt = np.gradient(R, h.N, edge_order=2) * H
    sel = slice(200, -200)
    assert np.max(np.abs(dRdt[sel] - (H[sel] * R[sel] - 1.0)) / (H[sel] * R[sel])) < 1e-4


def test_lcdm_limit_and_linear_approach():
    lcdm = ce.ceiling(ce.Model(-1.0, 0.0, "lambda"))
    assert abs(lcdm["fill_today"] - 0.9067) < 1e-3
    assert lcdm["max_fill_past"] <= 1.0 and lcdm["min_HR_past"] > 1.0 and lcdm["pass"]
    d = [abs(ce.ceiling(ce.Model(-1.0 + e, -e, "relax", 3.0))["fill_today"] - lcdm["fill_today"])
         for e in (1e-2, 1e-3, 1e-4)]
    assert 8.0 < d[0] / d[1] < 12.0 and 8.0 < d[1] / d[2] < 12.0


def test_convergence_with_tolerance():
    m = ce.Model(-0.8, -0.6, "relax", 3.0)
    vals = [ce.ceiling(m, rtol=r)["HR_today"] for r in (1e-6, 1e-8, 1e-10, 1e-12)]
    errs = [abs(v - vals[-1]) for v in vals[:-1]]
    assert errs[0] >= errs[1] >= errs[2] and errs[1] < 1e-7


def test_constant_w_forever_fails_both_ways():
    over = ce.ceiling(ce.Model(-0.9, 0.0, "freeze"))
    shrink = ce.ceiling(ce.Model(-1.1, 0.0, "freeze"))
    assert over["max_fill_future"] > 1.3 and over["min_HR_future"] > 1.0
    assert shrink["min_HR_future"] < 0.9 and shrink["max_fill_future"] < 1.0
    assert abs(over["max_fill_future"] - ce.hr_constant_w(-0.9) ** 2) < 1e-3  # DE-dominated end


def test_cpl_continued_has_no_event_horizon():
    assert not ce.ceiling(ce.Model(-0.75, -0.8, "cpl"))["horizon"]


def test_temporary_phantom_keeps_area():
    c = ce.ceiling(ce.Model(-1.2, -0.8, "lambda"))
    assert c["pass"] and c["min_HR_past"] > 1.0
    assert ce.ceiling(ce.Model(-1.2, 0.0, "relax", 1.0))["min_HR_future"] < 0.95  # slow return shrinks


def test_desi_like_verdict_depends_on_future():
    assert not ce.ceiling(ce.Model(-0.75, -0.8, "relax", 5.0))["pass"]
    assert ce.ceiling(ce.Model(-0.75, -0.8, "relax", 10.0))["pass"]
    assert ce.ceiling(ce.Model(-0.75, -0.8, "lambda"))["pass"]


def test_overfill_edge_with_lambda_future():
    assert abs(ce.w0_max_lambda_future(0.0) + 0.771) < 2e-3
    assert abs(ce.w0_max_lambda_future(-0.8) + 0.649) < 2e-3
