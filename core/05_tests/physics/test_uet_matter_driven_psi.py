"""Physics tests for the matter-driven psi sandbox (core/03_lanes/observation/uet_matter_driven_psi.py)."""

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics
m = importlib.import_module("core.03_lanes.observation.uet_matter_driven_psi")


def test_matter_era_limit_through_general_path():
    # Omega_m = 1, no radiation: phi'' + 1.5 phi' = -3 beta has the attractor phi' = -2 beta (Damour-Nordtvedt class).
    for beta in (1e-6, 3e-4, 0.1):
        sol, _ = m.solve(beta, om=1.0, orad=0.0, z_start=1e4)
        assert abs(sol(0.0)[1] / (-2.0 * beta) - 1.0) < 1e-5


def test_linear_in_coupling():
    rng = np.random.default_rng(7)
    sol1, _ = m.solve(1e-6)
    for beta in rng.uniform(1e-8, 1e-2, 20):
        sol, _ = m.solve(beta)
        assert abs(sol(0.0)[0] / (sol1(0.0)[0] * beta / 1e-6) - 1.0) < 1e-6


def test_radiation_era_barely_moves():
    # Deep in radiation domination the source Omega_m is tiny: phi from z = 4e8 to z = 1e6 is far below its matter-era motion.
    sol, n0 = m.solve(1.0)
    early = abs(sol(-np.log1p(1e6))[0] - sol(n0)[0])
    late = abs(sol(0.0)[0] - sol(-np.log1p(1e6))[0])
    assert early < 1e-2 * late
