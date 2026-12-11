"""Physics checks for wave LA1: canopy warmer than air lowers the PF1 water-use efficiency
(core/03_lanes/persistence/uet_leaf_air.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

la = importlib.import_module("core.03_lanes.persistence.uet_leaf_air")
ps = importlib.import_module("core.03_lanes.persistence.uet_plant_share")


def test_energy_books_close_at_random_points():
    """H + L E = J_opt (maximum power fixes the sum; rain only moves the split)."""
    rng = np.random.default_rng(3)
    for _ in range(20):
        Rs, Rt0, T, Pw = rng.uniform(120, 300), rng.uniform(20, 100), rng.uniform(5, 35), rng.uniform(0, 200)
        total = la.sensible_heat(Rs, Rt0, T, Pw) + ps.evaporation(Rs, Rt0, T, Pw)
        assert total == pytest.approx(ps.j_opt(Rs, Rt0), rel=1e-13)
        assert la.sensible_heat(Rs, Rt0, T, Pw) >= 0.0


def test_bulk_transfer_inverts_at_random_points():
    rng = np.random.default_rng(4)
    for _ in range(20):
        H, ga = rng.uniform(0, 150), rng.uniform(0.005, 0.1)
        assert la.RHO_CP * ga * la.canopy_warming(H, ga) == pytest.approx(H, rel=1e-14)


def test_saturation_curve_matches_pf1_slope():
    """Second route: the numerical slope of e_sat equals PF1's analytic s(T)."""
    for T in (0.0, 12.0, 25.0, 38.0):
        h = 1e-4
        num = (la.e_sat(T + h) - la.e_sat(T - h)) / (2 * h)
        assert num == pytest.approx(ps.sat_slope(T), rel=1e-8)


def test_small_warming_is_slope_times_dT():
    T, D, dT = 22.0, 1200.0, 1e-3
    assert la.canopy_deficit(T, D, dT) - D == pytest.approx(ps.sat_slope(T) * dT, rel=1e-3)


def test_well_coupled_canopy_recovers_pf1():
    f = la.wue_factor(200.0, 60.0, 25.0, 1e9, 1500.0, 40.0, g_a=1e9)
    assert f == pytest.approx(1.0, abs=1e-9)


def test_factor_below_one_rises_with_coupling_and_dry_sites_lose_more():
    args = (250.0, 80.0, 25.0)
    f_ga = [la.wue_factor(*args, 1e9, 2000.0, 40.0, g) for g in (0.01, 0.02, 0.05, 0.2)]
    assert all(0 < a < b <= 1 for a, b in zip(f_ga, f_ga[1:]))
    wet = la.wue_factor(*args, 1e9, 2000.0, 40.0, 0.02)
    dry = la.wue_factor(*args, 20.0, 2000.0, 40.0, 0.02)
    assert dry < wet < 1.0
