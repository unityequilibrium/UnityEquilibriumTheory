"""Physics tests for wave KS1: what stands behind knowing how the film began (uet_known_start.py)."""

from __future__ import annotations

import importlib
from math import exp, log

import numpy as np
import pytest

ks = importlib.import_module("core.03_lanes.persistence.uet_known_start")
lc = importlib.import_module("core.03_lanes.persistence.uet_layer_cost")
pytestmark = pytest.mark.physics
RNG = np.random.default_rng(20261227)
HALF = [0.5, 0.5]


def random_at_rest(n):
    """A chain that uses nothing, with random shares at rest."""
    a = RNG.uniform(0.05, 1.0, (n, n))
    return ks.at_rest_with(RNG.uniform(0.2, 1.0, n), a + a.T)


def test_the_chains_used_here_use_nothing_and_rest_where_said():
    for n in (2, 3, 4):
        w, rest = random_at_rest(n)
        assert np.allclose(w.sum(axis=1), 1.0) and w.min() > 0.0
        assert np.allclose(rest @ w, rest, atol=1e-14)
        assert abs(lc.used_per_step(w)) < 1e-14
        assert lc.best_error(ks.films(w, 3, rest)) == pytest.approx(0.5, abs=1e-14)


def test_films_are_the_same_as_in_lc1():
    w, _ = random_at_rest(3)
    start = RNG.dirichlet(np.ones(3))
    a, b = ks.films(w, 4, start), lc.films(w, 4, start)
    assert set(a) == set(b) and all(a[f] == pytest.approx(b[f], rel=1e-12) for f in b)
    assert set(ks.films(ks.swing(), 5, HALF)) == {(0, 1, 0, 1, 0, 1), (1, 0, 1, 0, 1, 0)}


def test_what_a_film_tells_is_the_store_at_the_start_less_what_the_mixture_keeps():
    for _ in range(24):
        n, steps = int(RNG.integers(2, 5)), int(RNG.integers(1, 5))
        w, rest = random_at_rest(n)
        start = RNG.dirichlet(np.ones(n))
        f, still = ks.films(w, steps, start), ks.films(w, steps, rest)
        kept = ks.lost_in_the_mixture(f, still)
        assert kept >= 0.0
        assert ks.told(f) == pytest.approx(ks.away_from(start, rest) - kept, rel=1e-10, abs=1e-13)


def test_the_store_at_the_start_is_never_less_than_the_floor():
    tight = 1.0
    for _ in range(200):
        n, steps = int(RNG.integers(2, 5)), int(RNG.integers(1, 4))
        w, rest = random_at_rest(n)
        start = RNG.dirichlet(np.full(n, RNG.choice([0.2, 1.0, 5.0])))
        f = ks.films(w, steps, start)
        err = lc.best_error(f)
        assert ks.told(f) >= ks.least_store(err) - 1e-12
        assert ks.away_from(start, rest) >= ks.least_store(err) - 1e-12
        tight = min(tight, ks.away_from(start, rest) - ks.least_store(err))
    assert tight < 0.05


def test_a_swing_reaches_the_floor_and_uses_nothing():
    for err in (0.3, 0.1, 0.01, 1e-4):
        start = [1.0 - err, err]
        f = ks.films(ks.swing(), 3, start)
        assert lc.best_error(f) == pytest.approx(err, rel=1e-12)
        assert ks.away_from(start, HALF) == pytest.approx(ks.least_store(err), rel=1e-12)
        assert ks.told(f) == pytest.approx(ks.least_store(err), rel=1e-12)
    assert ks.least_store(0.01) == pytest.approx(0.6371, abs=1e-4)
    # never wrong: one yes/no question, while a thing in a steady state would have to use up without end
    sure = ks.films(ks.swing(), 3, [1.0, 0.0])
    assert lc.best_error(sure) == 0.0 and ks.told(sure) == pytest.approx(log(2.0), rel=1e-15)
    assert ks.least_store(0.0) == pytest.approx(log(2.0)) and lc.least_sigma(0.0) == float("inf")


def test_a_known_start_needs_less_than_steady_use_seven_times_at_one_in_a_hundred_four_at_least():
    ratio = [lc.least_sigma(e) / ks.least_store(e) for e in (0.499, 0.3, 0.1, 0.01, 1e-4)]
    assert ratio[0] == pytest.approx(4.0, abs=1e-4) and np.all(np.diff(ratio) > 0.0)
    assert ratio[3] == pytest.approx(7.07, abs=0.01)


def test_a_thing_that_lies_still_tells_nothing_however_well_its_start_is_known():
    f = ks.films(np.eye(3), 4, [1.0, 0.0, 0.0])
    assert ks.away_from([1.0, 0.0, 0.0], np.full(3, 1 / 3)) == pytest.approx(log(3.0))
    assert lc.best_error(f) == 0.5 and ks.told(f) == 0.0


def test_only_the_first_and_last_picture_count_unless_something_is_used_up():
    for _ in range(20):
        w, _ = random_at_rest(3)
        start = RNG.dirichlet(np.ones(3))
        assert ks.error_from_the_ends(w, 4, start) == pytest.approx(lc.best_error(ks.films(w, 4, start)), rel=1e-10)
    w, start = lc.ring(2.0), np.full(3, 1 / 3)
    assert lc.best_error(ks.films(w, 4, start)) < ks.error_from_the_ends(w, 4, start) - 0.02


def test_a_note_adds_the_information_it_holds_to_the_store():
    for _ in range(20):
        n = int(RNG.integers(2, 5))
        w, rest = random_at_rest(n)
        start = RNG.dirichlet(np.ones(n))
        assert np.allclose(ks.noisy_note(n, 0.3).sum(axis=0), 1.0)
        # any note at all, also one that errs more to one side
        note = RNG.dirichlet(np.full(n, 0.6), size=n).T
        said = note @ start
        mean = sum(q * ks.away_from(note[m] * start / q, rest) for m, q in enumerate(said))
        assert mean == pytest.approx(ks.away_from(start, rest) + ks.held_by(note, start), rel=1e-10)
        err = ks.error_with_note(w, 3, start, note)
        # the same as guessing in each case by itself, the start being what the note leaves open
        apart = sum(q * lc.best_error(ks.films(w, 3, note[m] * start / q)) for m, q in enumerate(said))
        assert err == pytest.approx(apart, rel=1e-10)
        assert mean >= ks.least_store(err) - 1e-12


def test_a_note_about_a_thing_at_rest_tells_the_direction_at_the_floor():
    for err in (0.25, 0.05, 0.01):
        note = ks.noisy_note(2, err)
        assert lc.best_error(ks.films(ks.swing(), 3, HALF)) == 0.5
        assert ks.error_with_note(ks.swing(), 3, HALF, note) == pytest.approx(err, rel=1e-12)
        assert ks.held_by(note, HALF) == pytest.approx(ks.least_store(err), rel=1e-12)
    assert ks.held_by(ks.noisy_note(2, 0.5), HALF) == pytest.approx(0.0, abs=1e-15)


def test_a_note_does_not_say_which_end_it_is_about():
    for _ in range(20):
        n = int(RNG.integers(2, 5))
        w, rest = random_at_rest(n)
        note = ks.noisy_note(n, RNG.uniform(0.0, 0.3))
        assert ks.error_with_note(w, 3, rest, note, "either") == pytest.approx(0.5, rel=1e-12)
        assert ks.error_with_note(w, 3, rest, note) < 0.5 - 1e-4
    assert ks.error_with_note(ks.swing(), 3, HALF, np.eye(2), "either") == 0.5


def test_the_store_of_the_blank_page_becomes_the_store_of_the_knowledge():
    for err in (0.2, 0.01, 0.0):
        page = [1.0 - err, err]
        both = ks.write_note(page, HALF)
        assert ks.away_from(both, np.full((2, 2), 0.25)) == pytest.approx(ks.away_from(page, HALF), rel=1e-12)
        # neither side holds anything alone; what the page says is right but for err
        assert np.allclose(both.sum(axis=0), 0.5) and np.allclose(both.sum(axis=1), 0.5)
        assert both[0, 1] + both[1, 0] == pytest.approx(err, abs=1e-15)
        assert ks.held_by(2.0 * both, HALF) == pytest.approx(ks.least_store(err), rel=1e-12)
        # the step undoes itself
        again = np.array([[both[(m - x) % 2, x] for x in range(2)] for m in range(2)])
        assert np.allclose(again, np.outer(page, HALF), atol=1e-15)
    # a thing more often on one side: the thing is left as it was
    both = ks.write_note([0.9, 0.1], [0.7, 0.3])
    assert np.allclose(both, [[0.63, 0.03], [0.07, 0.27]])
    # a page that is not blank takes no note
    assert ks.held_by(2.0 * ks.write_note(HALF, HALF), HALF) == pytest.approx(0.0, abs=1e-15)


def test_knowledge_is_used_up_only_as_far_as_the_thing_forgets():
    both = ks.write_note([0.99, 0.01], HALF)
    whole = ks.least_store(0.01)
    for steps in (1, 2, 7):
        assert ks.left_after(both, ks.swing(), steps) == pytest.approx(whole, rel=1e-12)
    slow = ks.swing(0.95)
    left = [ks.left_after(both, slow, n) for n in range(0, 60, 5)]
    assert left[0] == pytest.approx(whole) and np.all(np.diff(left) < 0.0) and left[-1] < 1e-3
    # with the thing more often on one side, the page keeps what it holds by itself after the thing has forgotten all
    both_sides = ks.write_note([0.9, 0.1], [0.7, 0.3])
    assert ks.left_after(both_sides, slow, 400) == pytest.approx(ks.away_from(both_sides.sum(axis=1), HALF), rel=1e-9)
    # what the page no longer holds has been made as entropy: each note's thing runs down by itself
    for n in (3, 10):
        made = sum(q * lc.used_from(slow, n, both[m] / q)[0] for m, q in enumerate(both.sum(axis=1)))
        assert made == pytest.approx(whole - ks.left_after(both, slow, n), rel=1e-10)


def test_emptying_the_page_takes_the_floor_and_more_when_hurried():
    for err in (0.2, 0.01):
        over = np.array([ks.work_to_empty(err, n) - ks.least_store(err) for n in (50, 100, 200, 400, 800)])
        assert np.all(over > 0.0)
        assert np.all(np.abs(np.log2(over[:-1] / over[1:]) - 1.0) < 0.03)
    assert ks.work_to_empty(1e-9, 400000) == pytest.approx(log(2.0), abs=1e-3)


def test_a_thing_that_forgets_needs_more_and_no_start_beats_the_line():
    assert ks.least_store_forgotten(0.01) == pytest.approx(log(100.0) - 1.0, abs=1e-9)
    assert ks.least_store_forgotten(0.01) == pytest.approx(3.6052, abs=1e-4)
    for err in (0.45, 0.3, 0.1, 0.03, 0.001):
        a, s = ks.floor_line(ks.width_for(err))
        assert ks.least_store_forgotten(err) == pytest.approx(a - s * err, rel=1e-9)
        assert ks.least_store(err) < ks.least_store_forgotten(err) < lc.least_sigma(err)
    for _ in range(300):
        n = int(RNG.integers(2, 40))
        rest, p0 = RNG.dirichlet(np.ones(n)), RNG.dirichlet(np.full(n, RNG.choice([0.05, 0.3, 1.0])))
        err, store = ks.error_forgotten(p0, rest), ks.away_from(p0, rest)
        assert store >= ks.least_store_forgotten(err) - 1e-9
        a, s = ks.floor_line(RNG.uniform(0.05, 60.0))
        assert store >= a - s * err - 1e-9


def test_the_best_start_that_is_forgotten_reaches_the_line():
    gap = []
    for n in (100, 200, 400):
        err = 0.1
        low, high = ks._range(ks.width_for(err))
        edges = np.linspace(log(low), log(high), n + 1)
        ratio = np.exp(0.5 * (edges[1:] + edges[:-1]))
        rest = np.full(n, 1.0 / n)
        p0 = ratio * rest / np.sum(ratio * rest)
        gap.append(ks.away_from(p0, rest) - ks.least_store_forgotten(ks.error_forgotten(p0, rest)))
    # shares at rest even in ln(p0/rest) are the best start, up to the coarseness of the places
    assert 0.0 <= gap[-1] < 1e-3 and gap[0] > gap[1] > gap[2]


def test_a_drop_let_go_in_one_part_of_fifty():
    n = 50
    rest, drop = np.full(n, 1.0 / n), np.eye(n)[0]
    assert ks.error_forgotten(drop, rest) == pytest.approx(0.01, rel=1e-12)
    assert ks.away_from(drop, rest) == pytest.approx(log(50.0))
    # the same by a chain that mixes, seen as a film
    w = np.full((5, 5), 0.2)
    f = ks.films(w, 3, np.eye(5)[0])
    assert lc.best_error(f) == pytest.approx(ks.error_forgotten(np.eye(5)[0], np.full(5, 0.2)), rel=1e-12)
    # and the whole store is used up on the way
    used, end = lc.used_from(w, 3, [0.96, 0.01, 0.01, 0.01, 0.01])
    assert used == pytest.approx(ks.away_from([0.96, 0.01, 0.01, 0.01, 0.01], np.full(5, 0.2)), rel=1e-12)


def test_a_machine_with_a_perfect_note_has_no_direction_until_something_is_used_up():
    steady = ks.going_round()
    for drive in (0.0, 1.0, 3.0):
        w = ks.machine(drive)
        assert np.allclose(w.sum(axis=1), 1.0) and np.allclose(steady @ w, steady, atol=1e-15)
        on, back = w[ks.state(0, 0, 1), ks.state(1, 1, 1)], w[ks.state(1, 1, 1), ks.state(0, 0, 1)]
        assert on / back == pytest.approx(exp(drive), rel=1e-12)
    # at the stages after writing, the page says where the thing was when it was written
    for x in range(2):
        assert steady[ks.state(1, x, x)] == steady[ks.state(2, x, 1 - x)] == steady[ks.state(3, 0, 1 - x)] == steady[ks.state(0, 0, x)] == 0.125
    assert steady.sum() == pytest.approx(1.0)
    f = ks.films(ks.machine(0.0), 5, steady)
    assert lc.best_error(f) == pytest.approx(0.5, abs=1e-14) and ks.told(f) == pytest.approx(0.0, abs=1e-14)


def test_the_floor_of_the_steady_state_holds_for_note_and_maker_together():
    steady = ks.going_round()
    best = []
    for drive in (0.3, 1.0, 2.0, 4.0, 6.0):
        w = ks.machine(drive)
        for steps in (1, 3, 6):
            f = ks.films(w, steps, steady)
            err, used = lc.best_error(f), lc.used_from(w, steps, steady)[0]
            assert used == pytest.approx(steps * 0.8 * drive * np.tanh(drive / 2.0), rel=1e-10)
            assert lc.evidence(f) == pytest.approx(used, rel=1e-9)
            assert used >= lc.least_sigma(err) - 1e-12
            if err <= 0.01:
                best.append(used)
    assert best and min(best) > lc.least_sigma(0.01)
    # one step that always goes on reaches it
    one = lc.best_error(ks.films(ks.machine(4.0, stay=0.0), 1, steady))
    assert lc.used_from(ks.machine(4.0, stay=0.0), 1, steady)[0] == pytest.approx(lc.least_sigma(one), rel=1e-9)
    assert one == pytest.approx(1.0 / (1.0 + exp(4.0)), rel=1e-12)


def test_knowing_the_stage_gives_a_direction_with_nothing_used():
    steady, first = ks.going_round(), ks.at_the_first_stage()
    f = ks.films(ks.machine(0.0), 3, first)
    err = lc.best_error(f)
    assert err < 0.25
    store = sum(p * log(p / q) for p, q in zip(first, steady) if p > 0.0)
    assert store == pytest.approx(log(4.0)) and store >= ks.least_store(err)


def test_no_film_of_a_part_tells_more_than_the_store_of_the_whole_world_allows():
    for _ in range(20):
        w, rest = random_at_rest(4)
        start = RNG.dirichlet(np.full(4, 0.4))
        part = lc.seen_as(ks.films(w, 3, start), lambda s: s // 2)
        err = lc.best_error(part)
        assert err >= lc.best_error(ks.films(w, 3, start)) - 1e-12
        assert ks.told(part) <= ks.away_from(start, rest) + 1e-12
        assert ks.away_from(start, rest) >= ks.least_store(err) - 1e-12


def test_the_universe_could_hold_far_more_than_a_direction_needs():
    # the same number by another road: the area of a horizon of radius c/H over 4 Planck areas
    rate = 67.36e3 / 3.0856775814913673e22 * 0.6847**0.5
    planck = (lc.HBAR * lc.G / lc.C**3) ** 0.5
    assert ks.most_entropy_of_the_universe() == pytest.approx(np.pi * (lc.C / rate / planck) ** 2, rel=1e-12)
    assert 3.2e122 < ks.most_entropy_of_the_universe() < 3.4e122
