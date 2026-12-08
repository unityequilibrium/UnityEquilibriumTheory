"""Physics checks for wave SC2 (seed size at fixed compression cutoff)."""

import sys
from math import exp
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_seed_size as ss  # noqa: E402
import uet_spherical_compression as sc  # noqa: E402

pytestmark = pytest.mark.physics
D0 = exp(6e-4)


def _run(R0, beta, a0, c, t_end):
    return solve_ivp(sc.rhs, (0.0, t_end), [1.0, 0.0, -1e-3, 0.0], args=(R0, 1.0, sc.ALPHA_K, beta, 1.0, c, a0, D0),
                     method="LSODA", rtol=1e-11, atol=1e-14, dense_output=True)


@pytest.mark.parametrize("seed", range(20))
def test_without_drag_only_beta_over_size_matters(seed):
    # Result 1: mu ~ 1 / a0, so (a0, beta) and (k a0, k beta) give the same blob when drag is off
    rng = np.random.default_rng(100 + seed)
    R0, a0, beta = float(10 ** rng.uniform(-0.5, 1.5)), float(10 ** rng.uniform(-3, -1)), float(10 ** rng.uniform(-2, 0))
    k = float(10 ** rng.uniform(-1, 1))
    s1, s2 = _run(R0, beta, a0, 0.0, 1.5), _run(R0, k * beta, k * a0, 0.0, 1.5)
    for t in rng.uniform(0.2, 1.5, 4):
        y1, y2 = s1.sol(t), s2.sol(t)
        assert y1[0] == pytest.approx(y2[0], rel=1e-6)
        assert y1[2] == pytest.approx(y2[2], rel=1e-5, abs=1e-9)
        assert y1[3] == pytest.approx(k * y2[3], rel=1e-5)


@pytest.mark.parametrize("seed", range(20))
def test_mass_met_equals_swept_volume_times_ambient_density(seed):
    # second route: integrate pi a^2 rho_amb |v| / M with a from mass conservation, trapezoid rule on a fine grid
    rng = np.random.default_rng(200 + seed)
    R0, a0, beta = float(10 ** rng.uniform(-0.3, 1.0)), float(10 ** rng.uniform(-2.5, -1)), float(10 ** rng.uniform(-2, 0))
    sol = _run(R0, beta, a0, 0.75, 1.5)
    _, p = sc.profile(1.0)
    t = np.linspace(0.0, 1.5, 60001)
    r, v, s, mu = sol.sol(t)
    rho = r ** (-p)
    d = np.exp(-0.6 * s)  # 1 + delta
    a = (a0**3 * D0 / (d * rho)) ** (1.0 / 3.0)  # blob mass (4/3) pi a^3 rho (1 + delta) is fixed
    m = 4.0 / 3.0 * np.pi * a0**3 * D0
    integral = np.trapezoid(np.pi * a**2 * rho * np.abs(v), t) / m
    assert mu[-1] == pytest.approx(integral, rel=1e-5)


def test_threshold_rises_with_seed_size_at_fixed_beta():
    # Result 2: bigger seeds meet less gas per own mass, so stay compressed longer
    vals = [sc.critical_ratio(1.0, a0=a, n_iter=12) for a in (0.01, 0.1, 0.3)]
    assert vals[0] < vals[1] < vals[2]
    assert vals[0] == pytest.approx(1.0, rel=0.1) and vals[2] == pytest.approx(4.0, rel=0.1)


def test_condensed_cloud_keeps_its_mass():
    # identity: at condensation (1 + delta = 1e4) the blob mass a^3 (1 + delta) rho_amb equals the seed mass
    st = ss.condensed_state(9.0, 1.0, a0=0.54)
    assert st is not None
    _, p = sc.profile(1.0)
    assert st["a"] ** 3 * 1e4 * st["r"] ** (-p) == pytest.approx(0.54**3 * (1.0 + sc.DELTA0), rel=1e-6)
    assert st["a"] < 0.01  # a 0.5 r0 seed ends as a cloud below 0.01 r0
