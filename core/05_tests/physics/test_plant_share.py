"""Physics checks for wave PF1: plant share of sunlight from maximum power and least-cost selection
(core/03_lanes/persistence/uet_plant_share.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest
from scipy.optimize import minimize_scalar

pytestmark = pytest.mark.physics

ps = importlib.import_module("core.03_lanes.persistence.uet_plant_share")


def _total_cost(chi, T, D, ca, beta):
    """Unit costs per carbon gained: a E/A + b Vcmax/A with b/a = beta (eta* = 1), Fick's law and the
    RuBisCO-limited rate A = Vcmax (ci - G*)/(ci + K) (Stocker 2020 eqs. 3-6)."""
    ci = chi * ca
    K, G = ps.k_michaelis(T), ps.gamma_star(T)
    return 1.6 * D / (ca * (1.0 - chi)) + beta * (ci + K) / (ci - G)


def test_chi_formula_is_the_least_cost_optimum_at_random_points():
    rng = np.random.default_rng(5)
    for _ in range(20):
        T = rng.uniform(5.0, 35.0)
        D = rng.uniform(200.0, 4000.0)
        ca = rng.uniform(28.0, 80.0)
        beta = rng.uniform(80.0, 300.0)
        lo = ps.gamma_star(T) / ca + 1e-9
        res = minimize_scalar(_total_cost, bounds=(lo, 1 - 1e-9), args=(T, D, ca, beta), method="bounded",
                              options={"xatol": 1e-13})
        assert res.x == pytest.approx(ps.chi_opt(T, D, ca, beta=beta), rel=1e-6)


def test_max_power_flux_is_half_the_radiative_drive():
    """G = J (Ts - Tr)/Tr with Ts - Tr = (R_s - R_t0 - J)/k_r (1/Ts dependence neglected, Kleidon eq. 3-4)."""
    rng = np.random.default_rng(8)
    for _ in range(20):
        Rs, Rt0, kr = rng.uniform(100, 300), rng.uniform(0, 90), rng.uniform(3, 6)
        G = lambda J: -J * (Rs - Rt0 - J) / kr
        res = minimize_scalar(G, bounds=(0.0, Rs - Rt0), method="bounded", options={"xatol": 1e-12})
        assert res.x == pytest.approx(ps.j_opt(Rs, Rt0), rel=1e-7)


def test_zero_photorespiration_limit_through_general_path(monkeypatch):
    monkeypatch.setattr(ps, "GSTAR25", 0.0)
    T, D, ca = 20.0, 1200.0, 40.0
    x = ps.xi(T)
    assert ps.chi_opt(T, D, ca) == pytest.approx(x / (x + D ** 0.5), rel=1e-14)


def test_still_air_and_dry_air_limits():
    """D -> 0: stomata open fully, chi -> 1; very dry air: chi -> G*/c_a, the CO2 compensation floor."""
    T, ca = 25.0, 40.0
    assert ps.chi_opt(T, 1e-6, ca) == pytest.approx(1.0, abs=1e-4)
    assert ps.chi_opt(T, 1e12, ca) == pytest.approx(ps.gamma_star(T) / ca, rel=1e-3)


def test_water_cap_joins_energy_limit_continuously():
    Rs, Rt0, T = 200.0, 60.0, 25.0
    le_pot = ps.evaporation(Rs, Rt0, T, 1e9)
    below = ps.evaporation(Rs, Rt0, T, le_pot * (1 - 1e-12))
    above = ps.evaporation(Rs, Rt0, T, le_pot * (1 + 1e-12))
    assert below == pytest.approx(above, rel=1e-11)
    assert ps.evaporation(Rs, Rt0, T, 0.0) == 0.0


def test_signs_more_co2_helps_drier_air_hurts():
    T = 25.0
    e_ca = [ps.eta_water(T, 1500.0, ca) for ca in (28.0, 40.0, 56.0)]
    assert e_ca[0] < e_ca[1] < e_ca[2]
    e_D = [ps.eta_water(T, D, 40.0) for D in (500.0, 1000.0, 2000.0, 4000.0)]
    assert all(b < a for a, b in zip(e_D, e_D[1:]))


def test_wue_by_fick_identity():
    """A/E = iWUE / D with iWUE = c_a (1 - chi)/1.6 (Stocker 2020 eq. after 13), independent of g_s."""
    T, D, ca = 18.0, 900.0, 41.0
    chi = ps.chi_opt(T, D, ca)
    for gs in (0.01, 0.3, 2.0):
        A, E = gs * ca * (1 - chi), 1.6 * gs * D
        assert A / E == pytest.approx(ps.wue_molar(T, D, ca), rel=1e-13)


def test_bernacchi_values_at_standard_point():
    """Second route: G*(25 C) = 4.332 Pa and K(25 C) = Kc25 (1 + pO2/Ko25) from the cited tables."""
    assert ps.gamma_star(25.0) == pytest.approx(4.332, rel=1e-12)
    assert ps.k_michaelis(25.0) == pytest.approx(39.97 * (1 + 0.209476 * 101325 / 27480), rel=1e-12)
