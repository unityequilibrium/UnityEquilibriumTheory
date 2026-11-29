"""Physics checks for wave V2-GB (core/03_lanes/scalar_tensor/uet_card_v2_goldstone.py), draft Card v2 option (c)."""

from __future__ import annotations

import importlib
import math
import random

import numpy as np
import pytest

v2 = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2")
ef = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_einstein")
gb = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_goldstone")

pytestmark = pytest.mark.physics


def _card(rng: random.Random, ratio: float | None = None) -> v2.CardV2:
    lam = rng.uniform(0.2, 1.5)
    r = ratio if ratio is not None else rng.uniform(0.01, 0.5)
    return v2.CardV2(xi_phi=rng.uniform(1e-3, 2.0), xi_chi=rng.uniform(0.0, 1.0), lam_chi=lam, alpha=r * lam,
                     beta=0.0)


def _grad_ln_X_over_F(card, q) -> np.ndarray:
    phi, c1, c2 = q
    X = c1 * c1 + c2 * c2
    F = card.F(phi, X)
    return np.array([-2 * card.xi_phi * phi / F,
                     2 * c1 / X - 2 * card.xi_chi * c1 / F,
                     2 * c2 / X - 2 * card.xi_chi * c2 / F])


@pytest.mark.parametrize("seed", range(20))
def test_goldstone_metric_is_X_over_F(seed: int) -> None:
    """O(2) invariance of F (t . grad F = 0) makes the full metric give K_tt = X / F at any field point."""
    rng = random.Random(8300 + seed)
    card = _card(rng)
    q = np.array([rng.uniform(0.2, 3.0), rng.uniform(-2.0, 2.0), rng.uniform(-2.0, 2.0)])
    X = q[1] ** 2 + q[2] ** 2
    assert abs(gb.goldstone_kinetic(card, q) / (X / card.F(q[0], X)) - 1.0) < 1e-12


@pytest.mark.parametrize("seed", range(20))
def test_vertex_matches_analytic_gradient(seed: int) -> None:
    """Derivation check: the numerical line derivative of ln K_tt equals (1/2) e_r . grad ln(X / F) (analytic)."""
    rng = random.Random(8400 + seed)
    card = _card(rng)
    phi0 = rng.uniform(0.3, 3.0)
    q = ef.vacuum(card, phi0)
    e = gb.radial_direction(card, phi0)
    g_analytic = 0.5 * float(e @ _grad_ln_X_over_F(card, q))
    assert abs(gb.goldstone_coupling(card, phi0) / g_analytic - 1.0) < 1e-10


@pytest.mark.parametrize("seed", range(20))
def test_visible_ratio_decomposition(seed: int) -> None:
    """ln m_E = (1/2) ln(X / F) + ((n - 1) / 2) ln(X / phi^2), hence R = 1 + (n - 1) e . grad ln(X/phi^2) / (2 g).
    For n = 1 (m_J = |chi|) the visible vertex equals the Goldstone vertex exactly: R = 1 at any card."""
    rng = random.Random(8500 + seed)
    card = _card(rng)
    phi0 = rng.uniform(0.3, 3.0)
    n = rng.uniform(0.0, 6.0)
    q = ef.vacuum(card, phi0)
    e = gb.radial_direction(card, phi0)
    phi, c1, c2 = q
    X = c1 * c1 + c2 * c2
    grad_ln_ratio = np.array([-2.0 / phi, 2 * c1 / X, 2 * c2 / X])
    g = gb.goldstone_coupling(card, phi0)
    R_expected = 1.0 + (n - 1.0) * 0.5 * float(e @ grad_ln_ratio) / g
    assert abs(gb.visible_ratio(card, phi0, n) - R_expected) < 1e-9 * max(1.0, abs(R_expected))
    assert abs(gb.visible_ratio(card, phi0, 1.0) - 1.0) < 1e-10


def test_decoupling_limit_converges_to_flat_result() -> None:
    """Known limit through the general path: X0 / F0 -> 0 gives g f -> 1 (Gamma -> m^3 / 32 pi rho0^2), R -> n and a
    vanishing dilaton-pair vertex, each error falling linearly in alpha / lambda_chi over three grids."""
    card_of = lambda r: v2.CardV2(xi_phi=0.3, xi_chi=0.2, lam_chi=1.0, alpha=r, beta=0.0)  # noqa: E731
    errs_g, errs_R, errs_s = [], [], []
    for r in (1e-2, 1e-3, 1e-4):
        c = card_of(r)
        f = gb.decay_constant(c, 1.0)
        errs_g.append(abs(gb.goldstone_coupling(c, 1.0) * f - 1.0))
        errs_R.append(abs(gb.visible_ratio(c, 1.0, 3.0) - 3.0))
        errs_s.append(abs(gb.dilaton_pair_coupling(c, 1.0) * f))
    for errs in (errs_g, errs_R, errs_s):
        assert errs[2] < 1e-3
        assert 8.0 < errs[0] / errs[1] < 12.0 and 8.0 < errs[1] / errs[2] < 12.0


@pytest.mark.parametrize("seed", range(20))
def test_dilatation_invariance(seed: int) -> None:
    """g f and R are degree-0 quantities: unchanged when the vacuum is rescaled (phi0 -> s phi0) and unchanged when
    lambda_chi changes at fixed X0 / phi0^2 = alpha / lambda_chi. So R carries no rho0 or lambda_chi dependence."""
    rng = random.Random(8600 + seed)
    card = _card(rng)
    n = rng.uniform(0.0, 6.0)
    s = rng.uniform(0.1, 10.0)
    gf1 = gb.goldstone_coupling(card, 1.0) * gb.decay_constant(card, 1.0)
    gf2 = gb.goldstone_coupling(card, s) * gb.decay_constant(card, s)
    assert abs(gf2 / gf1 - 1.0) < 1e-8
    assert abs(gb.visible_ratio(card, s, n) - gb.visible_ratio(card, 1.0, n)) < 1e-8 * max(1.0, n)
    k = rng.uniform(0.05, 20.0)
    card_k = v2.CardV2(xi_phi=card.xi_phi, xi_chi=card.xi_chi, lam_chi=card.lam_chi * k, alpha=card.alpha * k,
                       beta=0.0)
    assert abs(gb.visible_ratio(card_k, 1.0, n) - gb.visible_ratio(card, 1.0, n)) < 1e-7 * max(1.0, n)


def test_branching_ratio_two_routes_and_rho0_independence() -> None:
    """Second route: BR from the two widths in GeV (g = 1 / rho0, kappa = R v / rho0) equals 1 / (1 + R^2 c) for every
    rho0 from the electroweak scale to 1e10 GeV; R = 1 gives the 0.987 of STRESS_15, and the ATLAS limit needs R >
    25.6."""
    for R in (0.5, 1.0, 3.0, 25.57, 40.0):
        ref = gb.br_invisible(R)
        for rho0 in (gb.V_EW_GEV, 6.3e3, 1e6, 1e10):
            assert abs(gb.br_invisible_physical(R, rho0) / ref - 1.0) < 1e-12
    assert abs(gb.br_invisible(1.0) - 0.9874) < 5e-4
    Rmin = gb.minimum_ratio()
    assert 25.0 < Rmin < 26.0
    assert abs(gb.br_invisible(Rmin) - gb.BR_INV_LIMIT) < 1e-12
