"""Physics tests for wave DC1 (03_lanes/observation/uet_drop_count.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
dc = importlib.import_module("core.03_lanes.observation.uet_drop_count")
sc1 = importlib.import_module("core.03_lanes.observation.uet_seed_count_inflation")
RNG = np.random.default_rng(59)
V4S = [float(10 ** RNG.uniform(13.0, 16.0)) for _ in range(20)]


def test_vacuum_term_cancels_from_temperature_law():
    """Derivation check: with rho = a T^4 + B, p = a T^4/3 - B, d ln T / d ln a = -1 for any B."""
    t, a, b = sp.symbols("T a_c B", positive=True)
    assert sp.simplify(dc.dlnT_dlna(t, a, b) + 1) == 0


@pytest.mark.parametrize("g,dv", [(dc.G_QCD, 0.145 ** 4), (dc.G_QCD, 0.235 ** 4), (dc.G_EW, dc.DV_EW)])
def test_acceleration_boundary(g, dv):
    """Known identity: the comoving Hubble radius grows (rho + 3p > 0) only while radiation outweighs the vacuum."""
    t_acc = dc.accel_temperature(dv, g)
    for t, grows in ((1.02 * t_acc, True), (0.98 * t_acc, False)):
        a_c = math.pi ** 2 / 30 * g
        rho, p = a_c * t ** 4 + dv, a_c * t ** 4 / 3 - dv
        assert (rho + 3 * p > 0) is grows


@pytest.mark.parametrize("v4", V4S)
def test_count_law_is_padmanabhan_eq59(v4):
    """Second route: at Delta = 1, G = 1 the solved count equals Padmanabhan's closed formula."""
    om, orad = sc1.OMEGA_M, sc1.OMEGA_R
    rho_m0 = 3 * om * sc1.H0_GEV ** 2 * sc1.M_P ** 2
    rho_r0 = sc1.rho_r0(orad)
    mine = dc.rho_lambda_from_count(v4, rho_m0, rho_r0)
    assert mine == pytest.approx(sc1.padmanabhan_rho_lambda(v4, om, orad), rel=1e-10)


@pytest.mark.parametrize("v4", V4S[:10])
def test_solved_lambda_gives_back_four_pi(v4):
    """Third route through SC1's forward count: the universe with the solved Lambda has I_c = 4 pi."""
    delta = float(RNG.uniform(1.0, 3.0))
    gfac = sc1.g_factor()
    rho_m0 = 3 * sc1.OMEGA_M * sc1.H0_GEV ** 2 * sc1.M_P ** 2
    rho_r0 = sc1.rho_r0(sc1.OMEGA_R)
    rho_l = dc.rho_lambda_from_count(v4, rho_m0, rho_r0, gfac=gfac, delta=delta)
    h0 = math.sqrt((rho_m0 + rho_l) / 3.0) / sc1.M_P
    om, ol = rho_m0 / (rho_m0 + rho_l), rho_l / (rho_m0 + rho_l)
    orad = rho_r0 / (3 * h0 ** 2 * sc1.M_P ** 2)
    ic = sc1.mode_count(v4, sc1.rmax_closed(om, ol), orad=orad, gfac=gfac * delta ** (-1 / 3), h0=h0)
    assert ic == pytest.approx(4 * math.pi, rel=1e-9)


@pytest.mark.parametrize("v4", V4S[:10])
def test_entropy_made_at_a_transition_scales_lambda_as_delta_minus_two(v4):
    delta = float(RNG.uniform(1.0, 20.0))
    rm, rr = 1e-46, 1e-50
    ratio = dc.rho_lambda_from_count(v4, rm, rr, delta=delta) / dc.rho_lambda_from_count(v4, rm, rr)
    assert ratio == pytest.approx(delta ** -2, rel=1e-10)


def test_dilution_limits():
    g, t = dc.G_QCD, 0.15
    assert dc.dilution(1e-30, t, g) == pytest.approx(1.0, abs=1e-20)
    big = 1e6 * dc.rad_density(t, g)
    assert dc.dilution(big, t, g) == pytest.approx(1e6 ** 0.75, rel=1e-5)
