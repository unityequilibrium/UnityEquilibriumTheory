"""Physics tests for wave SR1 (core/03_lanes/persistence/uet_store_rounds.py): lives counted in rounds of the own store."""

import importlib
from math import inf, log, sin

import numpy as np
import pytest

sr = importlib.import_module("core.03_lanes.persistence.uet_store_rounds")
vl = importlib.import_module("core.03_lanes.persistence.uet_seen_and_lasting")

pytestmark = pytest.mark.physics


def test_the_account_of_a_life_closes_for_any_burn_and_intake():
    rng = np.random.default_rng(1)
    causes = set()
    for _ in range(60):
        F0, p, q, m = rng.uniform(0.5, 3), rng.uniform(0.2, 3), rng.uniform(0, 1.0), rng.uniform(0, 1)
        burn = lambda F, t: p * (F / F0) ** m * (1 + 0.5 * sin(3 * t))
        intake = lambda F, t: q * p * (F / F0) ** m
        t, burnt, taken, end, why = sr.live(F0, burn, intake, rng.uniform(0, 0.5), rng.uniform(0, 0.3), rng, 1e-3, 40.0)
        causes.add(why)
        assert burnt / F0 == pytest.approx(1 - end / F0 + taken / F0, rel=1e-9)
    assert {"empty", "hit"} <= causes


def test_one_store_gives_one_round_at_every_pace():
    rng = np.random.default_rng(2)
    for p in (0.1, 1.0, 30.0):
        t, burnt, _, end, why = sr.live(2.0, lambda F, t: p, lambda F, t: 0.0, 0.0, 0.0, rng, 1e-3 / p, inf)
        assert why == "empty" and burnt / 2.0 == pytest.approx(1.0, rel=1e-9) and t == pytest.approx(2.0 / p, rel=1e-9)


@pytest.mark.parametrize("u", [0.05, 0.5, 5.0])
def test_fed_lives_drawn_one_by_one_match_the_law(u):
    rng = np.random.default_rng(int(100 * u))
    h0, a, F0 = 0.05, 0.1, 2.0
    T = sr.life(u, h0, a)
    lives = [sr.live(F0, lambda F, t: u * F0, lambda F, t: u * F0, h0, a, rng, T / 100, inf) for _ in range(2500)]
    t, burnt = np.array([x[0] for x in lives]), np.array([x[1] for x in lives])
    assert t.mean() == pytest.approx(T, rel=0.07)
    assert burnt.mean() / F0 == pytest.approx(sr.rounds(u, h0, a), rel=0.07)
    assert sr.rounds(u, h0, a) < 1 / a


def test_same_law_as_the_registered_mean_life():
    rng = np.random.default_rng(3)
    for _ in range(30):
        u, h0, a, F = rng.uniform(0.1, 5, 4)
        assert sr.life(u, h0, a) == pytest.approx(vl.mean_life(F, u * F, u * F, h0 + a * u), rel=1e-12)


def test_answer_to_pace_is_the_share_of_wear():
    rng = np.random.default_rng(4)
    for _ in range(40):
        u, h0, a = 10 ** rng.uniform(-2, 2), rng.uniform(0.01, 1), rng.uniform(0.01, 1)
        k = 1e-5
        slope = -log(sr.life(u * (1 + k), h0, a) / sr.life(u * (1 - k), h0, a)) / log((1 + k) / (1 - k))
        assert slope == pytest.approx(sr.wear_share(u, h0, a), abs=1e-8)
    # the share itself, by drawing the two dangers separately
    u, h0, a = 0.8, 0.3, 0.5
    out, wear = rng.exponential(1 / h0, 200000), rng.exponential(1 / (a * u), 200000)
    assert (wear < out).mean() == pytest.approx(sr.wear_share(u, h0, a), abs=0.005)


def test_limits_slow_outside_fast_own_rounds():
    h0, a = 0.2, 0.01
    assert sr.life(1e-6, h0, a) == pytest.approx(1 / h0, rel=1e-6)
    assert sr.rounds(1e8, h0, a) == pytest.approx(1 / a, rel=1e-6)
    assert sr.life(1e8, h0, a) / sr.life(1e9, h0, a) == pytest.approx(10, rel=1e-5)


def test_clock_and_use_damage_that_adds_up_gives_the_same_life():
    """Death when all damage adds to one (the battery and Miner form), uneven pace with the same mean."""
    for u, h0, a in ((0.5, 0.05, 0.1), (3.0, 0.01, 0.02)):
        T = sr.life(u, h0, a)
        assert sr.damage_history(lambda t: u, a, 0.0, h0, T / 777, 10 * T) == pytest.approx(T, rel=1e-9)
        wobble = sr.damage_history(lambda t: u * (1 + sin(400 * t / T)), a, 0.0, h0, T / 20000, 10 * T)
        assert wobble == pytest.approx(T, rel=0.01)


def test_repair_gives_a_pace_below_which_wear_never_kills():
    a, r = 0.02, 0.1
    limit = sr.pace_without_wear(a, r)
    assert limit == pytest.approx(5.0)
    assert sr.life_with_repair(limit, a, r) == inf and sr.damage_history(lambda t: 0.99 * limit, a, r, 0.0, 0.01, 2000) == inf
    for u in (1.05 * limit, 2 * limit, 50 * limit):
        T = 1 / (a * u - r)
        assert sr.damage_history(lambda t: u, a, r, 0.0, T / 333, 10 * T) == pytest.approx(T, rel=1e-9) == sr.life_with_repair(u, a, r)
    assert 1e6 * sr.life_with_repair(1e6, a, r) == pytest.approx(1 / a, rel=1e-4)
    assert sr.pace_without_wear(0.0, 0.0) == inf  # a flame: nothing carries damage


def test_rest_cannot_be_banked():
    """Repair mends what is there; a long rest before the work gives no credit, a rest after some damage does."""
    a, r, u = 0.02, 0.1, 20.0
    T = sr.life_with_repair(u, a, r)
    rest_first = sr.damage_history(lambda t: 0.0 if t < 50 else u, a, r, 0.0, 1e-3, 200)
    assert rest_first == pytest.approx(50 + T, abs=2e-3)
    pause = lambda t: 0.0 if T / 2 <= t < T / 2 + 1 else u  # half the damage, then one unit of rest mends r of it
    assert sr.damage_history(pause, a, r, 0.0, 1e-3, 200) == pytest.approx(T + 1 + r * 1 * T, abs=3e-3)


def test_batteries_in_a_published_simulation_lie_between_the_two_limits():
    """Movahedi et al. 2024 (2408.02139), Table 5: the same cell type used little and used more, days and rounds of its own capacity to end
    of life. Their model has the damage mechanisms of real cells, not this law. More use must cost days (T falls) and still give more rounds,
    that is a wear share between 0 and 1. Two points per cell cannot test the form any further."""
    table = {"NMC111": (371, 390.3, 221, 453.5), "NMC622-25C": (812, 854.2, 584, 1198.3), "NMC622-45C": (380, 399.7, 349, 716.1)}
    shares = []
    for days1, n1, days2, n2 in table.values():
        u1, u2 = n1 / days1, n2 / days2
        a = (1 / days2 - 1 / days1) / (u2 - u1)
        h0 = 1 / days1 - a * u1
        assert a > 0 and h0 > 0 and u2 > u1
        assert sr.rounds(u2, h0, a) == pytest.approx(n2, rel=1e-9)
        shares.append(sr.wear_share(u1, h0, a))
    assert shares == pytest.approx([0.71, 0.41, 0.09], abs=0.01)
