"""Physics tests of wave TI1: the premises for parts that are tied tightly."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_ties_counted as tc  # noqa: E402

pytestmark = pytest.mark.physics


def pair(rng, strong, na=3, nb=4):
    ua, ub, v = rng.normal(size=na), rng.normal(size=nb), strong * rng.normal(size=(na, nb))
    p = rng.dirichlet(np.ones(na * nb)).reshape(na, nb)
    return ua, ub, v, p, tc.together(ua, ub, v), rng.uniform(0.3, 3)


def test_split_into_parts_and_tie():
    rng = np.random.default_rng(1)
    for k in range(30):
        ua, ub, v, p, e, T = pair(rng, 10.0 ** rng.uniform(-2, 1.5))
        parts = tc.usable(p.sum(1), ua, T) + tc.usable(p.sum(0), ub, T)
        assert tc.usable(p, e, T) == pytest.approx(parts + tc.tie(p, v, T), rel=1e-10, abs=1e-10)
        # E - T S less its value at rest is the store measured from rest
        q = tc.rest(e, T)
        assert tc.usable(p, e, T) - tc.usable(q, e, T) == pytest.approx(tc.above(p, q, T), rel=1e-9)
        assert tc.usable(q, e, T) == pytest.approx(-T * np.log(np.exp(-e / T).sum()), rel=1e-9)


def test_whole_only_falls_however_strong_the_tie():
    rng = np.random.default_rng(2)
    for strong in (0.0, 0.1, 1.0, 5.0):
        for _ in range(6):
            ua, ub, v, p, e, T = pair(rng, strong)
            r = tc.flow(e, T, rng.uniform(0.2, 2, 2))
            q = tc.rest(e, T)
            assert np.abs(r @ q.ravel()).max() < 1e-12  # the tied rest state stays
            h = 1e-5
            for t in (0.05, 0.4, 2.0):
                now = tc.later(p, r, t)
                slope = (tc.usable(tc.later(p, r, t + h), e, T) - tc.usable(tc.later(p, r, t - h), e, T)) / (2 * h)
                burn = tc.used(now, e, T, r)
                assert burn >= 0
                assert -slope == pytest.approx(burn, rel=1e-5, abs=1e-8)
            assert tc.used(q, e, T, r) == pytest.approx(0, abs=1e-12)


def field_pair(tie=1.5):
    """A has no energy of its own; B is drawn one way by its own; the tie wants both alike. Both start mixed."""
    ua, ub = np.zeros(2), np.array([1.5, -1.5])
    v = -tie * np.array([[1.0, -1.0], [-1.0, 1.0]])
    return ua, ub, v, tc.together(ua, ub, v), np.full((2, 2), 0.25)


def test_a_part_gains_from_the_tie_and_is_held_for_nothing():
    T = 1.0
    ua, ub, v, e, p = field_pair()
    r = tc.flow(e, T, (1.0, 1.0))
    own = lambda q: tc.usable(q.sum(1), ua, T)
    assert own(tc.later(p, r, 40.0)) - own(p) == pytest.approx(0.3898, abs=1e-4)
    for t in np.linspace(0, 6, 25):
        a, b = tc.later(p, r, t), tc.later(p, r, t + 0.25)
        assert own(b) > own(a)  # though nothing comes in from outside
        gain = own(b) - own(a) + tc.usable(b.sum(0), ub, T) - tc.usable(a.sum(0), ub, T)
        assert gain <= tc.tie(a, v, T) - tc.tie(b, v, T) + 1e-12
    q = tc.rest(e, T)
    assert tc.above(q.sum(1), tc.rest(ua, T), T) == pytest.approx(0.3898, abs=1e-4)
    assert tc.used(q, e, T, r) == pytest.approx(0, abs=1e-12)
    # without the tie A stays where it is
    e0 = tc.together(ua, ub, 0 * v)
    assert own(tc.later(p, tc.flow(e0, T, (1.0, 1.0)), 5.0)) == pytest.approx(own(p), abs=1e-12)
    # up to down of B at rest without A's pull: exp(-3), a check on the odds
    assert tc.rest(ub, T)[0] / tc.rest(ub, T)[1] == pytest.approx(np.exp(-3), rel=1e-12)


def test_part_never_shows_more_than_the_whole():
    rng = np.random.default_rng(3)
    for _ in range(40):
        ua, ub, v, p, e, T = pair(rng, 3.0)
        q = tc.rest(e, T)
        whole = tc.above(p, q, T)
        assert max(tc.above(p.sum(1), q.sum(1), T), tc.above(p.sum(0), q.sum(0), T)) <= whole + 1e-12


def test_counting_the_same_energy_again():
    """count_again against full tables, then its two ends; and an untied rest gives too little, by T I."""
    for n in (2, 3, 6):
        for slip in (0.02, 0.2, 0.5):
            q = np.zeros((2,) * n)
            for i in np.ndindex(q.shape):
                up = sum(i)
                q[i] = 0.5 * ((1 - slip) ** (n - up) * slip**up + slip ** (n - up) * (1 - slip) ** up)
            assert q.sum() == pytest.approx(1)
            p = np.zeros_like(q)
            p[(0,) * n] = 1
            parts = sum(tc.above(np.moveaxis(p, k, 0).reshape(2, -1).sum(1), np.moveaxis(q, k, 0).reshape(2, -1).sum(1), 1.0) for k in range(n))
            assert tc.count_again(n, slip) == pytest.approx(parts / tc.above(p, q, 1.0), rel=1e-12)
            assert 1 - 1e-12 <= tc.count_again(n, slip) <= n
    assert tc.count_again(10, 1e-9) == pytest.approx(10, rel=1e-6)
    assert tc.count_again(10, 0.5) == pytest.approx(1, rel=1e-12)
    rng = np.random.default_rng(4)
    ua, ub, v, p, e, T = pair(rng, 0.0)
    qa, qb = tc.rest(ua, T), tc.rest(ub, T)
    short = tc.above(p, np.outer(qa, qb), T) - tc.above(p.sum(1), qa, T) - tc.above(p.sum(0), qb, T)
    assert short == pytest.approx(tc.tie(p, v, T), rel=1e-10)
    assert short > 0


def test_when_parts_add():
    for n in (2, 3, 5):  # bonds counted one by one, edges of the cube joined round so that each cell has three
        inside = sum(1 for _ in np.ndindex(n, n, n) for _ in range(3))
        assert tc.share_short(n) == pytest.approx(n * n / (2 * inside))
    # gravity: join the balls' pull from shells, own energy by adding shells
    r = np.linspace(0, 1, 20001)
    m = r**3
    own = np.trapezoid(m / np.where(r > 0, r, 1) * 3 * r**2, r)
    for d in (2.0, 10.0, 84.0):
        assert tc.share_gravity(d) == pytest.approx((1 / d) / (2 * own), rel=1e-6)
    assert tc.share_gravity(2) == pytest.approx(5 / 12)
    assert tc.share_gravity(83) > 0.01 > tc.share_gravity(84)
    assert tc.joined_holes(1, 1) == (4, 2)


def test_no_single_q():
    """Same F_A and F_B, ties of opposite sign; and for holes the q asked for changes with the masses."""
    T = 1.0
    v = -np.array([[1.0, -1.0], [-1.0, 1.0]])
    alike, unlike = np.array([[1.0, 0], [0, 0]]), np.array([[0, 1.0], [0, 0]])
    u = np.zeros(2)
    for p in (alike, unlike):
        assert tc.usable(p.sum(1), u, T) == tc.usable(p.sum(0), u, T) == 0
    assert tc.tie(alike, v, T) == -tc.tie(unlike, v, T) == -1
    asked = []
    for a, b in ((1, 1), (1, 3), (5, 2)):
        joined, apart = tc.joined_holes(a, b)
        assert joined - apart == pytest.approx(2 * np.sqrt(a**2 * b**2))
        asked.append((joined - apart) / (a**2 * b**2))
    assert max(asked) / min(asked) > 5
