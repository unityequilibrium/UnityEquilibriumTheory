"""Physics tests for wave CD1 (core/03_lanes/persistence/uet_cloud_delivery.py)."""

from __future__ import annotations

import sys
from math import log, pi, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))

import uet_cloud_delivery as cd  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(71207)


def _pericentre(r0, v_r, v_t, v_c, m):
    """Second route: integrate the orbit in the plane until the radial velocity turns from - to +."""
    def rhs(t, y):
        x, yy, vx, vy = y
        r = sqrt(x * x + yy * yy)
        g = v_c * v_c / r + cd.G * m / (r * r)
        return [vx, vy, -g * x / r, -g * yy / r]
    turn = lambda t, y: y[0] * y[2] + y[1] * y[3]
    turn.terminal, turn.direction = True, 1
    sol = solve_ivp(rhs, (0, 50 * r0 / v_c), [r0, 0.0, v_r, v_t], method="DOP853", rtol=1e-12, atol=1e-15,
                    events=turn)
    y = sol.y_events[0][0]
    return sqrt(y[0] ** 2 + y[1] ** 2)


@pytest.mark.parametrize("i", range(20))
def test_capture_speed_gives_pericentre_at_capture_radius(i):
    r0, rc = RNG.uniform(0.5, 10.0), RNG.uniform(0.02, 0.2)
    v_c, m = RNG.uniform(150, 350), 10 ** RNG.uniform(8, 9.5)
    v_r = -RNG.uniform(0, 300)
    v_t = sqrt(cd.capture_speed2(v_r, r0, rc, v_c, m))
    assert _pericentre(r0, v_r, v_t, v_c, m) == pytest.approx(rc, rel=1e-7)


@pytest.mark.parametrize("i", range(20))
def test_closed_form_share_equals_average_over_radial_speed(i):
    r, rc = RNG.uniform(0.5, 20.0), 10 ** RNG.uniform(-5, -1.5)
    v_c, s, m = RNG.uniform(150, 350), RNG.uniform(50, 300), 10 ** RNG.uniform(7, 10)
    f = lambda v: (-np.expm1(-cd.capture_speed2(v, r, rc, v_c, m) / (2 * s * s))) * np.exp(-v * v / (2 * s * s))
    avg = quad(f, -12 * s, 12 * s, epsabs=0, epsrel=1e-13, limit=400)[0] / (sqrt(2 * pi) * s)
    assert cd.ballistic_fraction(r, rc, v_c, s, m) == pytest.approx(avg, rel=1e-9)


def test_small_capture_radius_limit_without_hole():
    r, v_c, s = 10.0, 300.0, 150.0
    errs = []
    for rc in (1e-2, 1e-3, 1e-4):
        approx = (rc / r) ** 2 * (v_c * v_c * log(r / rc) / (s * s) + 0.5)
        errs.append(abs(cd.ballistic_fraction(r, rc, v_c, s, 0.0) / approx - 1))
    assert errs[0] > errs[1] > errs[2] and errs[2] < 1e-6


@pytest.mark.parametrize("n", [1, 4, 30])
def test_merged_spin_follows_maxwell_law(n):
    rng = np.random.default_rng(n)
    k = 200000
    j = rng.normal(0.0, 1.0, size=(k, n, 3)).mean(axis=1)
    share = np.mean(np.linalg.norm(j, axis=1) < 0.7)
    p = cd.merged_share(n, 0.7, 1.0)
    assert abs(share - p) < 5 * sqrt(p * (1 - p) / k)


@pytest.mark.parametrize("i", range(20))
def test_drag_speed_solves_the_drag_equation(i):
    v0, chi, a, c = RNG.uniform(50, 400), 10 ** RNG.uniform(1, 5), RNG.uniform(1e-4, 1e-2), RNG.uniform(0.3, 1.2)
    t_end = RNG.uniform(0.1, 5) * 8 * chi * a / (3 * c * v0)
    sol = solve_ivp(lambda t, v: [-(3 * c / (8 * a * chi)) * v[0] ** 2], (0, t_end), [v0], method="DOP853",
                    rtol=1e-13, atol=1e-14)
    assert cd.drag_speed(t_end, v0, chi, a, c) == pytest.approx(sol.y[0, -1], rel=1e-10)


@pytest.mark.parametrize("i", range(20))
def test_stop_radius_is_where_drag_time_equals_orbit_time(i):
    chi, a, c, v_c = 10 ** RNG.uniform(1, 5), RNG.uniform(1e-4, 1e-2), RNG.uniform(0.3, 1.2), RNG.uniform(150, 350)
    r = cd.drag_stop_radius(chi, a, c)
    assert 8 * chi * a / (3 * c * v_c) == pytest.approx(2 * pi * r / v_c, rel=1e-13)


def test_condensing_at_fixed_mass_moves_the_stop_radius_out_as_chi_two_thirds():
    r1 = cd.condensed_stop_radius(1e-2, 2.0, 1e2)
    r2 = cd.condensed_stop_radius(1e-2, 2.0, 1e5)
    assert r2 / r1 == pytest.approx(1e3 ** (2.0 / 3.0), rel=1e-12)
