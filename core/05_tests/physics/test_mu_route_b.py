"""Physics tests for wave NP3 (03_lanes/scalar_tensor/uet_mu_route_b.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
mb = importlib.import_module("core.03_lanes.scalar_tensor.uet_mu_route_b")
npc = importlib.import_module("core.03_lanes.scalar_tensor.uet_nucleon_psi_charge")
RNG = np.random.default_rng(6606)


@pytest.mark.parametrize("x", list(10 ** RNG.uniform(-9, -4, size=20) * RNG.choice([-1, 1], size=20)))
def test_small_shift_is_linear_in_charge(x):
    """Derivation check: for small Delta ln s the exact mu shift equals (Q_p - 1) Delta ln s to second order."""
    assert mb.dln_mu_exact(x) == pytest.approx(mb.mu_charge() * x, rel=0, abs=x * x)


def test_derivative_converges_second_order():
    """Convergence: central differences of the exact form approach Q_p - 1 with error falling as h^2."""
    errs = [abs((mb.dln_mu_exact(h) - mb.dln_mu_exact(-h)) / (2 * h) - mb.mu_charge()) for h in (0.08, 0.04, 0.02)]
    assert 3.6 < errs[0] / errs[1] < 4.4 and 3.6 < errs[1] / errs[2] < 4.4


@pytest.mark.parametrize("x", list(RNG.uniform(-0.5, 0.5, size=20)))
def test_limits_through_general_path(x):
    """Limits: all proton mass from quark masses (w = 1) keeps mu fixed; all from gluons (w = 0) gives mu ~ s^(-7/9)."""
    assert mb.dln_mu_exact(x, 1.0) == pytest.approx(0.0, abs=1e-14)
    assert mb.dln_mu_exact(x, 0.0) == pytest.approx(-7.0 / 9.0 * x, rel=1e-12)


def test_charge_matches_np1_and_np2():
    """Identity: the mu charge is NP1's nucleon charge (with the proton's sigma) minus the electron's 1."""
    w = mb.proton_light_fraction()
    assert mb.mu_charge() == pytest.approx(npc.nucleon_charge(w * 938.27208816, 938.27208816) - 1.0, rel=1e-14)
    assert -0.70 < mb.mu_charge() < -0.69


def test_mr1_best_point_maps_with_flipped_sign():
    """Report: T040 best point with g_c at the T016 bound: old Delta mu/mu = -3.25e-7 at z = 0.89 becomes +2.26e-7, and the
    drift today +4.8e-17 per yr becomes -3.4e-17 per yr."""
    r = mb.report()
    assert r["route_b_dlnmu_z089"] == pytest.approx(mb.mu_charge() * r["old_dlnmu_z089"], rel=1e-5)
    assert r["route_b_dmu_over_mu_z089"] == pytest.approx(2.26e-7, rel=0.02)
    assert r["route_b_drift_per_yr"] == pytest.approx(-3.4e-17, rel=0.03)
