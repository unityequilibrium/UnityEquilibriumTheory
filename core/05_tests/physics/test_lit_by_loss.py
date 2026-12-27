"""Physics tests for wave LL1: lit by its own loss (uet_lit_by_loss.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest

ll = importlib.import_module("core.03_lanes.persistence.uet_lit_by_loss")
kl = importlib.import_module("core.03_lanes.persistence.uet_kept_for_later")
pytestmark = pytest.mark.physics
INF = float("inf")


def test_losing_heats_until_the_crowding_wins():
    # from pressure and weight directly: k T = a d^(1/3) - c d^(2/3), energy -1/R
    a, c = 3.0, 0.7
    d = np.geomspace(1e-3, 60, 4001)
    T = a * d ** (1 / 3) - c * d ** (2 / 3)
    y = d ** (1 / 3) / (a / (2 * c))
    keep = T > 0
    assert np.allclose(T[keep] / (a**2 / (4 * c)), ll.heat(y[keep]), rtol=1e-12)
    rng = np.random.default_rng(1)
    for u in rng.uniform(0.05, 1.95, 30):
        e = 1e-6
        assert ll.heat_capacity(u) == pytest.approx(-2 * e / (ll.heat(u + e) - ll.heat(u - e)), rel=1e-5)
        assert (ll.heat_capacity(u) < 0) == (u < 1)


def test_the_lasting_state_is_lost_where_burning_over_loss_is_greatest():
    rng = np.random.default_rng(2)
    y = np.linspace(1e-3, 2 - 1e-3, 400001)
    for _ in range(25):
        n, g = rng.uniform(1, 30), rng.uniform(-1, 2.5)
        r = np.log(ll.burn(y, 1, n)) - np.log(ll.loss(y, g))
        assert y[np.argmax(r)] == pytest.approx(ll.turn(n, g), abs=1e-5) and ll.turn(n, g) > 1
        h = ll.least_fuel(n, g)
        assert ll.lit_states(0.999 * h, n, g) is None
        low, high = ll.lit_states(rng.uniform(1.1, 50) * h, n, g)
        assert low < ll.turn(n, g) < high


def test_followed_in_time():
    n, g = 5.0, 0.5
    h = 1.3 * ll.least_fuel(n, g)
    low, high = ll.lit_states(h, n, g)
    fuel = [(h, n, INF)]
    # thin gas, no push: lit, and stays
    for start in (1e-3, 0.3, 0.98 * high):
        t, y, _, out = ll.follow(start, 200, fuel, g)
        assert y[-1] == pytest.approx(low, rel=1e-6)
    # past the second state: cools for ever, but a gift of the missing energy lights it
    t, y, _, _ = ll.follow(1.01 * high, 200, fuel, g)
    assert y[-1] == pytest.approx(1.999, abs=1e-4) and ll.heat(y[-1]) < 0.01
    for gift, lit in ((0.99, False), (1.01, True)):
        end = ll.follow(1.9 - gift * (1.9 - high), 200, fuel, g)[1][-1]
        assert (abs(end - low) < 1e-5) == lit
    # the way back passes the greatest heat
    y = ll.follow(0.99 * high, 200, fuel, g)[1]
    assert ll.heat(y).max() == pytest.approx(1.0, abs=1e-3) and ll.heat(y).max() > ll.heat(y[0]) + 1e-3
    # too weak a fuel, or too light a ball: hottest on the way, never lit
    t, y, _, _ = ll.follow(1e-3, 200, [(0.98 * ll.least_fuel(n, g), n, INF)], g)
    assert y[-1] == pytest.approx(1.999, abs=1e-4)


def test_an_unlit_ball_shrinks_by_what_it_loses():
    t, ys, _, out = ll.follow(0.2, 0.1, [(1e-30, 4.0, INF)], 0.0)
    assert ys[-1] == pytest.approx(0.2 + 0.1, rel=1e-9) and out[-1] == pytest.approx(0.1, rel=1e-9)


def test_the_way_out_sets_the_pace():
    n, base = 4.0, 1e6
    for g in (0.0, 0.8):
        one, ten = ll.lit_states(base, n, g)[0], ll.lit_states(10 * base, n, g)[0]
        assert ten / one == pytest.approx(10 ** (-1 / (n + 3 - g)), rel=0.03)
        assert ll.loss(ten, g) / ll.loss(one, g) == pytest.approx(10 ** (-g / (n + 3 - g)), rel=0.03)
    # life on a finite fuel, followed: the same for a star, ten times less for a heap in a flame
    life = []
    for f in (1, 10):
        t, y, left, _ = ll.follow(0.02, 500, [(f * 1e4, n, 100.0)], 0.0)
        life.append(np.interp(-0.5, -left[0], t))
    assert life[0] == pytest.approx(50, rel=0.01) and life[1] / life[0] == pytest.approx(1.0, abs=0.01)
    slow, fast = (kl.time_to_use(kl.by_heat(9000.0, 1500.0, 300.0, v), 0.5, 0.1) for v in (1.0, 10.0))
    assert fast / slow == pytest.approx(0.1, rel=1e-8)


def test_fuels_open_one_after_another_as_far_as_the_mass_allows():
    n = (5.0, 12.0, 20.0)

    def life(mass):
        # strengths grow with the greatest heat, that is with mass^(4/3); each next bar is higher
        fuels = [(3.0 * mass ** (4 / 3 * n[0]), n[0], 60.0), (3e-6 * mass ** (4 / 3 * n[1]), n[1], 20.0), (3e-22 * mass ** (4 / 3 * n[2]), n[2], 10.0)]
        return fuels, ll.follow(0.05, 1e4, fuels, 0.0)

    opened = []
    for mass in (0.5, 1.0, 4.0, 12.0):
        fuels, (t, y, left, out) = life(mass)
        used = sum((1 - left[i, -1]) * fuels[i][2] for i in range(3))
        assert out[-1] == pytest.approx(used + y[-1] - y[0], rel=1e-6)
        opened.append([bool(left[i, -1] < 0.5) for i in range(3)])
        for i in range(3):
            assert opened[-1][i] == (fuels[i][0] > ll.least_fuel(n[i], 0.0))
        lit = [np.interp(-0.5, -left[i], t) for i in range(3) if opened[-1][i]]
        assert lit == sorted(lit)
        if mass == 12.0:
            hot = [np.interp(s, t, ll.heat(y)) for s in lit]
            assert hot[0] < hot[1] < hot[2] and left[1, np.searchsorted(t, lit[0])] > 0.95  # a small overlap
    assert opened == [[False] * 3, [True, False, False], [True, True, False], [True] * 3]


def test_sizes():
    # known: 0.3639 for index 3, and the ball of even density by hand, P = (pi/6)^(1/3) G M^(2/3) d^(4/3)
    assert ll.middle_pressure(3.0) == pytest.approx(0.3639, abs=1e-4) and ll.middle_pressure(1.5) == pytest.approx(0.4780, abs=2e-4)
    assert ll.middle_pressure(0.0) == pytest.approx((np.pi / 6) ** (1 / 3), rel=1e-6)
    # pressure of cold electrons from first constants
    h, m_e = 6.62607e-34, 9.10938e-31
    assert ll.CROWDED == pytest.approx((3 / np.pi) ** (2 / 3) * h**2 / (20 * m_e * ll.M_U ** (5 / 3)), rel=1e-3)
    top = ll.greatest_heat(0.08, 0.6, 1.17)
    assert top == pytest.approx(2.1e6, rel=0.03)
    # the same by searching the greatest heat over densities
    d = np.geomspace(1e2, 1e8, 200001)
    P = ll.middle_pressure(1.5) * ll.G * (0.08 * ll.M_SUN) ** (2 / 3) * d ** (4 / 3) - ll.CROWDED * (d / 1.17) ** (5 / 3)
    assert np.max(P / d) * 0.6 * ll.M_U / ll.K_B == pytest.approx(top, rel=1e-6)
    m = ll.mass_for(3e6, 0.6, 1.17)
    assert m == pytest.approx(0.107, abs=0.003) and ll.greatest_heat(m, 0.6, 1.17) == pytest.approx(3e6)
    # held before lighting, at most 3/2 k T for each particle in the middle of the Sun, against 6.74 MeV a nucleon
    assert 1.5 * 8.617e-11 * 1.57e7 / 0.6 / 6.74 < 1e-3
