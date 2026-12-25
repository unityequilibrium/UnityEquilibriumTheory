"""Wave LB1: the least burn of a thing whose parts have different temperatures. Module: 03_lanes/persistence/uet_least_burn.py."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_least_burn as lb  # noqa: E402

pytestmark = pytest.mark.physics


def thing(rng, n=4):
    G = rng.uniform(0, 2, (n, n))
    G = np.triu(G, 1) + np.triu(G, 1).T
    T0 = rng.uniform(1, 3)
    body = dict(G=G, g=rng.uniform(0, 1, n), k=rng.uniform(0.1, 1), m=int(rng.integers(n)), T0=T0)
    return T0 * rng.uniform(0.4, 6, n), rng.uniform(-2, 2), rng.uniform(0.5, 3, n), rng.uniform(0.5, 3), body


def test_the_loss_right_after_the_cut_is_the_burn_of_the_own_ways():
    rng = np.random.default_rng(1)
    for _ in range(40):
        T, w, C, I, b = thing(rng)
        dT, dw = lb.left_alone(T, w, C, I, **b)
        h = 1e-5
        F = lambda s: lb.usable(T + s * dT, w + s * dw, C, I, b["T0"])
        assert -(F(h) - F(-h)) / (2 * h) == pytest.approx(lb.own_burn(T, w, **b), rel=1e-6)


def test_usable_energy_lost_over_a_whole_life_equals_the_own_burn_summed():
    rng = np.random.default_rng(2)
    for _ in range(5):
        T, w, C, I, b = thing(rng)

        def f(t, y):
            dT, dw = lb.left_alone(y[:4], y[4], C, I, **b)
            return [*dT, dw, lb.own_burn(y[:4], y[4], **b)]

        y = solve_ivp(f, (0, 3), [*T, w, 0], rtol=1e-10, atol=1e-12).y[:, -1]
        assert lb.usable(T, w, C, I, b["T0"]) - lb.usable(y[:4], y[4], C, I, b["T0"]) == pytest.approx(y[5], rel=1e-7)


def test_holding_it_never_burns_less_and_a_gentle_support_reaches_the_least():
    # the total is counted from outside (what baths and motor give), the least from inside (process by process)
    rng = np.random.default_rng(3)
    for _ in range(200):
        T, w, _, _, b = thing(rng)
        p = lb.own_burn(T, w, **b)
        steps = (0.5, 0.1, 0.01, 1e-7)
        burns = [lb.held_burn(T, w, **b, step=s) for s in steps]
        assert p > 0 and all(x > y for x, y in zip(burns, burns[1:])) and burns[-1] > p * (1 - 1e-9)
        assert burns[-1] == pytest.approx(p, rel=1e-4)


def test_a_thing_at_rest_needs_nothing():
    _, _, C, I, b = thing(np.random.default_rng(4))
    T = np.full(4, b["T0"])
    assert lb.own_burn(T, 0.0, **b) == 0 == lb.held_burn(T, 0.0, **b, step=0.1) and lb.usable(T, 0.0, C, I, b["T0"]) == 0


def test_a_support_that_closes_the_leak_goes_below_the_old_least():
    T, w, _, _, b = thing(np.random.default_rng(5))
    wrapped = b | {"g": 0.05 * b["g"]}
    assert lb.held_burn(T, w, **wrapped, step=1e-7) < lb.own_burn(T, w, **b)


def test_a_ball_at_rest_on_a_hilltop_loses_nothing_at_first_and_still_falls():
    a, c, x0 = 1.0, 0.3, 1e-3
    assert lb.hilltop(x0, 0.0, a, c)[2] == 0
    s = solve_ivp(lambda t, y: lb.hilltop(y[0], y[1], a, c), (0, 12), [x0, 0, 0], rtol=1e-10, atol=1e-14)
    x, v, lost = s.y[:, -1]
    assert x > 100 * x0 and lost > 0
    assert 0.5 * v * v - 0.5 * a * (x * x - x0 * x0) == pytest.approx(-lost, rel=1e-6)


def test_between_a_hot_and_a_cold_place_even_the_rest_state_burns():
    # part 0 is a neighbour kept hot by the surroundings; part 1 settles between it and the dump
    G, g, T0, hot = np.array([[0, 1.0], [1.0, 0]]), np.array([0, 2.0]), 1.0, 4.0
    T = np.array([hot, (hot + 2 * T0) / 3])
    assert lb.own_heating(T, 0.0, G, g, 0.0, 1, T0)[1] == pytest.approx(0)       # settled: its usable energy does not fall
    assert lb.own_burn(T, 0.0, G, g, 0.0, 1, T0) == pytest.approx(hot - 2 - T0 * (hot - 2) / hot)   # heat 2 falling from hot to T0


def test_hovering_has_no_floor_but_a_given_jet_has():
    W, rho = 9810.0, 1.2
    for A in (10.0, 100.0, 1000.0):
        u = np.sqrt(W / (2 * rho * A))                                   # air speed at the disc; far below it is 2u
        jet = 0.5 * rho * A * u * (2 * u) ** 2                           # motion energy leaving per time
        assert lb.hover_power(W, rho, A) == pytest.approx(jet) and rho * A * u * 2 * u == pytest.approx(W)
    assert lb.hover_power(W, rho, 1e10) < 1e-4 * lb.hover_power(W, rho, 10.0)


def test_the_sun_was_fed_and_a_hole_of_its_mass_is_not_losing():
    from uet_gravitating_divider import kelvin_helmholtz_time
    assert lb.store_age(x=1.0) * 1e-6 == pytest.approx(31.4, abs=0.1)
    assert lb.store_age(x=1.0) in (pytest.approx(kelvin_helmholtz_time(), rel=1e-6), pytest.approx(kelvin_helmholtz_time() / lb.YEAR, rel=1e-6))
    assert 100 < 4.57e9 / lb.store_age(x=1.0) < 4.57e9 / lb.store_age() < 500
    assert lb.hole_temperature(lb.M_SUN) == pytest.approx(6.17e-8, rel=2e-3)
    assert lb.hole_temperature(4.5e22) == pytest.approx(2.7255, rel=0.01)
