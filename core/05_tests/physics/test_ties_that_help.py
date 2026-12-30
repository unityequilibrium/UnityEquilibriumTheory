"""Physics tests for wave HT1 (core): ties that help each other."""

import sys
from math import exp, log, pi, tanh
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_ties_that_help as th  # noqa: E402

pytestmark = pytest.mark.physics


@pytest.fixture(scope="module")
def four():
    return th.Block(th.square(4))


def test_parts_alone_are_wave_hf1():
    b = th.Block(th.alone(6), 0.7)
    assert b.share(1.3) == pytest.approx(1 / (1 + exp(-0.7 / 1.3)), rel=1e-12)
    assert b.sharpness(1.3) == pytest.approx(1 / np.cosh(0.35 / 1.3) ** 2, rel=1e-12)
    assert b.lasts(1.3) == pytest.approx(1.0, rel=1e-9) and b.hill() == pytest.approx(0.0, abs=1e-12)
    c = th.Block(th.alone(6))
    assert c.changes(1.3) == pytest.approx(0.5, rel=1e-9)


def test_energy_is_counted_right():
    for shape, ties in ((th.square(3), 12), (th.ring_square(4), 32), (th.chain(5), 4)):
        b = th.Block(shape, 0.5)
        n = shape[0]
        assert b.energy[0] == pytest.approx(-ties + 0.25 * n) and b.energy[-1] == pytest.approx(-ties - 0.25 * n)
        assert len(set(map(frozenset, shape[1]))) == ties
    # one made part inside a block breaks four ties, at a corner two; making it gives G
    b = th.Block(th.square(3), 0.5)
    assert b.energy[1 << 4] - b.energy[0] == pytest.approx(8 - 0.5)
    assert b.energy[1] - b.energy[0] == pytest.approx(4 - 0.5)


def test_the_moves_lead_to_rest_and_use_nothing_there(four):
    b = th.Block(th.square(3), 0.4)
    for t in (0.8, 3.0):
        p, r = b.weights(t), b.flips(t)
        for i in range(b.n):
            other = b.states ^ (1 << i)
            assert np.allclose(p * r[i], p[other] * r[i][other], rtol=1e-12)  # each way as often as back: no power at rest
            assert r[i].max() <= 1 and np.allclose(r[i] + r[i][other], 1.0)


def test_a_block_turns_n_times_as_sharply(four):
    assert four.sharpness(0.6) == pytest.approx(16, rel=0.01) and four.sharpness(1.0) == pytest.approx(15.4, abs=0.05)
    assert four.sharpness(50.0) == pytest.approx(1.0, abs=0.08)
    # sharpness is the slope of the share, in units of the slope of a part alone (1/4T)
    d = 1e-4
    up, down = (th.Block(th.square(3), g).share(1.5) for g in (d, -d))
    assert (up - down) / (2 * d) * 4 * 1.5 == pytest.approx(th.Block(th.square(3)).sharpness(1.5), rel=1e-5)
    # a row gains no more than exp(2/T) however long
    assert th.Block(th.chain(14)).sharpness(1.5) < exp(2 / 1.5)


def test_without_help_ice_would_melt_over_hundreds_of_kelvin():
    w = th.smear(6008, 273.15)
    assert w == pytest.approx(454, abs=2)
    room = 6008 / (8.314462618 * 273.15)
    share = lambda g: 1 / (1 + exp(-g))
    assert share(room * w / 2 / 273.15) == pytest.approx(0.9, rel=1e-9)
    assert th.smear(6008, 273.15, 1000) == pytest.approx(w / 1000, rel=1e-12)


def test_the_hill_is_the_edge_less_what_the_inside_gives():
    for g, k, height in ((2.2, 3, 9.4), (3.0, 3, 7.0), (4.5, 1, 3.5)):
        assert th.least_seed(g) == (k, pytest.approx(height))
        assert th.Block(th.ring_square(4), g).hill() == pytest.approx(height, abs=1e-9)  # over every way, not only the tight clumps
    # Neves and Schonmann: 8 J l - G (l^2 - l + 1), l the least whole number above 4 J/G
    for g in (0.13, 0.37, 0.9):
        l = int(4 / g) + 1
        k, height = th.least_seed(g, 6000)
        assert height == pytest.approx(8 * l - g * (l * l - l + 1), rel=1e-12) and k == l * l - l + 1
    assert th.least_seed(0.1, 9000)[1] / th.least_seed(0.2, 9000)[1] == pytest.approx(2.0, rel=0.05)


def test_a_corner_helps_and_a_row_needs_one_part_only():
    assert th.Block(th.square(4), 2.2).hill() < 0.25 * th.Block(th.ring_square(4), 2.2).hill()
    for n in (5, 9, 12):
        assert th.Block(th.chain(n), 0.3).hill() == pytest.approx(2 - 0.3, abs=1e-9)
    assert th.Block(th.square(3)).hill() == 8.0 and th.Block(th.square(2)).hill() == 4.0  # 2 J (side + 1), for side 3


def test_the_form_outlasts_its_parts(four):
    t = [th.Block(th.square(s)).lasts(1.0) for s in (1, 2, 3)] + [four.lasts(1.0)]
    assert t[0] == pytest.approx(1.0, rel=1e-9) and t[3] == pytest.approx(4697, rel=0.01)
    steps = np.diff(np.log(t))
    assert np.all(steps > 2.0) and steps[-1] < 3.0  # a factor of at least exp(2 J/T) for each longer side
    assert four.changes(1.0) == pytest.approx(78, abs=1)
    # cold: the time goes as exp(hill/T)
    b = th.Block(th.square(3))
    assert log(b.lasts(0.6) / b.lasts(0.75)) / (1 / 0.6 - 1 / 0.75) == pytest.approx(b.hill(), abs=0.4)


def test_a_row_does_not():
    top = 1 / (1 - tanh(2.0))
    t = [th.Block(th.chain(n)).lasts(1.0) for n in (4, 6, 8, 10)]
    assert np.all(np.diff(t) > 0) and max(t) < top
    assert np.all(np.diff(t, 2) < 0)  # and each part more adds less
    warm = [th.Block(th.chain(n)).lasts(3.0) for n in (8, 10)]
    assert warm[1] == pytest.approx(1 / (1 - tanh(2 / 3)), rel=0.05)


def test_too_warm_help_is_no_use(four):
    assert th.TC_SQUARE == pytest.approx(2.269185, abs=1e-6)
    b = th.Block(th.square(3))
    assert four.lasts(4.0) == pytest.approx(3.21, abs=0.01)
    assert four.lasts(4.0) / b.lasts(4.0) < 1.3 < 10 < four.lasts(1.0) / b.lasts(1.0)


def test_near_the_turning_point_both_states_stay(four):
    p = four.weights(1.0)
    split = [p[four.made == m].sum() for m in range(-16, 17, 2)]
    assert split[0] == pytest.approx(split[-1], rel=1e-12) and split[0] > 0.4 > 1e-3 > split[8]
    hot = four.weights(6.0)
    assert hot[four.made == 0].sum() > hot[four.made == 16].sum()


def test_ice():
    r, height = th.ice_seed(15)
    # top of 4 pi r^2 edge - 4/3 pi r^3 push
    push = th.HEAT * 15 / th.MELTS
    f = lambda x: 4 * pi * x**2 * th.EDGE - 4 / 3 * pi * x**3 * push
    assert f(r) == pytest.approx(height, rel=1e-12) and f(r) > f(r * 1.01) and f(r) > f(r * 0.99)
    assert r == pytest.approx(4e-9, rel=0.2) and th.ice_seed(35)[0] == pytest.approx(1.7e-9, rel=0.2)  # Sanz and others 2013
    assert th.in_kt(10) == pytest.approx(896, abs=2)
    assert th.luck_starts_ice(254) == pytest.approx(19.1, abs=0.1)
    assert th.luck_starts_ice(254, 0.025) == pytest.approx(15.2, abs=0.1) and th.luck_starts_ice(254, 0.033) == pytest.approx(23.4, abs=0.1)
    assert th.wall_share(pi) == pytest.approx(1.0) and th.wall_share(pi / 2) == pytest.approx(0.5) and th.wall_share(0.0) == pytest.approx(0.0, abs=1e-15)
