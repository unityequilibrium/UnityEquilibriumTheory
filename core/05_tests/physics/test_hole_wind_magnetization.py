"""Physics tests for wave WM1 (core/03_lanes/persistence/uet_hole_wind_magnetization.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics

wm = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_magnetization")
RNG = np.random.default_rng(20261205)


@pytest.mark.parametrize("v_m", 10 ** RNG.uniform(-2, 4, 20))
def test_michel_point_is_one_third_kinetic_and_sigma_one(v_m):
    """Minimum of E = v^2/2 + v_M^3/v: v = v_M, kinetic share 1/3 (Beskin 2011's bound met), sigma_w = 1."""
    v, q, s = wm.michel_point(v_m)
    assert abs(v / v_m - 1) < 1e-6
    assert abs(q - 1 / 3) < 1e-7
    assert abs(s - 1) < 1e-6


@pytest.mark.parametrize("k", range(20))
def test_far_zone_flux_freezing_identities(k):
    """From B_phi r v = const and rho v r^2 = const: sigma_w ~ v^-3 and Poynting per mass = sigma_w v^2 = v_M^3/v."""
    v_m = 10 ** RNG.uniform(-1, 1)
    v1, v2 = 10 ** RNG.uniform(-1, 1, 2) * v_m
    assert abs(wm.sigma_far_zone(v2, v_m) / wm.sigma_far_zone(v1, v_m) / (v1 / v2) ** 3 - 1) < 1e-12
    assert abs(wm.sigma_far_zone(v1, v_m) * v1**2 / (v_m**3 / v1) - 1) < 1e-12
    assert abs(wm.sigma_from_kinetic_share(1 / (1 + 2 * wm.sigma_far_zone(v1, v_m))) / wm.sigma_far_zone(v1, v_m) - 1) < 1e-12


def test_michel_wind_arrives_at_the_fast_speed():
    """sigma_w = 1 means v^2 = B^2/(4 pi rho) = v_A^2: the cold wind is exactly fast-magnetosonic, so no shock."""
    _, _, s = wm.michel_point(3.0)
    assert abs(s - 1) < 1e-6
    with pytest.raises(ValueError):
        wm.compression(1.0)


@pytest.mark.parametrize("sigma", 10 ** RNG.uniform(-4, math.log10(0.98), 20))
def test_shock_conserves_mass_momentum_energy_and_flux(sigma):
    """Second route: rebuild the fluxes in physical units (rho1 = v1 = 1, B1 = sqrt(4 pi sigma)) on both sides."""
    x, p, beta, _ = wm.post_shock(sigma)
    rho1, v1 = 1.0, 1.0
    b1 = math.sqrt(4 * math.pi * sigma)
    rho2, v2, b2, p2 = rho1 * x, v1 / x, b1 * x, p * rho1 * v1**2
    assert abs(rho1 * v1 - rho2 * v2) < 1e-12
    assert abs(b1 * v1 - b2 * v2) < 1e-12
    mom1 = rho1 * v1**2 + b1**2 / (8 * math.pi)
    mom2 = rho2 * v2**2 + p2 + b2**2 / (8 * math.pi)
    assert abs(mom1 - mom2) < 1e-11 * mom1
    en1 = rho1 * v1**3 / 2 + v1 * b1**2 / (4 * math.pi)
    en2 = rho2 * v2**3 / 2 + 2.5 * p2 * v2 + v2 * b2**2 / (4 * math.pi)
    assert abs(en1 - en2) < 1e-11 * en1
    assert abs(beta - p2 / (b2**2 / (8 * math.pi))) < 1e-10 * beta


@pytest.mark.parametrize("sigma", 10 ** RNG.uniform(-4, math.log10(0.98), 20))
def test_downstream_is_sub_fast_and_upstream_super_fast(sigma):
    """Evolutionary shock: upstream v1 > v_A1 (sigma < 1), downstream v2 < sqrt(c_s2^2 + v_A2^2)."""
    x, p, _, _ = wm.post_shock(sigma)
    v2 = 1 / x
    cs2 = wm.GAMMA * p / x
    va2 = sigma * x            # B2^2 / (4 pi rho2) with rho1 = v1 = 1
    assert sigma < 1
    assert v2**2 < cs2 + va2


def test_weak_field_limit_through_general_path():
    """sigma -> 0: X -> 4 and beta * sigma -> 3/32 (strong hydrodynamic shock)."""
    x, p, beta, heat = wm.post_shock(1e-7)
    assert abs(x - 4) < 1e-5
    assert abs(beta * 1e-7 / (3 / 32) - 1) < 1e-5
    assert abs(heat - 2.5 * 0.75 / 4 / 0.5) < 1e-5


def test_heated_share_falls_to_zero_toward_sigma_one():
    s = [0.01, 0.1, 0.3, 0.6, 0.9, 0.99]
    h = [wm.post_shock(v)[3] for v in s]
    assert all(a > b for a, b in zip(h, h[1:]))
    assert h[-1] < 1e-6


@pytest.mark.parametrize("beta", 10 ** RNG.uniform(-2, 2, 10))
def test_sigma_for_beta_round_trip(beta):
    assert abs(wm.post_shock(wm.sigma_for_beta(beta))[2] / beta - 1) < 1e-9


def test_report_numbers():
    nb = wm.report()
    assert abs(nb.michel_kinetic_share - 1 / 3) < 1e-6
    assert 0.06 < nb.sigma_for_beta_half < 0.07
    assert 0.07 < nb.rough_sigma_for_beta_half < 0.08
    assert 0.8 < nb.heated_share_sigma_0p01 < 0.9
    assert nb.heated_share_sigma_0p5 < 0.03
    assert nb.turb_burned_sigma_0p01 < 0.1 < 0.99 < nb.turb_burned_sigma_0p5
