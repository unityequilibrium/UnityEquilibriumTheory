"""Physics tests for wave MC1: what it takes to make another (uet_making_another.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest
from scipy.integrate import quad

mc = importlib.import_module("core.03_lanes.persistence.uet_making_another")
fb = importlib.import_module("core.03_lanes.persistence.uet_form_birth")
pytestmark = pytest.mark.physics
REST = (1.0, 0.5, 1.0)  # full, floor, fade


def test_the_form_is_that_of_fb1():
    rng = np.random.default_rng(1)
    for _ in range(30):
        rest = tuple(rng.uniform(0.2, 2.0, 3))
        g = mc.gain_for_ratio(1.0, *rest) * rng.uniform(1.01, 3.0)
        assert mc.sizes(g, *rest) == pytest.approx(fb.least_size(g, *rest), rel=1e-9)
        assert mc.net(0.7, g, *rest) == pytest.approx(fb.with_floor(g, *rest)(0.7), rel=1e-12)
        assert fb.least_size(mc.gain_for_ratio(1.0, *rest) * 0.999, *rest) is None


def test_gain_at_which_the_settled_size_is_a_given_number_of_least_sizes():
    rng = np.random.default_rng(2)
    for _ in range(40):
        rest, rho = tuple(rng.uniform(0.2, 2.0, 3)), rng.uniform(1.05, 6.0)
        lo, hi = mc.sizes(mc.gain_for_ratio(rho, *rest), *rest)
        assert hi / lo == pytest.approx(rho, rel=1e-10)
    assert mc.gain_for_ratio(2.0, *REST) == pytest.approx(3.0)
    # half of what is given is lost: three least sizes and not two
    assert mc.need(1.0) == 2.0 and mc.need(0.5) == 3.0
    assert mc.can_make_another(3.01, *REST) and not mc.can_make_another(2.99, *REST)
    assert mc.can_make_another(3.14, *REST, 0.5) and not mc.can_make_another(3.12, *REST, 0.5) and not mc.can_make_another(2.0, *REST)


def reaches_two(gain, rng, useful, tries=60, steps=3000, dt=0.02):
    """Can any of many ways of handing store from maker to copy leave both above the least size?"""
    lo, hi = mc.sizes(gain, *REST)
    a, b = np.full(tries, hi), np.zeros(tries)
    begun = np.zeros(tries, bool)
    pace = rng.uniform(0.05, 60.0, tries)
    goal = rng.uniform(0.2, 1.2, tries) * hi
    stop = rng.uniform(0.0, 1.0, tries) * lo
    done = np.zeros(tries, bool)
    for _ in range(steps):
        give = np.where((b < goal) & (a > stop), np.minimum(pace * dt, np.maximum(a - stop, 0.0)), 0.0)
        begun |= give > 0
        a = np.maximum(a - give + dt * mc.net(a, gain, *REST) * (a > 0), 0.0)
        b = np.maximum(b + useful * give + dt * mc.net(b, gain, *REST) * begun, 0.0)
        done |= (a > lo) & (b > lo)
    return done.any()


def test_no_way_of_handing_over_makes_another_below_twice_the_least_size():
    rng = np.random.default_rng(3)
    assert not reaches_two(2.97, rng, 1.0)
    assert reaches_two(3.2, rng, 1.0)
    # with half lost, what was enough is not
    assert not reaches_two(3.10, rng, 0.5) and reaches_two(3.5, rng, 0.5)
    # the reason: two with the sum Z gain at most what two halves gain, and that is below zero under twice the least size
    for _ in range(200):
        g = rng.uniform(2.95, 6.0)
        lo, _ = mc.sizes(g, *REST)
        z = rng.uniform(0.0, 2.0) * lo
        x = rng.uniform(0.0, 1.0) * z
        both = mc.net(x, g, *REST) + mc.net(z - x, g, *REST)
        assert both <= 2 * mc.net(z / 2, g, *REST) + 1e-12 and mc.net(z / 2, g, *REST) <= 1e-12


def test_time_between_divisions_and_its_quickest_size():
    for more, y, rest in ((1.1, 1.0, REST), (1.7, 1.0, (2.5, 0.8, 0.6)), (1.3, 0.5, (0.4, 0.3, 1.4))):
        form = (more * mc.gain_for_ratio(mc.need(y), *rest), *rest)
        size, t = mc.quickest(form, y)
        assert t == pytest.approx(quad(lambda f: 1 / mc.net(f, *form), size / mc.need(y), size)[0], rel=1e-9)
        assert mc.round_time(size * 1.01, form, y) > t < mc.round_time(size * 0.99, form, y)
        # by following the store itself
        n, f, h = 4000, size / mc.need(y), t / 4000
        for _ in range(n):
            k = mc.net(f + 0.5 * h * mc.net(f, *form), *form)
            f += h * k
        assert f == pytest.approx(size, rel=1e-6)


def test_the_kind_needs_more_than_the_member_even_if_nothing_strikes():
    one, two = mc.gain_for_ratio(1.0, *REST), mc.gain_for_ratio(2.0, *REST)
    g = [mc.least_gain_of_kind(h, *REST) for h in (0.5, 0.2, 0.1, 0.05, 0.02)]
    assert all(a > b for a, b in zip(g, g[1:])) and g[-1] > two > one
    assert g[-1] - two < 1e-3 * two and two - one > 0.02 * one
    assert mc.least_gain_of_kind(0.1, *REST, 0.5) > g[2]


def test_a_kind_grows_or_dies_out_on_the_two_sides_of_that_gain():
    h, rng = 0.2, np.random.default_rng(4)
    g = mc.least_gain_of_kind(h, *REST)
    for gain, sign in ((1.05 * g, 1), (0.97 * g, -1)):
        t = mc.quickest((gain, *REST))[1]
        ages, dt, count = rng.uniform(0, t, 4000), t / 40, []
        for _ in range(240):
            ages = ages[rng.random(ages.size) > 1 - np.exp(-h * dt)] + dt
            ready = ages >= t
            ages = np.concatenate([ages[~ready], ages[ready] - t, ages[ready] - t])
            count.append(ages.size)
        pace = np.log(count[-1] / count[79]) / (160 * dt)
        assert np.sign(pace) == sign and pace == pytest.approx(np.log(2) / t - h, abs=0.015)


def test_flow_through_a_steady_kind_keeps_the_living_and_replaces_the_dead():
    for h, y in ((0.05, 1.0), (0.2, 1.0), (0.1, 0.5), (0.3, 0.7)):
        g = mc.least_gain_of_kind(h, *REST, y)
        caught, burnt, lost, waste = mc.budget(h, (g, *REST), y)
        assert caught == pytest.approx(burnt + lost + waste, rel=1e-9) and lost > 0 and burnt > REST[1]
        assert (waste > 1e-3) == (y < 1.0)
        size, _ = mc.quickest((g, *REST), y)
        assert h * size / mc.need(y) < lost < h * size
