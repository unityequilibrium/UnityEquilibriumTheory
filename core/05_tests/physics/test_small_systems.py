"""Wave SM1: the least size at which the premises of paper 1 can be said of one thing. Module: 03_lanes/persistence/uet_small_systems.py."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_small_systems as sm  # noqa: E402

pytestmark = pytest.mark.physics


def network(rng, n=4):
    k = np.exp(rng.uniform(-2.5, 2.5, (n, n)))
    np.fill_diagonal(k, 0)
    return k


def runs(rng, n0, A, S, many, tmax):
    """Stores of `many` things fed smoothly at S packets per unit time, burning packets at rate 1 with reverse e^-A: times of the end (inf if none)."""
    b = np.exp(-A)
    F, t, end = np.full(many, float(n0)), np.zeros(many), np.full(many, np.inf)
    live = np.ones(many, bool)
    while live.any():
        i = np.flatnonzero(live)
        dt = rng.exponential(1 / (1 + b), len(i))
        t[i] += dt
        F[i] += S * dt + np.where(rng.random(len(i)) < b / (1 + b), 1.0, -1.0)
        end[i[F[i] <= 0]] = t[i[F[i] <= 0]]
        live[i] = (F[i] > 0) & (t[i] < tmax)
    return end


def test_what_is_burnt_is_unsure_by_at_least_twice_its_mean():
    rng = np.random.default_rng(1)
    for _ in range(40):
        k = network(rng, int(rng.integers(3, 6)))
        p, h = sm.steady_burn(k), 1e-4
        up, down = sm.growth(k, h), sm.growth(k, -h)
        assert p > 0 and (up - down) / (2 * h) == pytest.approx(p, rel=1e-4)
        assert (up + down) / h**2 >= 2 * p * (1 - 1e-3)
        for z in np.linspace(-1.8, 1.5, 12):
            assert sm.growth(k, z) >= p * z * (1 + z) - 1e-9 * p
        assert sm.growth(k, -1.0) == pytest.approx(0, abs=1e-9 * k.sum())          # nothing gained on average of e^-B, for any size


def test_near_rest_the_least_is_reached():
    rng = np.random.default_rng(2)
    ratio = []
    for push in (1.0, 0.3, 0.1):
        k = np.zeros((3, 3))
        for i in range(3):
            k[i, (i + 1) % 3], k[(i + 1) % 3, i] = np.exp(push / 2), np.exp(-push / 2)
        h = 1e-3
        ratio.append((sm.growth(k, h) + sm.growth(k, -h)) / h**2 / (2 * sm.steady_burn(k)))
    assert ratio[0] > ratio[1] > ratio[2] > 1 and ratio[2] == pytest.approx(1, abs=2e-3)


def test_life_without_supply():
    rng = np.random.default_rng(3)
    for _ in range(25):
        n0, A, a = int(rng.integers(1, 30)), rng.uniform(0.6, 6), rng.uniform(0.2, 5)
        mean, var = sm.ending(n0, A, a)
        p, F0 = a * (1 - np.exp(-A)) * A, n0 * A
        assert mean == pytest.approx(F0 / p, rel=1e-8)                              # result 2 holds on average, at any size
        assert var / mean**2 == pytest.approx(sm.packet_spread2(n0, A), rel=1e-7)
        assert var / mean**2 > max(sm.least_spread2(F0), 1 / n0)
    assert sm.packet_spread2(1000, 0.01) == pytest.approx(sm.least_spread2(10.0), rel=1e-4)
    assert sm.packet_spread2(1, 1.7e8) == pytest.approx(1)                          # a nucleus: one packet, 10^8 kT


@pytest.mark.parametrize("rounds", [2.0, 5.0])
def test_more_rounds_on_one_store_make_the_end_less_sure(rounds):
    n0, A = 60, 1.5
    p = 1 - np.exp(-A)
    t = runs(np.random.default_rng(int(rounds)), n0, A, p * (1 - 1 / rounds), 6000, 1e9)
    assert t.mean() == pytest.approx(rounds * n0 / p, rel=0.03)
    got = t.var() / t.mean() ** 2
    assert got == pytest.approx(sm.packet_spread2(n0, A, rounds), rel=0.12)
    assert got > sm.least_spread2(n0 * A, rounds) and got > 1.5 * sm.packet_spread2(n0, A)


def test_gain_from_nothing():
    # chance of standing m packets above the start before the store ends, from the walk itself
    for A in (0.3, 1.0, 2.5):
        for m in (1, 3, 8):
            b, n0 = np.exp(-A), 80
            n = n0 + m
            M = -(1 + b) * np.eye(n - 1) + b * np.diag(np.ones(n - 2), 1) + np.diag(np.ones(n - 2), -1)
            rhs = np.zeros(n - 1)
            rhs[-1] = -b
            got = np.linalg.solve(M, rhs)[n0 - 1]
            assert got <= sm.ever_gains(m, A) * (1 + 1e-9) and got == pytest.approx(sm.ever_gains(m, A), rel=1e-6)


def test_enough_on_average_can_still_end():
    rng, solved = np.random.default_rng(5), 0
    for trial in range(30):
        n0, A, m = int(rng.integers(1, 40)), rng.uniform(0.2, 4), rng.uniform(0.02, 2)
        c = sm.ever_ends(n0, A, m)
        b = np.exp(-A)
        up = b + (1 + m) * (1 - b)
        if trial < 6 and (1 / up) ** 1500 < 1e-12:                                   # against the walk itself, solved on a long line
            M = -(1 + up) * np.eye(1500) + up * np.diag(np.ones(1499), 1) + np.diag(np.ones(1499), -1)
            rhs = np.zeros(1500)
            rhs[0] = -1
            assert np.linalg.solve(M, rhs)[n0 - 1] == pytest.approx(c, rel=1e-6)
            solved += 1
        assert np.exp(-m * n0 * A) <= c < 1
    assert solved >= 3 and sm.ever_ends(10, 1.0, 0.0) == 1                                          # just enough: it ends for sure


def test_smooth_supply_leaves_a_chance_to_end_too():
    n0, A, m = 12, 1.0, 0.15
    p = 1 - np.exp(-A)
    S = (1 + m) * p
    # theta: growth of <e^(theta (burnt - received))> is zero
    g = lambda z: (np.exp(z * A) - 1) + np.exp(-A) * (np.exp(-z * A) - 1) - z * A * S
    theta = brentq(g, 1e-6, 5)
    assert 0 < theta < m
    got = np.isfinite(runs(np.random.default_rng(6), n0, A, S, 8000, 6000.0)).mean()
    assert np.exp(-theta * (n0 + 1) * A) * 0.95 < got < np.exp(-theta * n0 * A) * 1.05
    assert got > np.exp(-m * (n0 + 1) * A)


def test_lasting_longer_than_the_store_allows():
    A = 1.0
    for c in (0.5, 1.5, 2.0, 4.0):
        for a in (0.01, 0.5, 3.0, 12.0):
            assert 0 < sm.outlast_exponent(c, a) <= sm.outlast_most(c) * (1 + 1e-6)
        assert sm.outlast_exponent(c, 0.01) == pytest.approx(sm.outlast_most(c), rel=1e-3)
    # the exponent against the walk: what is still above zero at twice the mean life, as the store grows
    last = []
    for n0 in (20, 40):
        top = 6 * n0
        b = np.exp(-A)
        M = -(1 + b) * np.eye(top) + b * np.diag(np.ones(top - 1), 1) + np.diag(np.ones(top - 1), -1)
        last.append(expm(M * 2 * n0 / (1 - b))[n0 - 1].sum())
    assert np.log(last[0] / last[1]) / (20 * A) == pytest.approx(sm.outlast_exponent(2, A), rel=0.35)
    assert np.log(last[0] / last[1]) / (20 * A) > sm.outlast_exponent(2, A)         # approached from above


def test_a_group_that_shares_is_surer_than_its_members():
    for k in (4, 25):
        one, many = sm.ending(3, 2.0), sm.ending(3 * k, 2.0, a=k)
        assert many[0] == pytest.approx(one[0], rel=1e-7)
        assert many[1] / many[0] ** 2 == pytest.approx(one[1] / one[0] ** 2 / k, rel=1e-6)


def test_a_swing_beats_the_least_spread():
    for A in (0.2, 1.0, 3.0):
        assert sm.clock_product(A, 0.5) == pytest.approx(sm.packet_spread2(7, A) * 7 * A, rel=1e-9)   # ticks by pure chance: the packets of S5
    assert sm.clock_product(1.0, 0.0) < 2 < sm.clock_product(1.0, 0.5)
