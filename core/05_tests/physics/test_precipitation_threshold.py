"""Physics tests for wave PT1 (core/03_lanes/persistence/uet_precipitation_threshold.py)."""

from __future__ import annotations

import sys
from math import log, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import expm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))

import uet_precipitation_threshold as pt  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(20261207)


def _jacobian(R, alpha, h, alpha_k, eps=1e-6):
    jac = np.zeros((3, 3))
    for j in range(3):
        dy = np.zeros(3)
        dy[j] = eps
        f = lambda y: np.array(pt.rhs(0.0, y, R, alpha, h, alpha_k, 0.0, 0.0, 1.0))
        jac[:, j] = (f(dy) - f(-dy)) / (2 * eps)
    return jac


@pytest.mark.parametrize("i", range(20))
def test_thermal_instability_time_from_the_energy_equation(i):
    R, alpha, h, ak = RNG.uniform(0.1, 30), RNG.uniform(-0.5, 0.9), RNG.uniform(0, 1), RNG.uniform(0.5, 1.5)
    jac = _jacobian(R, alpha, h, ak)
    assert jac[2, 2] == pytest.approx(1.0 / pt.t_ti(R, alpha, h), rel=1e-8)


def test_field_value_ten_ninths():
    assert pt.t_ti(1.0, 0.5, 0.0) == pytest.approx(10.0 / 9.0, rel=1e-14)


@pytest.mark.parametrize("i", range(20))
def test_linear_roots_are_the_eigenvalues_of_the_blob_equations(i):
    R, ak = RNG.uniform(0.05, 30), RNG.uniform(0.5, 1.5)
    ev = np.linalg.eigvals(_jacobian(R, 0.5, 0.0, ak))
    ev = ev[np.argsort(np.abs(ev))][1:]  # drop the neutral x mode
    roots = pt.linear_roots(R, 0.5, 0.0, ak)
    for r in roots:
        assert np.min(np.abs(ev - r)) < 1e-6 * abs(r)


def test_oscillation_sets_in_at_half_buoyancy_frequency():
    r_star = 0.9 / (2.0 * sqrt(pt.n2()))
    assert np.all(np.isreal(pt.linear_roots(0.999 * r_star)))
    assert not np.any(np.isreal(pt.linear_roots(1.001 * r_star)))
    assert np.real(pt.linear_roots(5.0)[0]) == pytest.approx(1.0 / (2.0 * pt.t_ti(5.0)), rel=1e-12)


@pytest.mark.parametrize("R", [0.2, 1.0, 10.0])
def test_small_blob_follows_the_linear_solution(R):
    d0 = 1e-12
    s0 = -(5.0 / 3.0) * log(1.0 + d0)
    y0 = np.array([0.0, 0.0, s0])
    t = 3.0
    sol = solve_ivp(pt.rhs, (0, t), y0, args=(R, 0.5, 0.0, 1.1, 0.0, 0.0, 1.0), method="DOP853", rtol=1e-12,
                    atol=1e-24)
    lin = expm(_jacobian(R, 0.5, 0.0, 1.1) * t) @ y0
    assert sol.y[2, -1] == pytest.approx(lin[2], rel=1e-5)
    assert sol.y[1, -1] == pytest.approx(lin[1], rel=1e-5)


def test_closed_form_is_the_small_amplitude_limit_of_the_drag_equations():
    errs = []
    for d0 in (1e-1, 1e-2, 1e-3):
        a = pt.size_for_ratio(10.0, d0)
        errs.append(abs(pt.critical_ratio(d0, a, 0.75) / 10.0 - 1.0))
    assert errs[0] > errs[1] > errs[2]
    assert errs[2] < 5e-3


def test_threshold_scales_as_inverse_square_root_of_blob_size():
    d0, a = 1e-3, 1e-6
    slope = log(pt.critical_ratio(d0, a, 0.75) / pt.critical_ratio(d0, 4 * a, 0.75)) / log(4.0)
    assert slope == pytest.approx(0.5, abs=0.03)


def test_larger_overdensity_condenses_at_longer_cooling_time():
    vals = [pt.critical_ratio(d0) for d0 in (0.1, 0.3, 1.0)]
    assert vals[0] < vals[1] < vals[2] < 3.0
