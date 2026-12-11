"""Physics checks for wave DW1: daily weighting of the least-cost water-use efficiency
(core/03_lanes/persistence/uet_daily_wue.py)."""

from __future__ import annotations

import importlib
from math import log, pi, sin

import numpy as np
import pytest

pytestmark = pytest.mark.physics

dw = importlib.import_module("core.03_lanes.persistence.uet_daily_wue")
ps = importlib.import_module("core.03_lanes.persistence.uet_plant_share")


def test_light_weighted_deficit_matches_closed_form_at_random_points():
    """<D>_I / D24 = 1 - a pi sin(phi) / 4, phi = 2 pi (6 - t_peak) / 24 (integral of sin u cos(u + phi) on [0, pi])."""
    rng = np.random.default_rng(21)
    for _ in range(20):
        a, tp, D24 = rng.uniform(0, 0.9), rng.uniform(0, 24), rng.uniform(300, 3000)
        exact = 1.0 - a * pi * sin(2 * pi * (6.0 - tp) / 24.0) / 4.0
        assert dw.light_weighted_deficit(D24, a, tp, n=4000) / D24 == pytest.approx(exact, rel=1e-6)


def test_trapezoid_converges_at_second_order():
    ref = 1.0 - 0.6 * pi * sin(2 * pi * (6.0 - 14.5) / 24.0) / 4.0
    e = [abs(dw.light_weighted_deficit(1.0, 0.6, n=n) - ref) for n in (50, 100, 200)]
    for e1, e2 in zip(e, e[1:]):
        assert 1.9 < log(e1 / e2) / log(2.0) < 2.1


def test_slow_mode_equals_fick_at_light_weighted_deficit():
    rng = np.random.default_rng(22)
    for _ in range(20):
        T, D24, a, ca = rng.uniform(10, 30), rng.uniform(400, 2500), rng.uniform(0, 0.8), rng.uniform(30, 60)
        Dl = dw.light_weighted_deficit(D24, a, n=800)
        chi = ps.chi_opt(T, Dl, ca)
        assert dw.daily_wue("slow", T, D24, a, ca, n=800) == pytest.approx(ca * (1 - chi) / (1.6 * Dl), rel=1e-10)


def test_no_daily_cycle_recovers_pf1_in_both_modes():
    for mode in ("slow", "fast"):
        assert dw.daily_factor(mode, 25.0, 1500.0, 0.0, 40.0, n=400) == pytest.approx(1.0, rel=1e-12)


def test_night_loss_divides_by_one_plus_fraction():
    base = dw.daily_factor("fast", 25.0, 1500.0, 0.5, 40.0, n=400)
    for f in (0.05, 0.1, 0.2):
        assert dw.daily_factor("fast", 25.0, 1500.0, 0.5, 40.0, f_night=f, n=400) == pytest.approx(base / (1 + f), rel=1e-12)


def test_sign_follows_when_the_air_is_driest():
    """Driest in the afternoon lowers daily WUE; driest at night (no carbon then) raises it."""
    for mode in ("slow", "fast"):
        assert dw.daily_factor(mode, 25.0, 1500.0, 0.5, 40.0, t_peak=14.5, n=400) < 1.0
        assert dw.daily_factor(mode, 25.0, 1500.0, 0.5, 40.0, t_peak=2.0, n=400) > 1.0
