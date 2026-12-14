"""Physics tests for core/03_lanes/scalar_tensor/uet_bbn_vev.py: route-B vev shift since BBN."""
import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
bv = importlib.import_module("core.03_lanes.scalar_tensor.uet_bbn_vev")
me = bv.me
mu = importlib.import_module("core.03_lanes.scalar_tensor.uet_mu_route_b")


def test_lambda_qcd_charge_matches_the_proton_model():
    """Identity: with no light-quark share (w = 0) the proton mass is all gluonic, so its charge is Lambda_QCD's 2/9."""
    assert mu.mu_charge(w=0.0) + 1.0 == pytest.approx(bv.LAMBDA_QCD_CHARGE, rel=1e-12)


@pytest.mark.parametrize("seed", [11, 12, 13])
def test_radiation_era_excursion_stays_inside_the_bound(seed):
    """General ODE path from BBN to today (radiation, matter, random V >= 0): |Delta psi| <= sqrt(6 Omega_max) Delta N."""
    rng = np.random.default_rng(seed)
    m2, slope = rng.uniform(0, 5), rng.uniform(-1, 1)
    v = lambda x: 1.0 + m2 * x * x / 2 + slope * x + abs(slope) * 10  # noqa: E731
    dv = lambda x: m2 * x + slope  # noqa: E731
    n0 = -math.log1p(bv.z_bbn())
    n, psi, p, om = me.evolve(v, dv, rng.uniform(-1, 1), rng.uniform(-1, 1), (n0, 0.0))
    assert np.all(np.abs(p) <= np.sqrt(6 * om) * (1 + 1e-9))
    assert abs(psi[-1] - psi[0]) <= me.max_dpsi(float(om.max()), bv.z_bbn()) * (1 + 1e-9)


def test_cap_closed_form_and_scaling():
    """Closed form, linear in beta_s and sqrt(Omega_max), and the BBN interval is about 19.5 e-folds."""
    cap = bv.max_dln_v_over_lqcd()
    assert cap == pytest.approx(7 / 9 * 8.8e-6 * math.sqrt(6) * math.log(0.07e6 / (2.7255 * 8.617333262e-5)), rel=1e-12)
    assert bv.max_dln_v_over_lqcd(beta_s=4.4e-6, omega_max=0.25) == pytest.approx(cap / 4, rel=1e-12)
    assert math.log1p(bv.z_bbn()) == pytest.approx(19.5, abs=0.1)
