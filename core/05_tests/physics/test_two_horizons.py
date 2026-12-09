"""Physics tests for wave TH1 (03_lanes/observation/uet_two_horizons.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
th = importlib.import_module("core.03_lanes.observation.uet_two_horizons")
RNG = np.random.default_rng(86)
PTS = [(float(RNG.uniform(0.05, 0.6)), float(10 ** RNG.uniform(-5, -3.5)), float(10 ** RNG.uniform(-2, 1)))
       for _ in range(20)]


@pytest.mark.parametrize("om,orad,a", PTS)
def test_first_law_exact_at_apparent_horizon(om, orad, a):
    """Identity (Friedmann + continuity): T dS = -dE at R_A for any flat content."""
    assert th.first_law_apparent(a, om=om, orad=orad) == pytest.approx(1.0, rel=1e-12)


@pytest.mark.parametrize("om,orad,a", PTS[:10])
def test_event_horizon_rate_by_finite_difference(om, orad, a):
    """Second route: dR_E/dt = H R_E - 1 against a numerical derivative of the integral (dt = da / (a H))."""
    k = {"om": om, "orad": orad}
    h = th.e_of_a(a, **k)
    da = 1e-5 * a
    num = (th.r_event(a + da, **k) - th.r_event(a - da, **k)) / (2 * da) * a * h
    assert num == pytest.approx(h * th.r_event(a, **k) - 1.0, rel=1e-6, abs=1e-9)


def test_de_sitter_limit_event_horizon():
    """Known limit: no matter, R_E = 1/H exactly."""
    for ol in (0.3, 0.7, 1.0):
        assert th.r_event(1.0, om=0.0, orad=0.0, ol=ol) == pytest.approx(1 / math.sqrt(ol), rel=1e-10)


@pytest.mark.parametrize("a", [30.0, 60.0, 120.0])
def test_event_horizon_ratio_tends_to_quarter(a):
    """Analytic late-time limit 1/4 (eps expansion) against the full integral; error shrinks like eps."""
    eps = th.OM * a ** -3 / th.OL
    assert th.first_law_event(a) == pytest.approx(0.25, abs=3 * eps + 1e-9)
    assert th.r_event(a) / th.r_apparent(a) == pytest.approx(1 + 3 * eps / 8, abs=eps ** 2 * 5 + 1e-12)


def test_equipartition_is_one_in_de_sitter_at_apparent_horizon():
    assert th.equipartition(1.0, th.r_apparent(1.0, om=0.0, orad=0.0), om=0.0, orad=0.0) == pytest.approx(1.0, rel=1e-14)


def test_today_numbers():
    r = th.report()
    assert r["R_A_today_Gly"] == pytest.approx(14.5, abs=0.1)
    assert r["R_E_today_Gly"] == pytest.approx(16.7, abs=0.1)
    assert r["first_law_event_today"] == pytest.approx(0.208, abs=0.002)
    assert r["first_law_apparent_today"] == pytest.approx(1.0, rel=1e-12)
