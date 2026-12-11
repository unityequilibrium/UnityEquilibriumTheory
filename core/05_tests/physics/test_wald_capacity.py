"""Physics tests for wave WC1 (03_lanes/observation/uet_wald_capacity.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics
wc = importlib.import_module("core.03_lanes.observation.uet_wald_capacity")
frw = wc.frw
RNG = np.random.default_rng(90)


def _state():
    while True:
        xi, psi = float(RNG.uniform(-0.3, 1.0)), float(RNG.uniform(-2, 2))
        if 1 + xi * psi * psi > 0.05:
            bg = frw.Background(float(RNG.uniform(0, 3)), float(RNG.uniform(0, 5)), float(RNG.uniform(0, 0.5)), xi)
            return bg, psi, float(RNG.normal(0, 1)), float(RNG.uniform(0, 3))


STATES = [_state() for _ in range(25)]


@pytest.mark.parametrize("bg,psi,pi,rho", STATES)
def test_einstein_raychaudhuri_from_jordan_equations(bg, psi, pi, rho):
    """Derivation check: transformed Jordan equations = Einstein-frame Raychaudhuri (two routes)."""
    a, _ = wc.einstein_hdot_transformed(bg, psi, pi, rho)
    assert a == pytest.approx(wc.einstein_hdot_raychaudhuri(bg, psi, pi, rho), rel=1e-10, abs=1e-13)
    assert a <= 0.0


@pytest.mark.parametrize("bg,psi,pi,rho", STATES)
def test_einstein_friedmann_from_jordan_constraint(bg, psi, pi, rho):
    assert wc.einstein_h(bg, psi, pi, rho) ** 2 == pytest.approx(wc.einstein_friedmann(bg, psi, pi, rho), rel=1e-10)


def test_jordan_h_can_rise_while_einstein_cannot():
    jp, worst = wc.random_states(n=2000)
    assert jp > 0
    assert worst <= 0.0


def test_minimal_coupling_limit_frames_agree():
    """Known limit xi = 0: F = 1, Einstein and Jordan H and dH/dt coincide."""
    bg = frw.Background(2.0, 1.0, 0.0, 0.0)
    for psi, pi, rho in ((0.3, 0.2, 1.0), (1.0, -0.5, 0.1)):
        a, b = wc.einstein_hdot_transformed(bg, psi, pi, rho)
        assert a == pytest.approx(b, rel=1e-13)
        assert wc.einstein_h(bg, psi, pi, rho) == pytest.approx(frw.hubble(bg, psi, pi, rho), rel=1e-13)


def test_wald_entropy_of_event_horizon_never_falls_best_run():
    bg, _ = frw.calibrated(wc.cf.BEST[1], wc.cf.BEST[2], wc.cf.BEST[0], omega_m0=wc.cf.OM, steps=600)
    c = wc.run_capacity(bg, wc.cf.BEST[0], steps_past=600, n_end=20.0)
    assert c["HE_RE"].min() >= 1.0 - 1e-8
    assert np.diff(c["wald"]).min() >= -1e-9 * c["wald"].max()
