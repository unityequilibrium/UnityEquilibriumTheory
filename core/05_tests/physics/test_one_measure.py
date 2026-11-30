"""Physics tests for wave EQ1 (03_lanes/persistence/uet_one_measure.py)."""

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


em = load("persistence/uet_one_measure.py")


def system(seed):
    r = np.random.default_rng(seed)
    k = r.integers(1, 5)
    a, tau, f = r.uniform(0.5, 2, k), r.uniform(0.5, 2, k), r.uniform(0.3, 2, k)
    o = np.argsort(1 / (a * tau))
    a, tau, f = a[o], tau[o], f[o]
    delta = r.uniform(0.05, 0.3)
    supply = r.uniform(2, 5) * delta / (a[0] * tau[0]) + 1.0
    return a, tau, f, supply, delta, np.exp(r.normal(size=k + 1))


@pytest.mark.parametrize("seed", range(20))
def test_rate_of_the_distance(seed):
    a, tau, f, supply, delta, y = system(seed)
    v, step = em.rates(y, a, tau, f, supply, delta), 1e-6
    num = (em.distance(y + step * v, a, tau, f, supply, delta) - em.distance(y - step * v, a, tau, f, supply, delta)) / (2 * step)
    assert em.distance_rate(y, a, tau, f, supply, delta) == pytest.approx(num, rel=1e-6, abs=1e-8)
    assert num < 0
    assert em.distance(y, a, tau, f, supply, delta) > 0


@pytest.mark.parametrize("seed", range(6))
def test_distance_falls_to_zero_along_trajectories(seed):
    a, tau, f, supply, delta, y = system(seed)
    t, ys = em.trajectory(y, a, tau, f, supply, delta, 400.0)
    d = np.array([em.distance(q, a, tau, f, supply, delta) for q in ys])
    assert np.all(np.diff(d) <= 1e-9 * d[0] + 1e-9) and d[-1] < 2e-2 * d[0]
    r1, n1 = em.balance(a, tau, f, supply, delta)
    assert np.allclose(em.rates(np.concatenate([[r1, n1], np.zeros(len(a) - 1)]), a, tau, f, supply, delta), 0, atol=1e-12)


def test_h_is_relative_entropy_with_the_balance_first():
    r = np.random.default_rng(1)
    p, q = r.dirichlet(np.ones(6)), r.dirichlet(np.ones(6))
    assert np.sum(em.h(p, q)) == pytest.approx(em.relative_entropy(q, p), rel=1e-10)


def test_layer2_distance_has_the_state_first_and_falls():
    r = np.random.default_rng(2)
    e = r.uniform(0, 2, 5)
    eq = np.exp(-e) / np.exp(-e).sum()
    s = r.uniform(0.1, 1, (5, 5))
    s = s + s.T
    g = s / eq[None, :]  # rate j -> i is s_ij / eq_j: detailed balance
    np.fill_diagonal(g, 0)
    g -= np.diag(g.sum(0))
    p0 = r.dirichlet(np.ones(5))
    _, ps = em.relax(p0, g, 1.0)
    d = np.array([em.relative_entropy(p, eq) for p in ps])
    free = np.array([np.sum(p * e) + np.sum(p * np.log(p)) for p in ps]) + np.log(np.exp(-e).sum())
    assert np.allclose(d, free, atol=1e-10) and np.all(np.diff(d) < 1e-10)
    # entropy production equals the fall of D: in layer 2 distance and burn are one account
    p = ps[5]
    j = s / eq[None, :] * p[None, :]
    sigma = 0.5 * np.sum((j - j.T) * np.log(j / j.T))
    step = 1e-6
    num = -(em.relative_entropy(p + step * g @ p, eq) - em.relative_entropy(p - step * g @ p, eq)) / (2 * step)
    assert sigma == pytest.approx(num, rel=1e-5)


def test_the_layer2_order_is_not_monotone_in_layer3():
    rng, rise = np.random.default_rng(0), 0.0
    a = tau = f = np.array([1.0])
    for _ in range(60):
        y0 = np.exp(rng.normal(size=2) * 1.5)
        _, ys = em.trajectory(y0, a, tau, f, 2.0, 0.1, 20.0)
        d = np.array([em.reversed_distance(q, a, tau, f, 2.0, 0.1) for q in ys])
        v = np.array([em.distance(q, a, tau, f, 2.0, 0.1) for q in ys])
        rise = max(rise, np.max(np.diff(d)))
        assert np.all(np.diff(v) < 1e-8)
    assert rise > 0.1


@pytest.mark.parametrize("seed", range(5))
def test_both_orders_agree_near_balance(seed):
    a, tau, f, supply, delta, _ = system(seed)
    a, tau, f = a[:1], tau[:1], f[:1]
    r1, n1 = em.balance(a, tau, f, supply, delta)
    err = []
    for eps in (0.04, 0.02, 0.01):
        y = np.array([r1 * (1 + eps), n1 * (1 - eps)])
        args = (y, a, tau, f, supply, delta)
        err.append(abs(em.distance(*args) / em.reversed_distance(*args) - 1))
        assert em.distance(*args) == pytest.approx(0.5 * eps**2 * (r1 + f[0] * n1), rel=1.5 * eps)
    assert err[2] < 0.01


@pytest.mark.parametrize("seed", range(20))
def test_upkeep_is_the_whole_supply_at_zero_distance(seed):
    a, tau, f, supply, delta, _ = system(seed)
    r1, n1 = em.balance(a, tau, f, supply, delta)
    y = np.concatenate([[r1, n1], np.zeros(len(a) - 1)])
    assert em.distance(y, a, tau, f, supply, delta) == pytest.approx(0, abs=1e-12)
    assert em.upkeep(a, tau, f, supply, delta) == pytest.approx(supply, rel=1e-12)
    assert em.upkeep(a, tau, f, 3 * supply, delta) == pytest.approx(3 * supply, rel=1e-12)


def test_wrong_winner_is_refused():
    with pytest.raises(ValueError):
        em.balance(np.array([1.0, 2.0]), np.array([1.0, 1.0]), np.ones(2), 5.0, 0.1)
