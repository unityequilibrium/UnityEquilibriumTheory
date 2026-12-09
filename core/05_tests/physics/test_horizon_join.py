"""Physics tests for wave HJ1 (03_lanes/observation/uet_horizon_join.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics
hj = importlib.import_module("core.03_lanes.observation.uet_horizon_join")
RNG = np.random.default_rng(87)
PTS = [(float(RNG.uniform(0.05, 0.6)), float(10 ** RNG.uniform(-1.5, 1.2))) for _ in range(20)]


@pytest.mark.parametrize("om,a", PTS)
def test_chain_ledger_reach_final(om, a):
    """Theorem (Hdot <= 0, H -> H_L): R_A <= R_E <= R_L at every epoch."""
    k = {"om": om}
    ra, re, rl = hj.r_apparent(a, **k), hj.r_event(a, **k), hj.r_final(om)
    assert ra <= re * (1 + 1e-12)
    assert re <= rl * (1 + 1e-12)


@pytest.mark.parametrize("om,a", PTS)
def test_ledger_fill_is_dark_energy_share(om, a):
    """Identity: (R_A / R_L)^2 = Omega_Lambda(a) in flat FRW."""
    assert hj.ledger_fill(a, om=om) == pytest.approx(hj.omega_lambda(a, om=om), rel=1e-12)


@pytest.mark.parametrize("w", [-0.95, -0.8, -0.6, -1.05, -1.2])
def test_single_fluid_ratio_against_integral(w):
    """Second route: R_E / R_A = 2 / (-1 - 3w) from the closed form and from the integral (one fluid)."""
    k = {"om": 0.0, "orad": 0.0, "w": w}
    num = hj.r_event(1.0, **k) / hj.r_apparent(1.0, **k)
    assert num == pytest.approx(hj.ratio_single_fluid(w), rel=1e-8)
    assert (num >= 1.0) is (w >= -1.0)


def test_phantom_future_breaks_chain_with_real_matter():
    assert hj.r_event(1.0, w=-1.1) < hj.r_apparent(1.0, w=-1.1)
    assert hj.r_event(1.0, w=-0.9) > hj.r_apparent(1.0, w=-0.9)


@pytest.mark.parametrize("a", [20.0, 50.0, 100.0])
def test_all_three_meet_late(a):
    eps = hj.OM * a ** -3 / hj.OL
    rl = hj.r_final()
    assert hj.r_apparent(a) == pytest.approx(rl, abs=2 * eps)
    assert hj.r_event(a) == pytest.approx(rl, abs=2 * eps)


def test_today_numbers():
    r = hj.report()
    assert r["ledger_fill_today"] == pytest.approx(0.685, abs=1e-3)
    assert r["reach_fill_today"] == pytest.approx(0.905, abs=2e-3)
