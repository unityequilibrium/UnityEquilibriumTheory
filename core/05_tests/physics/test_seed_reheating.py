"""Physics tests for wave RH1 (03_lanes/observation/uet_seed_reheating.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
rh = importlib.import_module("core.03_lanes.observation.uet_seed_reheating")
sc1 = rh.sc1
RNG = np.random.default_rng(79)
HIST = [(float(RNG.uniform(0.3, 1.3)), float(10 ** RNG.uniform(-12, 0)), float(RNG.uniform(0.0, 1.0)))
        for _ in range(20)]


@pytest.mark.parametrize("mu,x,w", HIST)
def test_efolds_do_not_depend_on_reheating(mu, x, w):
    """Second route: N_* built forward from a history satisfying the count equals the closed form for any (x, w)."""
    assert rh.n_star_forward(mu, x, w) == pytest.approx(rh.n_star(mu), rel=1e-11)


@pytest.mark.parametrize("mu,x,w", HIST)
def test_efold_slope(mu, x, w):
    h = 1e-3
    assert (rh.n_star(mu + h) - rh.n_star(mu - h)) / (2 * h) == pytest.approx(6 * math.pi ** 2, rel=1e-10)


@pytest.mark.parametrize("mu,x,w", HIST)
def test_required_reheating_closes_the_count(mu, x, w):
    """The x found for a target scale gives back 4 pi mu through SC1's forward mode count."""
    g = sc1.g_factor()
    v4 = sc1.inflation_scale(rh._rmax(), mu=mu, gfac=g, x=x, w=w)
    xr = rh.x_for_scale(v4, mu, w) if abs(1 / (3 * (1 + w)) - 0.25) > 1e-3 else x
    assert sc1.mode_count(v4, rh._rmax(), gfac=g, x=xr, w=w) == pytest.approx(4 * math.pi * mu, rel=1e-10)


def test_reheating_temperature_scales_as_inverse_root_r_for_matter_reheating():
    rs = [float(10 ** RNG.uniform(-5.3, -1.5)) for _ in range(20)]
    ts = [rh.t_reheat(rh.v4_of_r(r), rh.x_for_scale(rh.v4_of_r(r))) for r in rs]
    for r, t in zip(rs, ts):
        assert t * math.sqrt(r) == pytest.approx(ts[0] * math.sqrt(rs[0]), rel=1e-9)


def test_starobinsky_point_is_self_consistent():
    s = rh.starobinsky(1.0)
    assert sc1.tensor_ratio(s["V14"]) == pytest.approx(12 / s["N_star"] ** 2, rel=1e-12)
    g = sc1.g_factor()
    assert sc1.mode_count(s["V14"], rh._rmax(), gfac=g, x=s["x"], w=0.0) == pytest.approx(4 * math.pi, rel=1e-10)


@pytest.mark.parametrize("data", ["Planck2018", "P-ACT-LB"])
@pytest.mark.parametrize("p", [2.0, 3.0])
def test_window_edges_sit_at_two_sigma(data, p):
    lo, hi = rh.mu_window(data, p)
    assert rh.tension(lo, data, p) == pytest.approx(-2.0, abs=1e-9)
    assert rh.tension(hi, data, p) == pytest.approx(2.0, abs=1e-9)


def test_pivot_unit():
    """1 Mpc = 3.0857e22 m and hbar c = 1.9733e-16 GeV m."""
    assert rh.MPC_GEV_INV == pytest.approx(1.5638e38, rel=1e-4)
