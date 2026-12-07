"""Physics tests for wave SC1 (core/03_lanes/persistence/uet_spherical_compression.py)."""

from __future__ import annotations

import sys
from math import exp, log
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_precipitation_threshold as pt  # noqa: E402
import uet_spherical_compression as sc  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(1207)


def _measured_rate(R0, sph, q=1.0):
    """Late-time log slope of |delta| for a tiny blob without drag or cutoff, from the full equations."""
    rate = sc.linear_rate(R0, q, sc.ALPHA_K, sph)
    t1, t2 = 12.0 / rate, 16.0 / rate
    sol = sc.solve_ivp(sc.rhs, (0.0, t2), [1.0, 0.0, -1e-14, 0.0], args=(R0, q, sc.ALPHA_K, 0.0, sph, 0.0, 1e-3, 1.0),
                       method="LSODA", rtol=1e-11, atol=1e-30, dense_output=True)
    s1, s2 = abs(sol.sol(t1)[2]), abs(sol.sol(t2)[2])
    return log(s2 / s1) / (t2 - t1), rate


@pytest.mark.parametrize("R0,q", [(float(10 ** RNG.uniform(-0.5, 2)), float(RNG.choice([1.0, 0.5]))) for _ in range(20)])
def test_linear_growth_with_compression_matches_eq24(R0, q):
    measured, rate = _measured_rate(R0, 1.0, q)
    assert measured == pytest.approx(rate, rel=1e-3)


@pytest.mark.parametrize("R0", [float(10 ** x) for x in RNG.uniform(-1.5, -0.6, 5)])
def test_plane_parallel_limit_is_pt1(R0):
    # without compression the general path gives PT1's local roots (overdamped for R < 0.39, so a real rate)
    measured, rate = _measured_rate(R0, 0.0)
    assert rate == pytest.approx(max(pt.linear_roots(R0).real), rel=1e-12)
    assert measured == pytest.approx(rate, rel=1e-3)


@pytest.mark.parametrize("seed", range(20))
def test_compression_alone_keeps_density_times_r_squared(seed):
    rng = np.random.default_rng(seed)
    d0 = 1.0 + float(rng.uniform(0.05, 1.0))
    s0 = -(5.0 / 3.0) * log(d0)
    # no cooling (huge R0), no stratification (alpha_K -> 0), no drag, no cutoff: (1 + delta) r^2 is constant
    sol = sc.solve_ivp(sc.rhs, (0.0, 0.6), [1.0, 0.0, s0, 0.0], args=(1e15, 1.0, 1e-12, 0.0, 1.0, 0.0, 1e-3, d0),
                       method="LSODA", rtol=1e-12, atol=1e-14, dense_output=True)
    for t in rng.uniform(0.05, 0.6, 5):
        r, _, s, _ = sol.sol(t)
        assert exp(-0.6 * s) * r**2 == pytest.approx(d0, rel=1e-8)


def test_compression_alone_has_no_threshold_in_cluster_cores():
    for a_k in np.linspace(0.5, 3.3, 20):
        assert sc.n2_eff(1.0, 1.0, a_k) < 0.0
    assert sc.n2_eff(1.0, 1.0, 10.0 / 3.0 + 1e-9) > 0.0
