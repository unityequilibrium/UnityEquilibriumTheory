"""Physics checks for wave V2-SC (core/03_lanes/scalar_tensor/uet_card_v2_slope_charge.py), Card v2 option (b)."""

from __future__ import annotations

import importlib
import math
import random

import numpy as np
import pytest

v2 = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2")
ef = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_einstein")
um = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_unimodular")
sc = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_slope_charge")

pytestmark = pytest.mark.physics


def _sample(rng: random.Random):
    card = v2.CardV2(xi_phi=rng.uniform(1e-3, 3.0), xi_chi=rng.uniform(0.0, 2.0), lam_chi=rng.uniform(0.2, 1.5),
                     alpha=rng.uniform(1e-3, 0.5), beta=0.0)
    q = np.array([rng.uniform(0.2, 3.0), rng.uniform(-2.0, 2.0), rng.uniform(-2.0, 2.0)])
    return card, q


@pytest.mark.parametrize("seed", range(20))
def test_slope_along_orbit_matches_analytic(seed: int) -> None:
    """Derivation check of result 1 at a general field point (not only the vacuum, any xi_chi and X)."""
    card, q = _sample(random.Random(9100 + seed))
    assert abs(sc.slope_along_orbit(card, q) / sc.slope_analytic(card, q) - 1.0) < 1e-10


@pytest.mark.parametrize("seed", range(20))
def test_slope_equals_two_root_two_charge(seed: int) -> None:
    """Result 3, lam^2 = 8 alpha_DEF^2, with alpha_DEF from V2-EF's independent second-order routine."""
    card, q = _sample(random.Random(9200 + seed))
    lam = sc.slope_along_orbit(card, q)
    a_own = sc.charge_def(card, sc.fixed_mass(2.7), q)
    a_ef = ef.dilaton_charge_def(card, sc.fixed_mass(2.7), q)
    assert abs(lam * lam / (8.0 * a_own * a_own) - 1.0) < 1e-10
    assert abs(lam * lam / (8.0 * a_ef * a_ef) - 1.0) < 1e-8


@pytest.mark.parametrize("seed", range(20))
def test_degree_one_mass_has_no_charge_but_slope_stays(seed: int) -> None:
    """A field-made mass (y phi^(1-n) |chi|^n, degree 1) has alpha_DEF = 0 while lam is unchanged (result 3)."""
    rng = random.Random(9300 + seed)
    card, q = _sample(rng)
    n, y = rng.uniform(0.0, 1.0), rng.uniform(0.1, 5.0)
    m = lambda x: y * x[0] ** (1.0 - n) * (x[1] ** 2 + x[2] ** 2) ** (0.5 * n)  # noqa: E731
    assert abs(sc.charge_def(card, m, q)) < 1e-10
    assert sc.slope_along_orbit(card, q) > 1e-2


@pytest.mark.parametrize("seed", range(20))
def test_charge_is_slope_times_fixed_fraction(seed: int) -> None:
    """Result 5 at a general field point: m_J = m0 + y phi gives alpha_DEF = -(lam / 2 sqrt 2) m0 / m_J."""
    rng = random.Random(9400 + seed)
    card, q = _sample(rng)
    m0, y = rng.uniform(0.01, 3.0), rng.uniform(0.01, 3.0)
    f = m0 / (m0 + y * q[0])
    expected = -sc.slope_analytic(card, q) * f / (2.0 * math.sqrt(2.0))
    assert abs(sc.charge_def(card, sc.mixed_mass(m0, y), q) / expected - 1.0) < 1e-10


def test_orbit_derivative_converges_at_fourth_order() -> None:
    """For a mixed mass ln m_E is not linear along the orbit, so the step error is visible: order 4 on 3 grids."""
    card, q = _sample(random.Random(9500))
    m0, y = 1.3, 0.8
    exact = -sc.slope_analytic(card, q) * (m0 / (m0 + y * q[0])) / (2.0 * math.sqrt(2.0))
    errs = [abs(sc.charge_def(card, sc.mixed_mass(m0, y), q, h) - exact) for h in (0.2, 0.1, 0.05)]
    for e1, e2 in zip(errs, errs[1:]):
        assert 12.0 < e1 / e2 < 20.0


def test_vacuum_limit_reproduces_brans_dicke_and_unimodular_slope() -> None:
    """Known limit through the general path: at the vacuum with alpha / lambda_chi -> 0, alpha_DEF^2 -> 2 xi / (1 + 6 xi)
    (V2-EF result 2) and lam -> 4 sqrt(xi / (1 + 6 xi)) (V2-UM); errors fall linearly in alpha / lambda_chi."""
    xi = 0.037
    errs_a, errs_l = [], []
    for r in (1e-2 * xi, 1e-3 * xi, 1e-4 * xi):   # asymptotic once xi_chi X0 << xi_phi phi0^2
        card = v2.CardV2(xi_phi=xi, xi_chi=0.4, lam_chi=1.0, alpha=r, beta=0.0)
        q = ef.vacuum(card, 1.0)
        errs_a.append(abs(sc.charge_def(card, sc.fixed_mass(), q) ** 2 - 2 * xi / (1 + 6 * xi)))
        errs_l.append(abs(sc.slope_along_orbit(card, q) - um.slope_from_xi(xi)))
    for errs in (errs_a, errs_l):
        assert errs[2] < 1e-4
        assert 8.0 < errs[0] / errs[1] < 12.0 and 8.0 < errs[1] / errs[2] < 12.0


def test_cassini_bound_on_slope_two_routes() -> None:
    """Result 4: lam_max = 2 sqrt(2) alpha_max equals the V2-UM slope at the V2-EF Brans-Dicke xi bound."""
    lam_max = sc.slope_bound_fixed_mass()
    assert abs(lam_max / um.slope_from_xi(ef.brans_dicke_xi_bound()) - 1.0) < 1e-12
    assert abs(lam_max - 0.00959) < 5e-5
    assert abs(sc.gamma_needed(lam_max) / ef.CASSINI_GAMMA - 1.0) < 1e-12
    assert 3.3 < sc.tension_sigma() < 3.5
    assert abs(sc.fixed_fraction_bound() - 0.0137) < 2e-4
    assert 4000 < sc.gamma_needed(sc.LAMBDA_AKRAMI_2025) / ef.CASSINI_GAMMA < 5000
