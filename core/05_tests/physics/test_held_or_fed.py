"""Physics tests of wave HF1: forms held by ties and forms that are fed, in one balance with two numbers."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_held_or_fed as hf  # noqa: E402

pytestmark = pytest.mark.physics


def test_rest_and_least_power():
    """Unsupplied, the usable energy falls exactly as fast as the least power to stop it; nothing at rest."""
    rng = np.random.default_rng(1)
    for _ in range(30):
        g, b, T, x = rng.uniform(-4, 4), rng.uniform(0, 4), rng.uniform(0.5, 2), rng.uniform(0.02, 0.98)
        r = hf.rest(g, T)
        assert hf.change(r, g, b, T) == pytest.approx(0, abs=1e-14)
        h = 1e-6
        slope = (hf.usable(x + h, g, T) - hf.usable(x - h, g, T)) / (2 * h)
        p = hf.least_power(x, g, b, T)
        assert -slope * hf.change(x, g, b, T) == pytest.approx(p, rel=1e-6)
        assert p > 0
        assert abs(hf.least_power(r, g, b, T)) < 1e-14
        s = solve_ivp(lambda t, y: hf.change(y, g, b, T), (0, 60 / sum(hf.rates(g, b, T))), [x], rtol=1e-10, atol=1e-13)
        assert s.y[0, -1] == pytest.approx(r, abs=1e-8)
        assert hf.usable(r, g, T) == pytest.approx(0, abs=1e-15)
        # value of the store: E - T S of a two-state thing with energies -g and 0
        full = lambda y: -g * y + T * (y * np.log(y) + (1 - y) * np.log(1 - y))
        assert hf.usable(x, g, T) == pytest.approx(full(x) - full(r), abs=1e-12)


def test_born_by_loss_ended_by_intake():
    """Cooling makes the tie, warming ends it; supply does the reverse to a fed form."""
    e, s = 5.0, 10.0
    turn = hf.turns(e, s)
    assert turn == 0.5
    assert hf.rest(e - turn * s, turn) == 0.5
    T = np.linspace(0.05, 2, 100)
    made = hf.rest(e - T * s, T)
    assert np.all(np.diff(made) <= 0) and made[0] > 0.999 and made[-1] < 0.01
    assert [hf.fed_share(k, 1.0) for k in (0.5, 1.0, 1.5, 3.0)] == [0, 0, 0.5, 2.0]


def test_shut_in_the_birth_stops_itself():
    """Water 10 K below freezing: 334 kJ/kg given, 4.186 kJ/kg/K taken: an eighth freezes."""
    assert hf.share_shut_in(334e3, 4186, -10, 0) == pytest.approx(0.1253, abs=1e-4)
    assert hf.share_shut_in(334e3, 4186, -100, 0) == 1.0
    for heat in (0.5, 2.0, 20.0):
        x, t = hf.shut_in(5, 10, heat, 0.3)
        assert t == pytest.approx(0.3 + 5 * x / heat, rel=1e-12)  # energy kept
        assert x == pytest.approx(hf.rest(5 - 10 * t, t), abs=1e-10)
        # followed in time with the warmth it makes
        f = lambda y, z: hf.change(z, 5 - 10 * (0.3 + 5 * z / heat), 1.0, 0.3 + 5 * z / heat)
        end = solve_ivp(f, (0, 4000), [0.0], method="LSODA", rtol=1e-10, atol=1e-13).y[0, -1]
        assert end == pytest.approx(x, abs=1e-7)
        assert x < hf.rest(5 - 0.3 * 10, 0.3)
    # with much help between ties (large energy and room together) the change is sharp
    sharp, t = hf.shut_in(5e3, 1e4, 2e3, 0.3)
    assert sharp == pytest.approx(hf.share_shut_in(5e3, 2e3, 0.3, 0.5), rel=5e-3)


def test_two_numbers():
    """Sign of G: is there anything to pay. B: how fast. Price times own life hardly depends on B."""
    for b in (1.0, 10.0, 45.0):
        assert hf.rest(5, 1.0) > 0.99 and hf.rest(-5, 1.0) < 0.01
        product = hf.least_power(0.99, -5, b, 1.0) / hf.rates(-5, b, 1.0)[0]
        assert product == pytest.approx(0.99 * (5 + np.log(99)), rel=1e-3)
    ratio = hf.least_power(0.99, -5, 45, 1.0) / hf.least_power(0.99, -5, 1, 1.0)
    assert ratio == pytest.approx(np.exp(-44), rel=1e-9)
    warmer = np.exp(1 / hf.EV * (1 / 310 - 1 / 320))
    assert hf.rates(0, 1 / hf.EV, 320)[0] / hf.rates(0, 1 / hf.EV, 310)[0] == pytest.approx(warmer, rel=1e-12)
    assert warmer == pytest.approx(3.22, abs=0.01)


def test_hill_for_a_life():
    for seconds, ev in ((1, 0.7617), (hf.YEAR, 1.2081), (4.5e9 * hf.YEAR, 1.7827)):
        hill = hf.hill_for(seconds, 300)
        assert hill == pytest.approx(ev, abs=1e-4)
        tries = hf.K_SI * 300 / hf.H
        assert 1 / hf.rates(0, hill / hf.EV, 300, tries)[0] == pytest.approx(seconds, rel=1e-9)


def test_luck_agrees_with_the_rate():
    """Single ties followed one by one: mean life exp(B/T), and the share made comes to the rest."""
    rng = np.random.default_rng(5)
    g, b, T = 1.0, 2.0, 1.0
    out, back = hf.rates(g, b, T)
    held, loose = rng.exponential(1 / out, 200000), rng.exponential(1 / back, 200000)
    assert held.mean() == pytest.approx(np.exp(b / T), rel=0.01)
    assert held.sum() / (held.sum() + loose.sum()) == pytest.approx(hf.rest(g, T), rel=0.01)


def test_last_end():
    """Cooling sky: held becomes the rest. Steady warmth: not beyond a place of l^3 exp(E/T)."""
    assert hf.gives_in_space(1, 1e27, 1e-10) == pytest.approx(1, abs=1e-7)
    for T in (0.05, 0.1, 0.3):
        edge = T**-1.5 * np.exp(1 / T)
        assert hf.gives_in_space(1, edge, T) == pytest.approx(0, abs=1e-12)
        assert hf.gives_in_space(1, edge * 0.9, T) > 0 > hf.gives_in_space(1, edge * 1.1, T)
