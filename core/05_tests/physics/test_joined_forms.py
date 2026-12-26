"""Physics tests for wave FB4: forms that join (uet_joined_forms.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

jf = importlib.import_module("core.03_lanes.persistence.uet_joined_forms")
wf = importlib.import_module("core.03_lanes.persistence.uet_which_form_stays")
pytestmark = pytest.mark.physics
RNG = np.random.default_rng(20261230)
ONE = (1.0, 0.3, 0.6, 1.0)
SHARE, HOLD = 0.2, 0.01


def test_one_joined_is_the_single_form_and_unshared_groups_are_copies():
    assert jf.joined(1, *ONE, SHARE, HOLD) == ONE
    # nothing shared, nothing spent on holding: n joined catch and burn as n single ones of the same size
    g, b, p, k = jf.joined(4, *ONE, 1.0, 0.0)
    f, d = 0.7, 1.3
    assert g * d * 4 * f / (1 + 4 * f / k) - p - b * 4 * f == pytest.approx(4 * (d * f / (1 + f) - 0.6 - 0.3 * f))
    assert jf.needs(4, *ONE, 1.0, 0.0) == pytest.approx(jf.needs(1, *ONE, 1.0, 0.0))


def test_joining_pays_only_when_something_is_shared_and_holding_is_cheap():
    for _ in range(20):
        g, b, p, k = RNG.uniform(0.3, 3.0, 4)
        for n in (2, 5, 30):
            assert not jf.pays(n, g, b, p, k, 1.0, 0.1)
            assert jf.pays(n, g, b, p, k, 0.5, 0.0)
            assert not jf.pays(n, g, b, p, k, 0.5, 100.0)
    assert jf.pays(10, *ONE, SHARE, HOLD) and not jf.pays(3000, *ONE, SHARE, HOLD)


def test_the_best_size_is_where_saving_meets_holding():
    sizes = []
    for hold in (0.1, 0.03, 0.01, 0.003):
        n = jf.best_size(*ONE, SHARE, hold)
        save, add = jf.saves_and_adds(n, *ONE[1:], SHARE, hold)
        assert 1.0 < n < 1e4 and save == pytest.approx(add, rel=1e-4)
        assert jf.needs(n, *ONE, SHARE, hold) < min(jf.needs(0.9 * n, *ONE, SHARE, hold), jf.needs(1.1 * n, *ONE, SHARE, hold))
        sizes.append(n)
    assert np.all(np.diff(sizes) > 0.0)


def test_least_difference_of_a_group_from_its_own_balance():
    for n in (2, 6, 20):
        g, b, p, k = jf.joined(n, *ONE, SHARE, HOLD)
        f = np.geomspace(1e-4, 1e5, 300001)
        assert ((ONE[2] * n**SHARE + (ONE[1] + HOLD * (n - 1)) * f) * (1 + f / (n * ONE[3])) / (g * f)).min() == pytest.approx(jf.needs(n, *ONE, SHARE, HOLD), rel=1e-6)


def test_members_at_rest_are_push_enough_and_the_group_shuts_the_door():
    n, supply, leak = 6, 9.0, 1.0
    group = jf.joined(n, *ONE, SHARE, HOLD)
    # n single ones live side by side on this supply
    _, y = wf.together([ONE] * n, supply, leak, [4.0] * n, 3.0, 400.0)
    held, alone = y[0, -1], y[1:, -1]
    assert np.all(alone > 0.1) and held > jf.needs(1, *ONE, SHARE, HOLD)
    assert held == pytest.approx(jf.held_at([ONE] * n, supply, leak), rel=1e-4)
    # put together, they are more than the least size of the group, and it grows
    assert jf.grow_at_once(n, alone[0], *ONE[1:3], SHARE, HOLD) and alone.sum() > wf.push_to_enter(group, held)
    _, y = wf.together([group], supply, leak, [alone.sum()], held, 400.0)
    lower, size = y[0, -1], y[1, -1]
    assert size > alone.sum() and lower == pytest.approx(jf.held_at([group], supply, leak), rel=1e-4)
    # it holds the difference below what a single one needs; one that leaves dies, though it lived alone before
    assert lower < jf.needs(1, *ONE, SHARE, HOLD) and wf.push_to_enter(ONE, lower) is None
    _, y = wf.together([group, ONE], supply, leak, [size - alone[0], alone[0]], lower, 400.0)
    assert y[2, -1] == 0.0 and y[1, -1] == pytest.approx(size, rel=1e-4)


def test_members_put_together_grow_only_if_they_save_more_than_they_add():
    seen = set()
    for _ in range(60):
        g, b, p, k = RNG.uniform(0.3, 3.0, 4)
        n, share, hold = int(RNG.integers(2, 12)), RNG.uniform(0.0, 1.0), 10 ** RNG.uniform(-3, 1)
        d = RNG.uniform(1.05, 3.0) * jf.needs(1, g, b, p, k, share, hold)
        f = wf.sizes_at(d, g, b, p, k)[1]
        G, B, P, K = jf.joined(n, g, b, p, k, share, hold)
        rate = G * d * n * f / (1 + n * f / K) - P - B * n * f
        ok = jf.grow_at_once(n, f, b, p, share, hold)
        assert (rate > 0.0) == ok
        seen.add(ok)
    assert seen == {True, False}


def test_the_door_is_shut_only_in_a_window_of_short_supply():
    n, leak = 6, 1.0
    group, alone = jf.joined(n, *ONE, SHARE, HOLD), jf.needs(1, *ONE, SHARE, HOLD)
    # too little for single ones, enough for the group; then a window; then plenty
    assert jf.held_at([ONE] * n, 7.0, leak) is None and jf.held_at([group], 7.0, leak) < alone
    for s in (8.0, 9.0, 9.8):
        assert jf.held_at([ONE] * n, s, leak) > alone > jf.held_at([group], s, leak)
    for s in (10.0, 20.0, 60.0):
        assert jf.held_at([group], s, leak) > alone
    assert jf.held_at([group], 1.0, leak) is None


def test_with_plenty_a_member_can_leave():
    supply, leak = 60.0, 1.0
    group = jf.joined(6, *ONE, SHARE, HOLD)
    lower = jf.held_at([group], supply, leak)
    size = wf.sizes_at(lower, *group)[1]
    _, y = wf.together([group, ONE], supply, leak, [size, 2.0], lower, 400.0)
    assert y[2, -1] > 0.1 and y[1, -1] > 0.1
