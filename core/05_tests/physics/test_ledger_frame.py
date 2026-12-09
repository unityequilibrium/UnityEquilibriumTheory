"""Physics tests for wave LF1 (03_lanes/observation/uet_ledger_frame.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics
lf = importlib.import_module("core.03_lanes.observation.uet_ledger_frame")
frw = lf.frw
RNG = np.random.default_rng(91)


def _state():
    while True:
        xi, psi = float(RNG.uniform(-0.3, 1.0)), float(RNG.uniform(-2, 2))
        if 1 + xi * psi * psi > 0.05:
            bg = frw.Background(float(RNG.uniform(0, 3)), float(RNG.uniform(0, 5)), float(RNG.uniform(0, 0.5)), xi)
            return bg, psi, float(RNG.normal(0, 1)), float(RNG.uniform(0.01, 3))


STATES = [_state() for _ in range(25)]


@pytest.mark.parametrize("bg,psi,pi,rho", STATES)
def test_jordan_ledger_mismatch_is_fddot(bg, psi, pi, rho):
    """Derivation check: heat/flux from the definitions = 1 + Fddot/(rho_m + pi^2)."""
    assert lf.ratio_jordan_wald(bg, psi, pi, rho) == pytest.approx(lf.ratio_jordan_closed(bg, psi, pi, rho), rel=1e-10)


@pytest.mark.parametrize("bg,psi,pi,rho", STATES)
def test_einstein_ledger_is_exact(bg, psi, pi, rho):
    assert lf.ratio_einstein(bg, psi, pi, rho) == pytest.approx(1.0, rel=1e-10)


def test_minimal_coupling_limit_jordan_exact():
    """Known limit xi = 0: F = 1, Fddot = 0, the Jordan ledger is the GR one."""
    bg = frw.Background(2.0, 1.0, 0.0, 0.0)
    for psi, pi, rho in ((0.3, 0.2, 1.0), (1.0, -0.5, 0.1), (-0.7, 1.3, 2.0)):
        assert lf.ratio_jordan_wald(bg, psi, pi, rho) == pytest.approx(1.0, rel=1e-13)


def test_fddot_by_finite_difference_along_best_run():
    """Second route for Fddot: numerical second derivative of F(psi(t)) along the run (dt = dN / H)."""
    bg, _ = frw.calibrated(lf.cf.BEST[1], lf.cf.BEST[2], lf.cf.BEST[0], omega_m0=lf.cf.OM, steps=600)
    N, psi, pi = lf.cf.run(bg, lf.cf.BEST[0], steps_past=2400, n_end=1.0)
    rho = np.exp(-3 * N)
    H = frw.hubble(bg, psi, pi, rho)
    F = bg.F(psi)
    Fd = np.gradient(F, N) * H
    Fdd_num = np.gradient(Fd, N) * H
    *_, Fdd = lf.jordan_terms(bg, psi, pi, rho)
    sel = slice(200, -200)
    assert np.max(np.abs(Fdd_num[sel] - Fdd[sel])) < 1e-3 * np.max(np.abs(Fdd[sel])) + 1e-9


def test_best_point_jordan_ledger_changes_sign():
    r = lf.report()
    assert r["best_jordan_min"] < 1.0 < r["best_jordan_max"]
    assert r["best_einstein_maxdev"] < 1e-12
