"""Physics tests of wave SK1 (core/03_lanes/persistence/uet_stuck_store.py)."""

import importlib

import numpy as np
import pytest
from scipy.integrate import quad, simpson

pytestmark = pytest.mark.physics

sk = importlib.import_module("core.03_lanes.persistence.uet_stuck_store")
jam = importlib.import_module("core.03_lanes.persistence.uet_jam")
RNG = np.random.default_rng(7)


def plateau(x, flat=1e-3):
    """Steep near empty and full, almost flat between (made-up curve)."""
    return flat * x - 0.5 * np.exp(-x / 0.04) + 0.3 * np.exp((x - 1) / 0.03)


def rising(x):
    return x + 0.4 * x**3


def rising_energy(x):
    return x**2 / 2 + 0.1 * x**4


@pytest.mark.parametrize("seed", range(20))
def test_usable_store_is_capacity_minus_spread(seed):
    x = np.random.default_rng(seed).uniform(0, 1, 2 + seed % 5)
    assert sk.usable(x) == pytest.approx(sk.swing(x), abs=1e-12)
    assert sk.usable(np.full(4, x[0])) == pytest.approx(1)


@pytest.mark.parametrize("seed", range(24))
def test_spread_law_against_the_two_equations(seed):
    r = np.random.default_rng(seed)
    m1, k, slope, push, d0 = r.uniform(0.2, 0.8), r.uniform(0.1, 2), r.uniform(-0.5, 1.5), r.uniform(0, 0.1), r.uniform(0, 0.3)
    t = np.linspace(0, 1.5, 7)
    x = sk.run(lambda y: slope * y, 0.5 + d0, 0.5, m1, k, t, push=push, use=lambda s: 0.1 * np.cos(3 * s))
    assert x[0] - x[1] == pytest.approx(sk.spread(t, push, m1, k, slope, d0), abs=1e-8)


def test_heals_keeps_or_pulls_apart():
    t = np.linspace(0, 5, 6)
    got = [np.diff(sk.run(lambda y, c=c: c * y, 0.6, 0.5, 0.5, 1.0, t), axis=0)[0] * -1 for c in (0.3, 0.0, -0.3)]
    assert np.all(np.diff(got[0]) < 0) and got[1] == pytest.approx(0.1) and np.all(np.diff(got[2]) > 0)
    assert sk.heal_time(0.5, 1, 0.0) == float("inf") and sk.heal_time(0.5, 1, -0.3) < 0


def test_push_sets_a_level_not_a_growing_loss():
    m1, k, slope, push = 0.4, 1.3, 0.8, 0.05
    early, late = 1e-4, 60.0
    assert sk.spread(early, push, m1, k, slope) == pytest.approx(push * early / (m1 * (1 - m1)), rel=1e-3)
    assert sk.spread(late, push, m1, k, slope) == pytest.approx(push / (k * slope), rel=1e-9)
    assert sk.spread(3.0, push, m1, k, 0.0) == pytest.approx(3 * push / (m1 * (1 - m1)))  # flat: no end to it
    assert sk.spread(3.0, 0.0, m1, k, 0.0, d0=0.2) == pytest.approx(0.2)
    assert sk.spread(3.0, push, m1, k, 1e-9) == pytest.approx(sk.spread(3.0, push, m1, k, 0.0), rel=1e-6)


@pytest.mark.parametrize("a, b", [(0.4, 0.6), (0.1, 0.9), (0.0, 1.0), (0.0, 0.2), (0.3, 0.95)])
def test_a_swept_window_heals_by_the_levels_at_its_ends(a, b):
    """Small spread carried through ten there-and-back sweeps of the plateau curve."""
    m1, k, d0, pace, turns = 0.5, 0.2, 1e-6, 1.0, 10
    slope = sk.window_slope(plateau, a, b)
    assert slope == pytest.approx(quad(lambda y: (plateau(y + 1e-6) - plateau(y - 1e-6)) / 2e-6, a, b, limit=200)[0] / (b - a), rel=1e-5)
    x = np.array([[b + d0 / 2], [b - d0 / 2]])
    leg = np.linspace(0, (b - a) / pace, 50)
    for i in range(2 * turns):
        x = sk.run(plateau, x[0, -1], x[1, -1], m1, k, leg, use=pace if i % 2 == 0 else -pace)
    assert (x[0, -1] - x[1, -1]) / d0 == pytest.approx(float(sk.spread(2 * turns * leg[-1], 0, m1, k, slope, 1.0)), rel=5e-3, abs=2e-5)


def test_flat_middle_heals_far_slower_than_a_window_with_a_steep_end():
    mid, full, low = (sk.window_slope(plateau, *w) for w in ((0.4, 0.6), (0.0, 1.0), (0.0, 0.2)))
    assert full > 100 * mid and low > 100 * mid


@pytest.mark.parametrize("seed", range(20))
def test_energy_books_close(seed):
    r = np.random.default_rng(seed)
    m1, k, x1, x2 = r.uniform(0.2, 0.8), r.uniform(0.2, 2), r.uniform(0.5, 1), r.uniform(0, 0.5)
    t = np.linspace(0, 1, 2001)
    x = sk.run(rising, x1, x2, m1, k, t)
    w = sk.uneven_energy(rising_energy, x[0], x[1], m1)
    heat = simpson(k * (rising(x[0]) - rising(x[1])) ** 2, x=t)
    assert m1 * x[0] + (1 - m1) * x[1] == pytest.approx(m1 * x1 + (1 - m1) * x2)  # no store is lost by levelling
    assert w[0] - w[-1] == pytest.approx(heat, rel=1e-5) and np.all(w >= 0) and np.all(np.diff(w) < 0)


def test_cost_of_being_uneven():
    m1, X = 0.3, 0.5
    for D in (1e-2, 1e-3):
        w = sk.uneven_energy(rising_energy, X + 0.7 * D, X - 0.3 * D, m1)
        assert w == pytest.approx(m1 * (1 - m1) * (1 + 1.2 * X**2) * D**2 / 2, rel=2 * D)
    assert sk.uneven_energy(lambda y: 3.4 * y, 0.9, 0.1, m1) == pytest.approx(0, abs=1e-12)  # flat level: free


@pytest.mark.parametrize("seed", range(20))
def test_used_store_depends_on_pace(seed):
    r = np.random.default_rng(seed)
    m1, k, slope, pace = r.uniform(0.2, 0.8), r.uniform(0.1, 1), r.uniform(0.2, 2), r.uniform(0.2, 3)
    x2 = r.uniform(0.1, 0.4)
    x1 = x2 + r.uniform(0.1, 0.5)
    X, D = m1 * x1 + (1 - m1) * x2, x1 - x2
    tau = sk.heal_time(m1, k, slope)
    R = sk.used_store(X, D, m1, pace, tau)
    assert R == pytest.approx(sk.used_store_by_running(lambda y: slope * y, x1, x2, m1, k, pace), abs=1e-7)
    assert x2 < R < X and sk.used_store(X, D, m1, 2 * pace, tau) < R


def test_used_store_limits():
    m1, x1, x2 = 0.5, 0.8, 0.4
    assert sk.used_store(0.6, 0.4, m1, 1e6, 1.0) == pytest.approx(x2, abs=1e-6)
    assert sk.used_store(0.6, 0.4, m1, 1e-3, 1.0) == pytest.approx(0.6, abs=1e-9)
    assert sk.used_store(0.6, 0.0, m1, 1.0, 1.0) == pytest.approx(0.6)
    assert sk.used_store(0.4, 0.8, m1, 1.0, 1.0) == 0.0  # the poorer part is empty from the start
    flat = sk.used_store_by_running(lambda y: 3.4 + 0 * y, x1, x2, m1, 50.0, 0.01)  # wide path, slow use, flat level
    assert flat == pytest.approx(x2, abs=1e-6)


@pytest.mark.parametrize("seed", range(20))
def test_open_path_without_push_is_the_jam_of_jm1(seed):
    r = np.random.default_rng(seed)
    k, x1, flat = r.uniform(0.1, 2), r.uniform(0.3, 0.9), r.uniform(0, 1)
    mu = lambda y: 2.0 + flat * y  # noqa: E731
    top = sk.carries_at_most(mu, k, x1)
    assert top == pytest.approx(k * flat * x1)  # only the difference counts, not the height of the level
    need = r.uniform(0, 1.5) * k
    fill = sk.resting_fill(mu, k, x1, need)
    K = np.array([[0, top], [0, 0]])
    short = jam.shortfall([5.0, 0.0], [1.0, need], K, [1])  # part 1 rich, part 2 lives on the path
    assert (fill is None) == (short > 0)
    if fill is not None:
        assert k * (mu(x1) - mu(fill)) == pytest.approx(need, abs=1e-10) and 0 <= fill <= x1


@pytest.mark.parametrize("seed", range(30))
def test_a_loss_that_falls_was_partly_stuck(seed):
    r = np.random.default_rng(seed)
    broken, stuck = np.cumsum(r.exponential(0.3, 40)), np.abs(np.cumsum(r.normal(0, 1, 40)))
    bound = sk.stuck_at_least(broken + stuck)
    assert np.all(bound <= stuck + 1e-12) and np.all(bound >= 0)
    assert sk.stuck_at_least(broken) == pytest.approx(0 * broken)
    assert sk.stuck_at_least([0, 5, 9, 6, 7]) == pytest.approx([0, 0, 3, 0, 0])
