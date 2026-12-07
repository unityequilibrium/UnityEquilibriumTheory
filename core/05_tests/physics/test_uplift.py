"""Physics checks for wave UP1 (condensation of lifted gas)."""

import sys
from math import exp, log
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_shell_modes as sh  # noqa: E402
import uet_spherical_compression as sc  # noqa: E402
import uet_uplift as up  # noqa: E402

pytestmark = pytest.mark.physics


@pytest.mark.parametrize("seed", range(20))
def test_lifted_contrast_from_entropy_and_pressure_balance(seed):
    # K = T / n^(2/3) with T ~ r^(1-q), n ~ r^-p from the hydrostatic profile; same P => rho ~ K^(-3/5)
    rng = np.random.default_rng(700 + seed)
    q, ak, u = float(rng.uniform(0.6, 1.0)), float(rng.uniform(1.0, 1.5)), float(10 ** rng.uniform(0.01, 1))
    tau, p = sc.profile(q, ak)
    k = lambda r: r**tau / (r ** (-p)) ** (2.0 / 3.0)  # noqa: E731
    assert (k(1.0) / k(1.0 / u)) ** 0.6 - 1.0 == pytest.approx(up.contrast_from_lift(u, ak), rel=1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_initial_pull_is_buoyancy_of_the_lifted_gas(seed):
    rng = np.random.default_rng(800 + seed)
    u, R0 = float(10 ** rng.uniform(0.01, 1)), float(10 ** rng.uniform(-1, 2))
    d0 = up.contrast_from_lift(u)
    y0 = [1.0, 0.0, -(5.0 / 3.0) * log(1.0 + d0)]
    assert sh.sheet_rhs(0.0, y0, R0, 1.0, 1.0, sc.ALPHA_K)[1] == pytest.approx(-2.0 * d0 / (1.0 + d0), rel=1e-12)


def test_tiny_lift_recovers_the_small_perturbation_threshold():
    u = (1.0 + sc.DELTA0) ** (1.0 / (0.6 * sc.ALPHA_K))
    assert up.lift_threshold(u, n_iter=30) == pytest.approx(sh.sheet_critical_ratio(1.0), rel=1e-6)


@pytest.mark.parametrize("seed", range(20))
def test_drag_free_limit_of_the_blob_path_matches_the_sheet_path(seed):
    # SC1 blob equations with no compression and a huge blob (drag ~ 1/a -> 0) follow the f = 1 sheet
    rng = np.random.default_rng(900 + seed)
    u, R0 = float(10 ** rng.uniform(0.05, 1)), float(10 ** rng.uniform(-0.5, 1.5))
    d0 = up.contrast_from_lift(u)
    o1, s1 = sc.evolve(R0, 0.0, sph=0.0, c=sc.C_DRAG, a0=1e9, delta0=d0)
    o2, s2 = sh.sheet_evolve(R0, 1.0, delta0=d0)
    assert o1 == o2
    assert s1.t[-1] == pytest.approx(s2.t[-1], rel=1e-5)
    assert s1.y[0][-1] == pytest.approx(s2.y[0][-1], rel=1e-5, abs=1e-9)


def test_threshold_rises_with_lift():
    for drag in (False, True):
        v = [up.lift_threshold(u, drag, n_iter=14) for u in (1.2, 2.0, 5.0)]
        assert v[0] < v[1] < v[2]
