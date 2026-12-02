"""Physics checks for wave V2-L2R (core/03_lanes/scalar_tensor/uet_card_v2_radial_bath.py), Card v2 radial-mode lane."""

from __future__ import annotations

import importlib
import math
import random

import pytest

v2 = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2")
gb = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_goldstone")
rb = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_radial_bath")

pytestmark = pytest.mark.physics


def _point(rng: random.Random):
    m = rng.uniform(0.5, 3.0)
    p = rng.uniform(0.05, 4.0)
    E = math.hypot(m, p)
    T = rng.uniform(E / 25.0, 5.0 * E)
    s = rng.choice((1, -1))
    v = 1.0 if s == 1 else rng.uniform(0.2, 1.0)
    return E, p, T, s, v


@pytest.mark.parametrize("seed", range(20))
def test_kms_and_width_from_wightman_functions(seed: int) -> None:
    """Result 1: Pi> / Pi< = exp(E / T) for both statistics, and Pi> - Pi< is the thermal factor of the width."""
    E, p, T, s, v = _point(random.Random(10100 + seed))
    g, l = rb.wightman_greater(E, p, T, s, v), rb.wightman_lesser(E, p, T, s, v)
    assert abs(g / l / math.exp(E / T) - 1.0) < 1e-10
    assert abs((g - l) / rb.thermal_factor(E, p, T, s, v) - 1.0) < 1e-12


@pytest.mark.parametrize("seed", range(20))
def test_quadrature_matches_weldon_closed_form(seed: int) -> None:
    """Result 2, independent route: the phase-space average equals Weldon's logarithm."""
    E, p, T, s, v = _point(random.Random(10200 + seed))
    assert abs(rb.thermal_factor(E, p, T, s, v) / rb.thermal_factor_closed(E, p, T, s, v) - 1.0) < 1e-10


def test_zero_temperature_limit_through_general_path() -> None:
    """T -> 0 gives the vacuum width with time dilation, Gamma0 m / E; the thermal excess falls as exp(-E- / T)."""
    m, p = 1.0, 1.5
    E = math.hypot(m, p)
    lo = 0.5 * (E - p)
    for s in (1, -1):
        ratios = [abs(rb.thermal_factor(E, p, T, s) - 1.0) / (2.0 * T / p * math.exp(-lo / T)) for T in (0.2, 0.1, 0.05, 0.025, 0.0125)]
        gaps = [abs(r - 1.0) for r in ratios]
        assert all(a > b for a, b in zip(gaps, gaps[1:])) and gaps[-1] < 1e-5
        assert abs(rb.width(2.0, m, p, 1e-3, s) / (2.0 * m / E) - 1.0) < 1e-12


def test_rest_frame_limit_coth_and_tanh() -> None:
    """p -> 0 of the moving-frame result gives coth(m / 4T) (Goldstones) and tanh(m / 4T) (fermions), error ~ p^2."""
    m, T = 1.0, 0.7
    for s, rest in ((1, 1.0 / math.tanh(m / (4 * T))), (-1, math.tanh(m / (4 * T)))):
        # fixed E isolates the p dependence of the phase-space average
        errs = [abs(rb.thermal_factor_closed(m, p, T, s) - rest) for p in (0.08, 0.04, 0.02)]
        assert 3.8 < errs[0] / errs[1] < 4.2 and 3.8 < errs[1] / errs[2] < 4.2
        assert abs(rb.thermal_factor(m, 0.0, T, s) - rest) < 1e-14


@pytest.mark.parametrize("s", [1, -1])
def test_detailed_balance_fixed_point_is_bose_einstein(s: int) -> None:
    """Result 3: occupation of an r mode relaxes to n(E) = 1 / (e^(E/T) - 1) in either bath, from above and below."""
    E, p, T = 1.8, 0.9, 0.6
    g, l = rb.wightman_greater(E, p, T, s), rb.wightman_lesser(E, p, T, s)
    target = 1.0 / math.expm1(E / T)
    for N0 in (0.0, 5.0):
        N = rb.relax_occupation(g, l, N0, 60.0 / (g - l), 0.01 / (g - l))
        assert abs(N / target - 1.0) < 1e-10


def test_low_frequency_drive_is_super_ohmic() -> None:
    """Result 4: Gamma(omega) / omega^2 tends to g^2 T / 8 pi (Goldstones) and N y^2 / (32 pi T) (fermions); the
    relative error falls as (omega / T)^2 on three grids, so gamma(omega -> 0) = 0 (no ohmic friction)."""
    T, g, y, N = 1.0, 0.7, 0.4, 3
    lim_th = g * g * T / (8 * math.pi)
    lim_f = N * y * y / (32 * math.pi * T)
    for fun, lim in ((lambda w: rb.offshell_width_goldstones(w, T, g), lim_th),
                     (lambda w: rb.offshell_width_fermions(w, T, y, N), lim_f)):
        errs = [abs(fun(w) / (w * w) / lim - 1.0) for w in (0.4, 0.2, 0.1)]
        assert 3.8 < errs[0] / errs[1] < 4.2 and 3.8 < errs[1] / errs[2] < 4.2
        assert fun(1e-3) / 1e-3 < 2e-2 * fun(1e-1) / 1e-1      # friction kernel Gamma / omega falls as omega


def test_branching_uses_action_couplings_and_hot_bath_favours_goldstones() -> None:
    """Result 5 with couplings from the action: V2-GB gives R = 1 for n = 1 masses; at T -> 0 the ratio is
    m^2 / (4 N m_f^2 beta^(3/2)); it grows monotonically with T and tends to (16 T^2 / m^2) times that value."""
    card = v2.CardV2(xi_phi=0.3, xi_chi=0.2, lam_chi=1.0, alpha=1e-4, beta=0.0)
    R = gb.visible_ratio(card, 1.0, 1.0)
    assert abs(R - 1.0) < 1e-10
    m, mf, N = 1.0, 0.2, 3
    beta = 1 - 4 * mf * mf / (m * m)
    cold = m * m / (4 * N * R * R * mf * mf * beta**1.5)
    assert abs(rb.branching_ratio_in_bath(m, mf, 1e-3, R, N) / cold - 1.0) < 1e-10
    temps = [0.05, 0.2, 1.0, 5.0]
    ratios = [rb.branching_ratio_in_bath(m, mf, T, R, N) for T in temps]
    assert all(a < b for a, b in zip(ratios, ratios[1:]))
    errs = [abs(rb.branching_ratio_in_bath(m, mf, T, R, N) / (cold * 16 * T * T / (m * m)) - 1.0) for T in (5.0, 10.0, 20.0)]
    assert errs[2] < 1e-3 and 3.8 < errs[0] / errs[1] < 4.2
