"""Physics tests for wave AG1 (03_lanes/persistence/uet_scale_free_burn.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


ag = load("persistence/uet_scale_free_burn.py")
RNG = np.random.default_rng(41)


@pytest.mark.parametrize("f0,k,m", [tuple(x) for x in RNG.uniform([0.5, 0.2, 0.3], [2, 1.5, 4], size=(20, 3))])
def test_store_solves_the_burn_law(f0, k, m):
    t = 0.5 * min(ag.end_time(f0, k, m), 5.0)
    sol = solve_ivp(lambda s, y: -k * np.abs(y) ** m, (0, t), [f0], rtol=1e-12, atol=1e-14, method="DOP853")
    assert float(ag.store(t, f0, k, m)) == pytest.approx(float(sol.y[0, -1]), rel=1e-9)


def test_life_left_grows_stays_or_ends():
    for m in (1.5, 2.5, 4.0):
        t = np.array([1e3, 1e4, 1e5])
        left = ag.life_left(ag.store(t, 1.0, 0.7, m), 0.7, m)
        err = np.abs(left / (t * (m - 1)) - 1)
        assert err[2] < 0.01 and err[2] < err[1] < err[0]
        assert ag.decay_exponent(m) == pytest.approx(-np.polyfit(np.log(t), np.log(ag.store(t, 1.0, 0.7, m)), 1)[0], rel=0.01)
    assert ag.life_left(ag.store(9.0, 1.0, 0.7, 1), 0.7, 1) == pytest.approx(1 / 0.7)
    end = ag.end_time(1.0, 0.7, 0.5)
    assert ag.store(1.001 * end, 1.0, 0.7, 0.5) == 0 < ag.store(0.99 * end, 1.0, 0.7, 0.5)


@pytest.mark.parametrize("m", [1.8, 2.5, 3.5])
def test_abundance_in_an_ensemble_has_the_same_exponent(m):
    ages = np.linspace(0, 2000, 400001)[1:]  # steady births: ages are uniform
    f = ag.store(ages, 1.0, 1.0, m)
    edges = np.geomspace(f[-1] * 1.5, 0.15, 12)
    n = np.histogram(f, edges)[0] / np.diff(np.log(edges))
    mid = np.sqrt(edges[1:] * edges[:-1])
    assert np.polyfit(np.log(mid), np.log(n), 1)[0] == pytest.approx(ag.abundance_slope(m), rel=0.02)
    assert ag.abundance_slope(m) == pytest.approx(-1 / ag.decay_exponent(m))


@pytest.mark.parametrize("s,n", [(3, 6 / 5), (5, 10 / 7), (2, 1.0)])
def test_turbulence_exponents_from_the_kept_invariant(s, n):
    te = np.geomspace(1, 1e6, 200)
    t, f, p, inv = ag.turbulence(1.0, 1.0, s, 1e6, te)
    assert np.allclose(inv, 1, rtol=1e-6)
    assert ag.decay_exponent(ag.m_turbulence(s)) == pytest.approx(n, rel=1e-12)
    assert np.polyfit(np.log(f), np.log(p), 1)[0] == pytest.approx(ag.m_turbulence(s), rel=1e-6)
    assert f[-1] / p[-1] / t[-1] == pytest.approx(1 / n, rel=1e-3)
    late = t > 1e3
    assert -np.polyfit(np.log(t[late]), np.log(f[late]), 1)[0] == pytest.approx(n, rel=1e-2)


def test_droplet_ripening_is_m_four():
    rp = load("persistence/uet_ripening_selection.py")
    r = rp.lsw_radii(4000)
    for scale in (1.0, 2.0):
        n = 1 / scale**3  # same volume in fewer, larger bodies
        f, p = n * rp.surface_energy(scale * r), n * rp.burn_power(scale * r)
        if scale == 1.0:
            f1, p1 = f, p
    m = np.log(p / p1) / np.log(f / f1)
    assert m == pytest.approx(ag.m_coarsening(3), rel=1e-9)
    assert ag.decay_exponent(ag.m_coarsening(3)) == pytest.approx(1 / 3)
    assert ag.decay_exponent(ag.m_coarsening(2)) == pytest.approx(1 / 2)


@pytest.fixture(scope="module")
def field():
    u0 = 0.1 * np.random.default_rng(0).normal(size=(128, 128))
    return ag.coarsening_2d(u0, 0.05, 2400, 1.0, False, 40)[0], ag.coarsening_2d(u0 - u0.mean(), 0.05, 2400, 1.0, True, 40)[0]


def test_field_coarsening_is_one_ledger(field):
    for rows in field:
        t, f, p = rows.T
        assert np.all(np.diff(f) < 0)
    # -dF/dt = P: checked with a short step of the field equation itself
    u0 = 0.1 * np.random.default_rng(1).normal(size=(64, 64))
    for conserved in (False, True):
        _, u = ag.coarsening_2d(u0, 0.05, 400, 1.0, conserved, 400)
        err = []
        for dt in (4e-3, 2e-3, 1e-3):
            r = ag.coarsening_2d(u, dt, 2, 1.0, conserved, 1)[0]
            err.append(abs(-(r[2, 1] - r[0, 1]) / (2 * dt) / r[1, 2] - 1))
        assert err[2] < 5e-3 and err[2] < 0.6 * err[1] < 0.4 * err[0]


def test_field_exponents_are_those_of_the_size_laws():
    def slope(seed, conserved, steps, t_min):
        u0 = 0.1 * np.random.default_rng(seed).normal(size=(256, 256))
        t, f, p = ag.coarsening_2d(u0 - u0.mean(), 0.1, steps, 1.0, conserved, 20)[0].T
        return np.polyfit(np.log(f[t > t_min]), np.log(p[t > t_min]), 1)[0]
    free = np.mean([slope(seed, False, 400, 10) for seed in (0, 1, 2)])
    kept = slope(2, True, 1200, 40)
    assert free == pytest.approx(ag.m_coarsening(2), abs=0.5)
    assert kept == pytest.approx(ag.m_coarsening(3), abs=0.6)
    assert kept > free + 0.4


@pytest.mark.parametrize("conserved", [False, True])
def test_small_wave_grows_at_the_linear_rate(conserved):
    n, q = 64, 2 * np.pi * 4 / 64
    u = 1e-5 * np.cos(q * np.arange(n))[:, None] * np.ones((1, n))
    rate = (q**2 if conserved else 1.0) * (1 - q**2)
    err = []
    for dt in (0.04, 0.02, 0.01):
        _, v = ag.coarsening_2d(u, dt, int(round(1 / dt)) - 1, 1.0, conserved, 1000)
        err.append(abs(np.log(np.abs(v[0, 0] / u[0, 0])) / rate - 1))
    assert err[2] < 0.03 and 0.3 < err[2] / err[1] < 0.7


@pytest.mark.parametrize("k", [0.3, 1.0, 2.0])
def test_exponential_case(k):
    sol = solve_ivp(lambda s, y: -k * y, (0, 1.5), [0.8], rtol=1e-12, atol=1e-14, method="DOP853")
    assert float(ag.store(1.5, 0.8, k, 1)) == pytest.approx(float(sol.y[0, -1]), rel=1e-9)
    assert ag.store(1.5, 0.8, k, 1 + 1e-7) == pytest.approx(ag.store(1.5, 0.8, k, 1), rel=1e-5)


def test_larger_m_keeps_more_in_the_end():
    for k_fast, k_slow in ((0.1, 5.0), (0.01, 1.0)):
        t = 1e9
        assert ag.store(t, 1.0, k_slow, 3.0) > ag.store(t, 1.0, k_fast, 1.6)
