"""Physics tests for wave GS1 (03_lanes/scalar_tensor/uet_gauge_sector.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
gs = importlib.import_module("core.03_lanes.scalar_tensor.uet_gauge_sector")
RNG = np.random.default_rng(2112)


def _metric(D):
    """Random Lorentzian metric: Minkowski plus a small symmetric perturbation."""
    eta = np.diag([-1.0] + [1.0] * (D - 1))
    h = RNG.normal(scale=0.2, size=(D, D))
    return eta + 0.5 * (h + h.T) * 0.3


def _field(D):
    A = RNG.normal(size=(D, D))
    return A - A.T


CASES = [(_metric(4), _field(4), float(RNG.uniform(0.2, 5.0))) for _ in range(20)]


@pytest.mark.parametrize("g,Fmn,om", CASES)
def test_yang_mills_density_weyl_invariant_in_4d(g, Fmn, om):
    """Identity: sqrt(-g) F^2 is unchanged by g -> Omega^2 g in four dimensions."""
    assert gs.weyl_ratio(g, Fmn, om) == pytest.approx(1.0, rel=1e-10)


@pytest.mark.parametrize("D", [3, 5, 6])
def test_weyl_factor_other_dimensions(D):
    """Second route: in D dimensions the factor is Omega^(D-4), so 4D is special."""
    g, Fmn, om = _metric(D), _field(D), 1.7
    assert gs.weyl_ratio(g, Fmn, om) == pytest.approx(om ** (D - 4), rel=1e-10)


@pytest.mark.parametrize("g,Fmn,om", CASES)
def test_stress_tensor_traceless_in_4d(g, Fmn, om):
    """Identity: T^m_m = 0 for the gauge field in 4D, so it does not source psi classically."""
    T, F2 = gs.stress_tensor(g, Fmn)
    assert abs(gs.stress_trace(g, Fmn)) < 1e-10 * (abs(F2) + 1.0)


@pytest.mark.parametrize("D", [3, 5, 6])
def test_stress_trace_other_dimensions(D):
    """Known form: T^m_m = (1 - D/4) F^2 outside 4D."""
    g, Fmn = _metric(D), _field(D)
    _, F2 = gs.stress_tensor(g, Fmn)
    assert gs.stress_trace(g, Fmn) == pytest.approx((1 - D / 4) * F2, rel=1e-10)


@pytest.mark.parametrize("rho,a,F", [tuple(RNG.uniform(0.1, 3.0, size=3)) for _ in range(20)])
def test_radiation_same_in_both_frames(rho, a, F):
    """Identity: rho a^4 of radiation is frame independent."""
    rE, aE = gs.radiation_einstein(rho, a, F)
    assert rE * aE**4 == pytest.approx(rho * a**4, rel=1e-12)


@pytest.mark.parametrize("mu", list(np.geomspace(2.0, 1.0e4, 20)))
def test_lambda_qcd_independent_of_scale(mu):
    """Dimensional transmutation: one-loop Lambda is the same at every renormalization scale."""
    g2_ref, mu_ref = 1.5, 91.0
    lam_ref = gs.lambda_qcd(g2_ref, mu_ref)
    assert gs.lambda_qcd(gs.running_coupling(g2_ref, mu_ref, mu), mu) == pytest.approx(lam_ref, rel=1e-10)


def test_lambda_scales_with_reference_scale():
    """Limit: holding g(mu) and multiplying mu by s multiplies Lambda by s (the scale is all from mu)."""
    for s in (0.5, 2.0, 10.0):
        assert gs.lambda_qcd(1.2, 3.0 * s) == pytest.approx(s * gs.lambda_qcd(1.2, 3.0), rel=1e-12)


@pytest.mark.parametrize("Fz,F0", [tuple(RNG.uniform(0.5, 2.0, size=2)) for _ in range(20)])
def test_observer_scale_keeps_mu(Fz, F0):
    """Scale in the observer frame: Lambda/m_e does not move through F."""
    assert gs.dln_mu_scheme(Fz, F0, "observer") == 0.0


@pytest.mark.parametrize("Fz,F0", [tuple(RNG.uniform(0.5, 2.0, size=2)) for _ in range(20)])
def test_gravity_fixed_scale_via_lambda(Fz, F0):
    """Second route: Lambda_J = Lambda_E sqrt(F) with Lambda_E fixed, against m_e fixed in the observer frame."""
    lam_E = 0.3
    route = math.log(lam_E * math.sqrt(Fz)) - math.log(lam_E * math.sqrt(F0))
    assert gs.dln_mu_scheme(Fz, F0, "gravity_fixed") == pytest.approx(route, rel=1e-12)


def test_drift_matches_finite_difference():
    """Convergence: drift formula equals d/dN of (1/2) ln F times H0, by finite differences."""
    bg = gs.frw.Background(lambda_eff=2.0, m2=1.0, lam=0.0, xi=-0.003)
    p0, d0 = 0.4, -0.3
    errs = []
    for h in (1e-2, 5e-3, 2.5e-3):
        fd = (0.5 * math.log(bg.F(p0 + d0 * h)) - 0.5 * math.log(bg.F(p0 - d0 * h))) / (2 * h) * gs.mr.H0_PER_YR
        errs.append(abs(fd - gs.drift_scheme(bg.F(p0), bg.dF(p0), d0, "gravity_fixed")))
    assert errs[2] < errs[1] < errs[0]
    assert errs[0] / errs[1] == pytest.approx(4.0, rel=0.05)


def test_best_point_numbers():
    """Report numbers: observer scale gives zero; gravity-fixed scale gives Delta ln mu ~ -2.5e-4 and +2.8e-14 per yr."""
    r = gs.report()
    assert r["observer"]["dln_mu_z0886"] == 0.0 and r["observer"]["drift_per_yr"] == 0.0
    assert r["gravity_fixed"]["dln_mu_z0886"] == pytest.approx(-2.516e-4, rel=1e-2)
    assert r["gravity_fixed"]["drift_per_yr"] == pytest.approx(2.81e-14, rel=1e-2)
