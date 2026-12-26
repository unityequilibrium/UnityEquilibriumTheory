"""Physics tests for wave FB1: how a form that must burn comes to be (uet_form_birth.py)."""

from __future__ import annotations

import importlib
from math import log, pi, sqrt

import numpy as np
import pytest

fb = importlib.import_module("core.03_lanes.persistence.uet_form_birth")
pytestmark = pytest.mark.physics
RNG = np.random.default_rng(20261228)


def some_flow(layer, size=1.0):
    shape = layer.q2.shape
    a, c = RNG.normal(size=shape) / layer.q2, RNG.normal(size=shape) / np.sqrt(layer.q2) / 10
    a[0] = 0.0
    s = sqrt(size / layer.size(a, c))
    return a * s, c * s


def test_a_thing_with_a_floor_never_begins_from_nothing():
    for _ in range(20):
        gain, full, floor, fade = RNG.uniform(2, 50), RNG.uniform(0.5, 5), RNG.uniform(0.05, 0.4), RNG.uniform(0.0, 1.0)
        rate = fb.with_floor(gain, full, floor, fade + 1e-3)
        size = fb.least_size(gain, full, floor, fade + 1e-3)
        assert size is not None and 0.0 < size[0] < size[1]
        assert abs(rate(size[0])) < 1e-9 * gain * full and abs(rate(size[1])) < 1e-9 * gain * full
        assert all(rate(f) < 0.0 for f in size[0] * np.array([1e-9, 1e-3, 0.5, 0.99]))
        assert fb.run(rate, 0.9 * size[0], 40.0) == 0.0
        assert fb.run(rate, 1.1 * size[0], 40.0) > 1.1 * size[0]
    assert fb.run(fb.with_floor(5.0, 1.0, 0.2, 0.5), 1.0, 60.0) == pytest.approx(fb.least_size(5.0, 1.0, 0.2, 0.5)[1], rel=1e-8)


def test_a_larger_difference_lowers_the_least_size_but_never_to_zero():
    sizes = [fb.least_size(g, 1.0, 0.2, 0.5)[0] for g in (5.0, 50.0, 500.0, 5000.0)]
    assert np.all(np.diff(sizes) < 0.0) and sizes[-1] > 0.0
    assert sizes[-1] * 5000.0 == pytest.approx(0.2, rel=1e-2)
    assert fb.least_size(0.5, 1.0, 0.2, 0.5) is None and fb.least_size(1.0, 1.0, 0.2, 0.5) is None
    assert fb.least_size(0.1, 1.0, 1e-3, 2.0) is None


def test_a_threshold_from_nothing_needs_a_catch_in_proportion_to_the_form():
    def grows(gain, order, fade=1.0, f0=1e-6):
        return fb.run(lambda f: fb.catch(f, gain, 1.0, order) - fade * f, f0, 1.0) > f0
    assert not grows(0.98, 1.0) and grows(1.02, 1.0)
    assert not grows(100.0, 2.0) and grows(100.0, 2.0, f0=0.02)
    assert grows(0.02, 0.5)
    # small ones grow at the rate gain - fade
    f = fb.run(lambda f: fb.catch(f, 3.0, 1.0) - f, 1e-9, 1.0)
    assert log(f / 1e-9) == pytest.approx(2.0, rel=1e-6)


def test_a_form_may_live_where_it_could_not_begin():
    g, h, q = 1.0, 2.0, 1.0
    for fade in (1.2, 1.5, 1.9):
        push = fb.push_needed(g, h, q, fade)
        rate = fb.helped(g, h, q, fade)
        assert 0.0 < push and abs(rate(push)) < 1e-12
        assert fb.run(rate, 0.98 * push, 400.0) < 1e-6
        assert fb.run(rate, 1.02 * push, 400.0) == pytest.approx((h + sqrt(h * h - 4 * q * (fade - g))) / (2 * q), rel=1e-6)
    assert fb.push_needed(g, h, q, 0.99) == 0.0 and fb.run(fb.helped(g, h, q, 0.9), 1e-6, 400.0) > 1.0
    assert fb.push_needed(g, h, q, 2.01) is None and fb.run(fb.helped(g, h, q, 2.01), 5.0, 4000.0, 20000) < 1e-3


def test_the_first_roll_and_its_size():
    for pr in (0.1, 1.0, 7.0):
        ra, k = fb.threshold(pr)
        assert ra == pytest.approx(fb.RA_C, rel=1e-6)
        assert k == pytest.approx(pi / sqrt(2.0), abs=1e-3)
    assert fb.RA_C == pytest.approx(657.511, abs=1e-3)
    assert pi / k == pytest.approx(sqrt(2.0), abs=1e-3)


def test_best_ratio_is_the_root_of_the_heating_over_the_threshold():
    kc = pi / sqrt(2.0)
    for ra in (100.0, 657.511, 5000.0):
        best = max(fb.best_ratio(ra, k, n) for k in np.linspace(0.2, 15, 3000) for n in (1, 2, 3))
        assert best == pytest.approx(sqrt(ra / fb.RA_C), rel=1e-5)
        assert fb.best_ratio(ra, kc) == pytest.approx(sqrt(ra / fb.RA_C), rel=1e-12)
    for _ in range(20):
        ra, k, pr = RNG.uniform(50, 5000), RNG.uniform(0.5, 8), RNG.uniform(0.1, 10)
        assert (fb.growth(ra, k, pr) > 0.0) == (fb.best_ratio(ra, k) > 1.0)


def test_no_flow_of_any_shape_beats_the_best_ratio():
    seen = 0.0
    for _ in range(200):
        layer = fb.Layer(RNG.uniform(100, 5000), RNG.uniform(0.2, 5), RNG.uniform(1, 5), 4)
        r = layer.ratio(*some_flow(layer, RNG.uniform(0.01, 100)))
        assert r <= sqrt(layer.ra / fb.RA_C) * (1 + 1e-10)
        seen = max(seen, r)
    layer = fb.Layer(2000.0, 1.0)
    a, c = np.zeros_like(layer.q2), np.zeros_like(layer.q2)
    a[1, 0], c[1, 0] = 1.0, sqrt(layer.q2[1, 0] / 2000.0)
    assert layer.ratio(a, c) == pytest.approx(sqrt(2000.0 / fb.RA_C), rel=1e-10) and seen > 0.0
    for pr in (0.2, 5.0):
        assert fb.Layer(2000.0, pr).ratio(a, c) == pytest.approx(sqrt(2000.0 / fb.RA_C), rel=1e-10)
    # close to the best form the ratio is lower whichever way one leaves it
    for _ in range(20):
        da, dc = some_flow(layer, 1e-4 * layer.size(a, c))
        assert layer.ratio(a + da, c + dc) < sqrt(2000.0 / fb.RA_C)


def test_the_energy_of_the_motion_obeys_the_first_premise_in_the_full_equations():
    for _ in range(20):
        layer = fb.Layer(RNG.uniform(300, 4000), RNG.uniform(0.3, 5), RNG.uniform(1.5, 4), 4)
        a, c = some_flow(layer, 50.0)
        da, dc = layer.rate(a, c)
        h = 1e-6
        up, dn, g = layer.ledger(a + h * da, c + h * dc), layer.ledger(a - h * da, c - h * dc), layer.ledger(a, c)
        assert (up["motion"] - dn["motion"]) / (2 * h) == pytest.approx(g["work"] - g["burn"], rel=1e-5, abs=1e-6 * g["burn"])
        # in the measure of the energy method the change is what is caught less what is burnt, whatever the flow
        change = (layer.size(a + h * da, c + h * dc) - layer.size(a - h * da, c - h * dc)) / (2 * h)
        burnt = g["burn"] / layer.pr + layer.ra * g["faded"]
        assert change == pytest.approx((layer.ratio(a, c) - 1.0) * burnt, rel=1e-5)
        assert (up["spread"] - dn["spread"]) / (2 * h) == pytest.approx(g["fed"] - g["faded"], rel=1e-5, abs=1e-6 * g["faded"])


def test_below_the_threshold_even_a_strong_stir_dies_and_above_a_ripple_grows():
    cold = fb.Layer(0.8 * fb.RA_C, modes=4)
    a, c = some_flow(cold, 2000.0)
    sizes = [cold.size(a, c)]
    for _ in range(6):
        a, c = cold.go(a, c, 0.1, 5e-4)
        sizes.append(cold.size(a, c))
    assert np.all(np.diff(sizes) < 0.0) and sizes[-1] < 0.05 * sizes[0]
    warm = fb.Layer(1.5 * fb.RA_C, modes=4)
    a, c = np.zeros_like(warm.q2), np.zeros_like(warm.q2)
    a[1, 0], c[1, 0] = 1e-4, 1e-4
    a, c = warm.go(a, c, 0.4, 5e-4)
    s0 = warm.size(a, c)
    a, c = warm.go(a, c, 0.2, 5e-4)
    assert log(warm.size(a, c) / s0) / 0.4 == pytest.approx(fb.growth(warm.ra, warm.k, 1.0), rel=1e-3)
    a, c = warm.go(a, c, 5.0, 5e-4)
    g = warm.ledger(a, c)
    assert g["motion"] > 1.0 and g["work"] == pytest.approx(g["burn"], rel=1e-4)


def test_steps_and_heights_converge():
    layer = fb.Layer(2000.0, modes=4)
    a, c = some_flow(layer, 200.0)
    end = [layer.size(*layer.go(a, c, 0.048, h)) for h in (2e-3, 1e-3, 5e-4, 2.5e-4)]
    d = np.abs(np.diff(end))
    assert np.all(np.abs(np.log2(d[:-1] / d[1:]) - 4.0) < 0.5)
    ends = []
    for modes in (3, 5, 7):
        layer = fb.Layer(1.5 * fb.RA_C, modes=modes)
        a, c = np.zeros_like(layer.q2), np.zeros_like(layer.q2)
        a[1, 0] = 1.0
        ends.append(layer.size(*layer.go(a, c, 1.5, 4e-4)))
    assert abs(ends[2] - ends[1]) < 0.1 * abs(ends[1] - ends[0]) + 1e-9
