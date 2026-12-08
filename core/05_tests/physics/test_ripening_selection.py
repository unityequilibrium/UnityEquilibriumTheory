"""Physics tests for wave RP1 (03_lanes/persistence/uet_ripening_selection.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


rp = load("persistence/uet_ripening_selection.py")
RNG = np.random.default_rng(17)


def power(k, x):
    return lambda e: k * np.maximum(e, 1e-12) ** x


@pytest.mark.parametrize("e,p,q,k", [tuple(x) for x in RNG.uniform([0.3, 0.1, 0.1, 0.3], [4, 1.5, 1.5, 3], size=(20, 4))])
def test_difference_rate_for_power_laws(e, p, q, k):
    burn, up = power(k, p), power(1.3, q)
    assert rp.difference_rate(e, burn, up) == pytest.approx(-(p - q) * k * e ** (p - 1), rel=1e-6)


@pytest.mark.parametrize("p,q", [(1.0, 0.5), (0.8, 0.3), (0.5, 1.0), (0.3, 0.7)])
def test_difference_grows_or_decays_in_the_dynamics_at_that_rate(p, q):
    burn, up, e = power(1.0, p), power(1.0, q), 2.0
    d0, t = 1e-4, 0.8
    sol = rp.two_stores([e + d0, e - d0], burn, up, t)
    got = np.log((sol.y[0, -1] - sol.y[1, -1]) / (2 * d0)) / t
    assert got == pytest.approx(rp.difference_rate(e, burn, up), rel=2e-3)
    total = sol.y[0] + sol.y[1] + sol.y[2] / 50
    assert np.allclose(total, total[0], rtol=1e-8)


def test_together_or_take_all():
    last = rp.two_stores([2.5, 1.5], power(1.0, 1.0), power(1.0, 0.5), 60.0).y[:2, -1]
    assert last[0] == pytest.approx(last[1], rel=1e-3)
    last = rp.two_stores([2.05, 1.95], power(1.0, 0.5), power(1.0, 1.0), 60.0).y[:2, -1]
    assert last[1] < 1e-6 < 3.5 < last[0]
    flat = rp.two_stores([2.5, 1.5], power(1.0, 0.7), power(1.0, 0.7), 5.0).y[:2, -1]
    assert flat[0] / flat[1] == pytest.approx(2.5 / 1.5, rel=1e-3)


def test_flat_threshold_is_the_store_closure_result():
    sc = load("persistence/uet_store_closure.py")
    for e in (0.5, 2.0, 9.0):
        assert rp.threshold(e, lambda x: 0.7, lambda x: 1.4) == pytest.approx(sc.threshold(0.7, 1.4))
        assert rp.difference_rate(e, lambda x: 0.7, lambda x: 1.4) == 0.0


@pytest.mark.parametrize("seed", range(20))
def test_droplet_ledger_burn_is_the_loss_of_surface_energy(seed):
    r = np.random.default_rng(seed).uniform(0.3, 2, 50)
    pool = len(r) / r.sum()
    rdot = (pool - 1 / r) / r
    assert np.sum(r**2 * rdot) == pytest.approx(0, abs=1e-12)  # volume kept
    h = 1e-6
    loss = -(rp.surface_energy(r + h * rdot) - rp.surface_energy(r - h * rdot)) / (2 * h)
    assert rp.burn_power(r) == pytest.approx(loss, rel=1e-7)
    e = 4 * np.pi * r**3 / 3  # the same equations in the store words
    burn, up = lambda x: 4 * np.pi, lambda x: 4 * np.pi * (3 * x / (4 * np.pi)) ** (1 / 3)
    assert np.allclose(up(e) * pool - burn(e), 4 * np.pi * r**2 * rdot, rtol=1e-10)
    assert rp.difference_rate(2.0, burn, up) > 0


def test_lsw_constant_and_distribution():
    assert rp.lsw_rate_constant() == pytest.approx(4 / 9, rel=1e-9)
    r = rp.lsw_radii(20000)
    assert r.mean() == pytest.approx(1.0, rel=1e-3)  # the critical radius is the mean


@pytest.fixture(scope="module")
def run():
    return rp.ripen(rp.lsw_radii(5000), 6.0)[0]


def test_steady_ripening(run):
    t = run[:, 0] + 9 / 4  # the start has mean radius 1, age 9/4
    s = t > 3
    assert np.polyfit(t[s], run[s, 5] ** 3, 1)[0] == pytest.approx(4 / 9, rel=0.04)
    assert np.polyfit(np.log(t[s]), np.log(run[s, 1]), 1)[0] == pytest.approx(-1, abs=0.05)
    ratio = run[s, 3] / run[s, 4] / t[s]
    assert np.mean(ratio) == pytest.approx(3.0, rel=0.08)
    assert np.all(np.diff(run[:, 3]) < 0)


def test_any_start_moves_to_take_all():
    rows, r = rp.ripen(np.random.default_rng(0).uniform(0.8, 1.2, 1500), 30.0)
    assert rows[-1, 1] < 0.2 * 1500
    assert np.sum(r**3) == pytest.approx(np.sum(np.random.default_rng(0).uniform(0.8, 1.2, 1500) ** 3), rel=1e-9)
    s = rows[:, 0] > 10
    assert np.polyfit(np.log(rows[s, 0]), np.log(rows[s, 5]), 1)[0] == pytest.approx(1 / 3, abs=0.06)


def test_holes_take_all_and_ordinary_bodies_share():
    # store M, uptake proportional to bath temperature at fixed conductance: threshold is the body's own temperature
    hole = rp.difference_rate(1.0, rp.hawking_threshold, lambda m: 1.0)
    assert hole == pytest.approx(1 / (8 * np.pi), rel=1e-6)  # grows: C = -8 pi M^2
    body = rp.difference_rate(1.0, lambda m: m / 3.0, lambda m: 1.0)  # C = 3
    assert body == pytest.approx(-1 / 3, rel=1e-9)
    tb = load("persistence/uet_hole_engine.py")
    for m in (0.5, 2.0):
        assert rp.hawking_threshold(m) == pytest.approx(tb.temperature(0.0, m))
