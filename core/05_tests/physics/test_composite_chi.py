"""Physics tests for wave MS2 (03_lanes/scalar_tensor/uet_composite_chi.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
cc = importlib.import_module("core.03_lanes.scalar_tensor.uet_composite_chi")
gv = importlib.import_module("core.03_lanes.open_system.uet_gas_viscosity")
RNG = np.random.default_rng(2202)
# wells shallower than the first bound state (q0 R < pi/2) and barriers
WELLS = [(-float(RNG.uniform(0.1, 2.0)), float(RNG.uniform(0.5, 1.0)), float(RNG.uniform(0.05, 1.0))) for _ in range(10)]
BARR = [(float(RNG.uniform(0.1, 5.0)), float(RNG.uniform(0.5, 1.5)), float(RNG.uniform(0.05, 1.0))) for _ in range(10)]
PTS = WELLS + BARR


@pytest.mark.parametrize("V0,R,k", PTS)
def test_phase_shift_two_routes(V0, R, k):
    """Analytic step-potential phase shift equals Numerov integration of the radial equation."""
    assert cc.phase_shift_numerov(k, V0, R) == pytest.approx(cc.phase_shift_step(k, V0, R), rel=2e-5, abs=1e-8)


@pytest.mark.parametrize("V0,R,k", PTS)
def test_effective_range_expansion(V0, R, k):
    """Derivation check: k cot delta -> -1/a + r_e k^2/2 at small k, with the closed-form a and r_e."""
    a, re = cc.scattering_length(V0, R), cc.effective_range(V0, R)
    q = 1e-3 / R
    assert (cc.k_cot_delta(q, V0, R) + 1.0 / a) / (q * q / 2.0) == pytest.approx(re, rel=2e-5)


def test_hard_core_limit():
    """Known limit through the general code: an infinite barrier gives a = R and r_e = 2R/3."""
    for R in (0.5, 1.0, 2.0):
        assert cc.scattering_length(1e10, R) == pytest.approx(R, rel=1e-4)
        assert cc.effective_range(1e10, R) == pytest.approx(2 * R / 3, rel=1e-4)


@pytest.mark.parametrize("V0,R", [(-1.3, 1.0), (-0.4, 0.8), (2.0, 1.0)])
def test_eft_error_orders(V0, R):
    """Convergence: contact-only (chi with lambda|chi|^4) errs as k^2; adding r_e makes it k^4."""
    e0 = [cc.amplitude_error(k, V0, R, 0) for k in (0.04, 0.02, 0.01)]
    e1 = [cc.amplitude_error(k, V0, R, 1) for k in (0.08, 0.04, 0.02)]
    assert e0[0] / e0[1] == pytest.approx(4.0, rel=0.03) and e0[1] / e0[2] == pytest.approx(4.0, rel=0.03)
    assert e1[0] / e1[1] == pytest.approx(16.0, rel=0.06) and e1[1] / e1[2] == pytest.approx(16.0, rel=0.06)


@pytest.mark.parametrize("a,m", [tuple(x) for x in RNG.uniform([1e-6, 1e8], [1e-3, 1e10], size=(10, 2))])
def test_lambda_matching_consistent_with_h3(a, m):
    """The contact coupling carries exactly a: lambda = 8 pi a m inverts H3's a = lambda/(8 pi m)."""
    assert gv.scattering_length_from_lam(cc.lam_from_a(a, m), m) == pytest.approx(a, rel=1e-14)


def test_helium_validity_window():
    """Report (recalled a, r_e): chi with the contact term alone holds for helium below about 0.23 K; k r_e = 36 at 300 K."""
    r = cc.helium_report()
    assert r["T_kre_1_K"] == pytest.approx(0.227, rel=1e-2)
    assert r["k_re_300K"] == pytest.approx(36.3, rel=1e-2)
    assert cc.thermal_k(4 * r["T_kre_1_K"]) / cc.thermal_k(r["T_kre_1_K"]) == pytest.approx(2.0, rel=1e-12)
