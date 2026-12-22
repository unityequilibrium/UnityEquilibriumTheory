"""Physics tests for wave WR1: wear by place or by depth."""

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

wp = importlib.import_module("core.03_lanes.persistence.uet_wear_place")
sr = importlib.import_module("core.03_lanes.persistence.uet_store_rounds")
RNG = np.random.default_rng(31)
DRAWS = [(RNG.uniform(0.2, 0.8), RNG.uniform(0.3, 5), RNG.uniform(0.1, 3), RNG.uniform(0, 3)) for _ in range(24)]  # rest, power, size, depth part


def place(rest, p, g):
    return lambda x: g * np.abs(x - rest) ** p


def walk(rng, n):
    return np.r_[0.5, rng.uniform(0, 1, n)]


@pytest.mark.parametrize("rest, p, g, s", DRAWS)
def test_any_path_costs_place_times_crossings(rest, p, g, s):
    """W1 against damage added up step by step along a random path."""
    rng = np.random.default_rng(int(1e6 * rest))
    path = walk(rng, 12)
    w = place(rest, p, g)
    steps = np.concatenate([np.linspace(a, b, 20001) for a, b in zip(path, path[1:])])
    mid, dx = (steps[1:] + steps[:-1]) / 2, np.abs(np.diff(steps))
    walked = float(np.sum(w(mid) * dx))
    x = (np.arange(200000) + 0.5) / 200000
    assert float(np.mean(w(x) * wp.crossings(path, x))) == pytest.approx(walked, rel=2e-4)


@pytest.mark.parametrize("rest, p, g, s", DRAWS)
def test_wear_per_round_against_repeated_sweeps(rest, p, g, s):
    """The general law, counted: sweep a window to and fro until one round (two stores moved) is done."""
    lo, hi = 0.15 * rest, 1 - 0.3 * (1 - rest)
    x = np.linspace(lo, hi, 400001)
    m = (x[1:] + x[:-1]) / 2
    sweep = (hi - lo) ** s * float(np.sum(place(rest, p, g)(m)) * (x[1] - x[0]))
    assert wp.wear_per_round(place(rest, p, g), s, lo, hi, (rest,)) == pytest.approx(sweep * 2 / (hi - lo), rel=1e-6)


@pytest.mark.parametrize("rest, p, g, s", DRAWS)
def test_centred_windows_look_like_a_depth_law(rest, p, g, s):
    """W2: place law through the general code equals the closed form, and the slope against depth is p although s = 0."""
    d = np.array([0.1, 0.2, 0.35]) * 2 * min(rest, 1 - rest)
    p = float(np.ceil(p))  # whole powers: the quadrature is exact
    a = [wp.wear_per_round(place(rest, p, g), 0.0, rest - v / 2, rest + v / 2, (rest,)) for v in d]
    assert a == pytest.approx([wp.centred_power(g, p, v) for v in d], rel=1e-10)
    assert np.diff(np.log(a)) / np.diff(np.log(d)) == pytest.approx([p, p], rel=1e-9)


@pytest.mark.parametrize("rest, p, g, s", DRAWS)
def test_tiles_give_the_depth_part_whatever_the_place_part(rest, p, g, s):
    """W3, also for a lopsided bumpy place part."""
    def w(x):
        return g + place(rest, 2, 1.0)(x) + np.exp(-3 * x) * (1 + np.sin(5 * x) ** 2)
    for K in (2, 3, 5):
        r = wp.tile_ratio(w, s, 0.05, 0.95, K)
        assert r == pytest.approx(K**s, rel=1e-10)
        assert wp.depth_part(r, K) == pytest.approx(s, abs=1e-9)


@pytest.mark.parametrize("rest, p, g, s", DRAWS)
def test_sliding_gives_the_place_part_whatever_the_depth_part(rest, p, g, s):
    w = place(rest, 2.0, g)
    near, far = [wp.wear_per_round(w, s, c - 0.05, c + 0.05, (rest,)) for c in (rest, 0.05 if rest > 0.5 else 0.95)]
    near0, far0 = [wp.wear_per_round(w, 0.0, c - 0.05, c + 0.05, (rest,)) for c in (rest, 0.05 if rest > 0.5 else 0.95)]
    assert far / near == pytest.approx(far0 / near0, rel=1e-10)
    assert far > 50 * near  # a small swing far from rest is dear under place


@pytest.mark.parametrize("rest, p, g, s", DRAWS)
def test_energy_pushed_from_rest_is_the_linear_place_law(rest, p, g, s):
    """W4: int |dE| along a random path of a store with E = k (x - rest)^2 / 2."""
    path = walk(np.random.default_rng(int(1e6 * g)), 9)
    x = np.concatenate([np.linspace(a, b, 5001) for a, b in zip(path, path[1:])])
    pushed = float(np.sum(np.abs(np.diff(g * (x - rest) ** 2 / 2))))
    y = (np.arange(200000) + 0.5) / 200000
    assert float(np.mean(place(rest, 1.0, g)(y) * wp.crossings(path, y))) == pytest.approx(pushed, rel=5e-4)


def test_energy_passing_through_is_not_the_wear():
    """Same energy through (same rounds), different wear: a small swing at rest against one far from rest."""
    w = place(0.5, 1.0, 1.0)
    assert wp.wear_per_round(w, 0, 0.9, 1.0) / wp.wear_per_round(w, 0, 0.45, 0.55, (0.5,)) == pytest.approx(0.45 / 0.025, rel=1e-10)


@pytest.mark.parametrize("rest, p, g, s", DRAWS)
def test_strip_of_nested_windows(rest, p, g, s):
    """W5: the strip gives back the mean w of the added part under place, so it cannot be negative."""
    w = place(rest, 2.0, g)
    a = [wp.wear_per_round(w, 0, lo, hi, (rest,)) for lo, hi in ((0.1, 0.9), (0.1, 1.0))]
    assert wp.strip(a[1], 0.9, a[0], 0.8) == pytest.approx(wp.mean_place(w, 0.9, 1.0), rel=1e-9)
    assert wp.strip(a[1], 0.9, a[0], 0.8) >= 0


def test_constant_wear_is_the_store_round_law():
    """w constant and s = 0 give the same wear in every window, and with it the life of C_STORE_ROUNDS."""
    for lo, hi in ((0, 1), (0.1, 0.9), (0.4, 0.5)):
        a = wp.wear_per_round(lambda x: 0 * x + 3e-4, 0.0, lo, hi)
        assert a == pytest.approx(6e-4, rel=1e-12)
        assert sr.life(8.0, 1e-3, a) == pytest.approx(1 / (1e-3 + 8 * 6e-4), rel=1e-12)
