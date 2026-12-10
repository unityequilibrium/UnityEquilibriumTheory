"""Physics tests for wave NP1 (03_lanes/scalar_tensor/uet_nucleon_psi_charge.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
npc = importlib.import_module("core.03_lanes.scalar_tensor.uet_nucleon_psi_charge")
RNG = np.random.default_rng(4404)
SETS = [(float(RNG.uniform(0.03, 0.08)), float(10 ** RNG.uniform(5.5, 7.5)),
         (float(RNG.uniform(1.0e3, 1.6e3)), float(RNG.uniform(3.5e3, 5.0e3)), float(RNG.uniform(1.6e5, 1.8e5))))
        for _ in range(20)]


@pytest.mark.parametrize("a,mu,ms", SETS)
def test_lambda3_numeric_equals_closed_form(a, mu, ms):
    """Derivation check: integrating the one-loop running through the thresholds reproduces Lambda_6^(7/9)(mc mb mt)^(2/27)."""
    L6 = npc.lambda6_from_alpha(a, mu)
    assert npc.lambda3_numeric(a, mu, ms) == pytest.approx(npc.lambda3_closed(L6, *ms), rel=1e-9)


@pytest.mark.parametrize("a,mu,ms", SETS[:10])
def test_heavy_mass_log_derivative(a, mu, ms):
    """d ln Lambda_3/d ln m_Q = 2/27 per heavy quark and 2/9 when all three scale together (numeric derivative)."""
    e = 1e-5
    def l3(f):
        return math.log(npc.lambda3_numeric(a, mu, tuple(m * f for m in ms)))
    assert (l3(1 + e) - l3(1 - e)) / (2 * e) == pytest.approx(2 / 9, rel=1e-6)
    def l3t(f):
        return math.log(npc.lambda3_numeric(a, mu, (ms[0], ms[1], ms[2] * f)))
    assert (l3t(1 + e) - l3t(1 - e)) / (2 * e) == pytest.approx(2 / 27, rel=1e-6)


@pytest.mark.parametrize("sig", list(RNG.uniform(0.0, 900.0, size=20)))
def test_two_routes_to_nucleon_charge(sig):
    """Second route: Feynman-Hellmann with SVZ heavy-quark sigma terms equals 2/9 + (7/9) sigma/m_N."""
    assert npc.nucleon_charge_feynman_hellmann(sig) == pytest.approx(npc.nucleon_charge(sig), rel=1e-14)


def test_charge_limits():
    """Limits through the general formula: all mass from gluons gives 2/9; all mass from quark masses gives 1."""
    assert npc.nucleon_charge(0.0) == pytest.approx(2 / 9, rel=1e-15)
    assert npc.nucleon_charge(npc.M_NUCLEON_MEV) == pytest.approx(1.0, rel=1e-15)


def test_gluon_energy_scales_with_lambda3():
    """Identity: if the gluon part is c Lambda_3, its share's log-derivative is exactly d ln Lambda_3/d ln s = 2/9."""
    a, mu, ms = SETS[0]
    e = 1e-5
    g = [7.0 * npc.lambda3_numeric(a, mu, tuple(m * f for m in ms)) for f in (1 - e, 1 + e)]
    assert (math.log(g[1]) - math.log(g[0])) / (2 * e) == pytest.approx(2 / 9, rel=1e-6)


def test_mu_charge_sign_flips_from_old_lane():
    """Report: route B gives d ln mu/d ln s = Q_N - 1 < 0 (about -0.7), the old lane gave +1."""
    for sig in (0.06 * npc.M_NUCLEON_MEV, 0.12 * npc.M_NUCLEON_MEV):
        q = npc.mu_ratio_charge(npc.nucleon_charge(sig))
        assert -0.74 < q < -0.68
    assert npc.mu_ratio_charge(1.0, 0.0) == 1.0


def test_published_sigma_sets():
    """External comparison with a published number: Hoferichter et al. 2015 eq. 24 give 2/9 + (7/9) sum f = 0.305(9);
    the same inputs (sigma_piN 59.1, sigma_s 41.0 -> sum f = 100.1/m_N) reproduce it within its error, and all three
    published sets agree to 0.013."""
    r = npc.report()
    q = [r[k]["Q_N"] for k in npc.SIGMA_SETS]
    assert abs(r["scattering_2015_with_flag_s_2p1p1"]["Q_N"] - 0.305) < 0.009
    assert max(q) - min(q) < 0.015
    for k in npc.SIGMA_SETS:
        assert -0.71 < r[k]["mu_charge"] < -0.69
