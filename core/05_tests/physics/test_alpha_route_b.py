"""Physics tests for wave AR1 (03_lanes/scalar_tensor/uet_alpha_route_b.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
ar = importlib.import_module("core.03_lanes.scalar_tensor.uet_alpha_route_b")
mq = importlib.import_module("core.03_lanes.scalar_tensor.uet_material_psi_charge")
npc = importlib.import_module("core.03_lanes.scalar_tensor.uet_nucleon_psi_charge")
mb = importlib.import_module("core.03_lanes.scalar_tensor.uet_mu_route_b")
RNG = np.random.default_rng(1404)


def _closed_alpha_low(s, w, alpha_uv, mu_uv):
    return 1.0 / (1.0 / alpha_uv + sum(2 / (3 * math.pi) * n * q * math.log(mu_uv / (m * s ** (w if light else 1.0)))
                                       for n, q, m, light in ar.FERMIONS))


def test_charge_matches_finite_difference_at_random_points():
    """Derivation check (20 random points): q_alpha(w) = (2 alpha/3pi)(6 + 2w) equals d ln alpha(0)/d ln s of the
    one-loop threshold formula, at the alpha(0) that formula gives."""
    for _ in range(20):
        w = RNG.uniform(0.0, 1.0)
        a_uv = 1.0 / RNG.uniform(120.0, 135.0)
        mu_uv = 10 ** RNG.uniform(5.5, 7.0)
        h = 1e-4
        d = (math.log(_closed_alpha_low(math.exp(h), w, a_uv, mu_uv))
             - math.log(_closed_alpha_low(math.exp(-h), w, a_uv, mu_uv))) / (2 * h)
        a0 = _closed_alpha_low(1.0, w, a_uv, mu_uv)
        assert d == pytest.approx(ar.alpha_charge(w, a0), rel=1e-8)


def test_quark_mass_limit_is_np2_value():
    """Known limit through the general path: w_light = 1 gives NP2's DLN_ALPHA."""
    assert ar.alpha_charge(1.0) == pytest.approx(mq.DLN_ALPHA, rel=1e-14)


def test_numeric_ode_route_matches_closed_form():
    """Second route: integrating the beta function across thresholds gives the same alpha(0) and the same charge."""
    for w in (2 / 9, 11 / 18, 1.0):
        a = ar.alpha_low_numeric(1.0, w)
        assert a == pytest.approx(_closed_alpha_low(1.0, w, 1 / 128.0, 1e6), rel=1e-10)
        h = 1e-4
        d = (math.log(ar.alpha_low_numeric(math.exp(h), w)) - math.log(ar.alpha_low_numeric(math.exp(-h), w))) / (2 * h)
        assert d == pytest.approx(ar.alpha_charge(w, a), rel=1e-7)


def test_finite_difference_converges_at_second_order():
    """Convergence: the central-difference slope of ln alpha(0) against ln s approaches q_alpha with error ~ h^2
    (3 step sizes, observed order between 1.8 and 2.2)."""
    a0 = _closed_alpha_low(1.0, 1.0, 1 / 128.0, 1e6)
    q = ar.alpha_charge(1.0, a0)
    errs = []
    for h in (4e-2, 2e-2, 1e-2):
        d = (math.log(_closed_alpha_low(math.exp(h), 1.0, 1 / 128.0, 1e6))
             - math.log(_closed_alpha_low(math.exp(-h), 1.0, 1 / 128.0, 1e6))) / (2 * h)
        errs.append(abs(d - q))
    for e1, e2 in zip(errs[:-1], errs[1:]):
        assert 1.8 < math.log2(e1 / e2) < 2.2


def test_charge_independent_of_masses():
    """Identity: q_alpha depends only on alpha(0); moving every mass by a common factor changes alpha(0) but the charge
    at that alpha(0) stays (2 alpha/3pi)(6 + 2w)."""
    for f in (0.5, 2.0, 10.0):
        a = _closed_alpha_low(f, 1.0, 1 / 128.0, 1e6)
        h = 1e-4
        d = (math.log(_closed_alpha_low(f * math.exp(h), 1.0, 1 / 128.0, 1e6))
             - math.log(_closed_alpha_low(f * math.exp(-h), 1.0, 1 / 128.0, 1e6))) / (2 * h)
        assert d == pytest.approx(ar.alpha_charge(1.0, a), rel=1e-8)


def test_range_of_alpha_charge():
    """Report: q_alpha = 0.00998 (hadrons follow Lambda_3), 0.01119 (pion-like), 0.01239 (quark masses)."""
    r = ar.alpha_charge_range()
    assert r["hadron_lambda3"] == pytest.approx(0.009983, rel=1e-3)
    assert r["pion_like"] == pytest.approx(0.011187, rel=1e-3)
    assert r["quark_mass"] == pytest.approx(0.012387, rel=1e-3)
    assert r["hadron_lambda3"] < r["pion_like"] < r["quark_mass"]


def test_xq_charge_second_route():
    """Second route for X_q = m_q/Lambda_3: numeric Lambda_3 with heavy masses scaled by s moves as s^(2/9)."""
    a_uv, mu_uv, masses = 1 / 40.0, 1e7, (1270.0, 4180.0, 172.7e3)
    h = 1e-4
    l_p = npc.lambda3_numeric(a_uv, mu_uv, tuple(m * math.exp(h) for m in masses), mu_low=500.0)
    l_m = npc.lambda3_numeric(a_uv, mu_uv, tuple(m * math.exp(-h) for m in masses), mu_low=500.0)
    dl = (math.log(l_p) - math.log(l_m)) / (2 * h)
    assert 1.0 - dl == pytest.approx(ar.xq_charge(), rel=1e-6)


def test_ratio_to_mu_identity_and_size():
    """Identity: ratio * q_mu = q_alpha; size: mu moves 56 to 70 times more than alpha, opposite in sign."""
    q_mu = mb.mu_charge()
    for w in ar.W_LIGHT.values():
        assert ar.alpha_mu_ratio(w) * q_mu == pytest.approx(ar.alpha_charge(w), rel=1e-14)
    assert -0.0180 < ar.alpha_mu_ratio(1.0) < -0.0175
    assert -0.0146 < ar.alpha_mu_ratio(2 / 9) < -0.0141


def test_e3_e2_clock_response():
    """Identity and sign: a rising s (d ln s/dt > 0) raises alpha and lowers nu_E3/nu_E2 (K < 0); linear in the drift."""
    for _ in range(20):
        x = RNG.uniform(-1e-15, 1e-15)
        w = RNG.uniform(0, 1)
        assert ar.e3_e2_drift(x, w) == pytest.approx(ar.K_E3_E2 * ar.alpha_charge(w) * x, rel=1e-14)
    assert ar.e3_e2_drift(1e-16) < 0


def test_interval_inverts_the_response():
    """Identity: the interval ends map back to alpha drifts a -+ n sigma."""
    lo, hi = ar.dlns_dt_interval(3.0e-18, 2.0e-18)
    q = ar.alpha_charge()
    assert lo * q == pytest.approx(3.0e-18 - 4.0e-18, rel=1e-12)
    assert hi * q == pytest.approx(3.0e-18 + 4.0e-18, rel=1e-12)
