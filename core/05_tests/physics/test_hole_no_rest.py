"""Physics tests of wave HN1: a hole is a step, not a rest, unless it is shut in."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_hole_no_rest as hn  # noqa: E402

pytestmark = pytest.mark.physics
C2 = hn.C_LIGHT**2


def test_top_of_the_hill_in_endless_surroundings():
    """Usable energy is greatest where the hole is as warm as its surroundings, half its M c^2, and has no floor above."""
    for around in np.geomspace(1e-9, 1e6, 20):
        m0 = hn.bh.crossover_mass(around)
        found = minimize_scalar(lambda x: -hn.usable(x * m0, around), bounds=(0.1, 5), method="bounded", options={"xatol": 1e-10}).x
        assert found == pytest.approx(1, rel=1e-6)
        assert hn.usable(m0, around) == pytest.approx(m0 * C2 / 2, rel=1e-12)
        assert abs(hn.usable(2 * m0, around)) < 1e-12 * m0 * C2  # back at 'no hole'
        assert hn.usable(20 * m0, around) == pytest.approx(-180 * m0 * C2, rel=1e-12)
        # what the light does agrees with what usable energy asks: away from the top on both sides
        assert hn.net_intake(0.9 * m0, around) < 0 < hn.net_intake(1.1 * m0, around)


def test_light_constant_and_catch():
    """Light: 7.5657e-16 J/m3/K4 (CODATA). A hole of one sun catches 27 pi (G M/c^2)^2 of the sky's flow."""
    assert hn.A_RAD == pytest.approx(7.565733e-16, rel=1e-5)
    flow = 5.670374e-8 * 4 * hn.T_CMB**4  # one-way intensity over all directions
    area = 27 * np.pi * (1476.6250) ** 2
    assert hn.net_intake(hn.M_SUN, hn.T_CMB) == pytest.approx(area * flow, rel=2e-4)


def closed(share_out, mass=hn.M_SUN):
    """Energy and volume of a box where a hole of that mass is as warm as light that holds share_out of its energy."""
    light = share_out * mass * C2
    return mass * C2 + light, light / (hn.A_RAD * hn.bh.hawking_temperature(mass) ** 4)


def curved(mass, energy, volume):
    h = 1e-4 * min(mass, energy / C2 - mass)
    s = [hn.total_entropy(mass + k * h, energy, volume) for k in (-1, 0, 1)]
    return (s[2] - 2 * s[1] + s[0]) / s[1] / (h / mass) ** 2, (s[2] - s[0]) / (2 * h)


def test_rest_in_a_box_needs_a_quarter():
    """Entropy itself, not the formula: greatest where light holds under 1/4 of the hole's energy, least above."""
    for share in (0.001, 0.05, 0.2, 0.24):
        assert curved(hn.M_SUN, *closed(share))[0] < 0
    for share in (0.26, 0.4, 2.0):
        assert curved(hn.M_SUN, *closed(share))[0] > 0
    energy, volume = closed(0.1)
    top, rest = hn.places_to_stop(energy, volume)
    assert rest == pytest.approx(1 / 1.1, rel=1e-12)
    assert top < 0.8 < rest
    for s in (top, rest):
        m = s * energy / C2
        light = energy - m * C2
        assert (light / (hn.A_RAD * volume)) ** 0.25 == pytest.approx(hn.bh.hawking_temperature(m), rel=1e-10)
    assert curved(top * energy / C2, energy, volume)[0] > 0 > curved(rest * energy / C2, energy, volume)[0]


def test_largest_box():
    v = hn.largest_box(hn.M_SUN)
    e = 1.25 * hn.M_SUN * C2
    assert hn.places_to_stop(e, v * 0.9999) is not None
    assert hn.places_to_stop(e, v * 1.0001) is None
    assert (3 * v / (4 * np.pi)) ** (1 / 3) / hn.LIGHT_YEAR == pytest.approx(1.047e14, rel=1e-3)


def test_what_happens_in_the_box():
    """Followed in time: from both sides of the rest it comes back, from below the hill top it goes to nothing."""
    energy, volume = closed(0.1)
    top, rest = (x * energy / C2 for x in hn.places_to_stop(energy, volume))

    def run(m):
        def f(t, y):
            warm = (max(energy - y[0] * hn.M_SUN * C2, 0) / (hn.A_RAD * volume)) ** 0.25
            return [hn.net_intake(y[0] * hn.M_SUN, warm) / C2 / hn.M_SUN * scale]
        scale = hn.M_SUN * C2 / -hn.net_intake(hn.M_SUN, 0.0)
        gone = lambda t, y: y[0] - 0.05
        gone.terminal = True
        return solve_ivp(f, (0, 60), [m / hn.M_SUN], method="LSODA", rtol=1e-9, atol=1e-12, events=gone).y[0, -1]

    assert run(0.97 * rest) == pytest.approx(rest / hn.M_SUN, rel=1e-5)
    assert run(1.03 * rest) == pytest.approx(rest / hn.M_SUN, rel=1e-5)
    assert run(1.02 * top) == pytest.approx(rest / hn.M_SUN, rel=1e-5)
    assert run(0.98 * top) == pytest.approx(0.05, abs=1e-6)


def test_when_the_hole_is_the_better_end():
    s = hn.share_where_hole_is_best()
    assert s == pytest.approx(0.97702, rel=1e-5)
    for share, best in ((s - 1e-3, False), (s + 1e-3, True)):
        energy, volume = closed(1 / share - 1)
        assert (hn.total_entropy(share * energy / C2, energy, volume) > hn.total_entropy(0.0, energy, volume)) is best


def test_horizons_with_dark_energy():
    for m in np.r_[np.geomspace(1e-12, 1e-2, 20), np.linspace(0.02, hn.GREATEST * 0.99999, 20)]:
        a, b = hn.horizons(m)
        for r in (a, b):
            assert abs(r - 2 * m - r**3) < 1e-14
        assert 0 < a < b <= 1
        assert a * a + b * b + a * b == pytest.approx(1, rel=1e-13)
        assert hn.slope(a, m) > hn.slope(b, m)  # the hole is the warmer one
        stone, hole = hn.entropies(m)
        assert hole - stone == pytest.approx(a * a, abs=3e-16, rel=1e-9)
        if m > 1e-7:  # below that the difference is lost in the last digits; it is the hole's own area
            assert stone < hole < 1
            assert 1 - hole == pytest.approx(a * b, rel=1e-6)
    # small mass: a stone and a hole both take away energy over the temperature of empty space, 2 pi (2 m)/... in these units 2 m
    assert 1 - hn.entropies(1e-6)[0] == pytest.approx(2e-6, rel=1e-5)
    # at the greatest mass a third is gone
    assert hn.entropies(hn.GREATEST * (1 - 1e-12))[1] == pytest.approx(2 / 3, rel=1e-9)
    assert hn.GREATEST == pytest.approx(3**-1.5, rel=1e-15)


def test_warmth_from_entropy():
    """dM = T dS with the surface gravity, for each horizon by itself: independent of the root formula. S = pi r^2, T = slope/2 pi."""
    for m in np.linspace(0.01, 0.18, 20):
        h = 1e-6
        lo, hi = hn.horizons(m - h), hn.horizons(m + h)
        for k, sign in ((0, 1), (1, -1)):
            ds = np.pi * (hi[k] ** 2 - lo[k] ** 2) / (2 * h)
            assert sign / ds == pytest.approx(hn.slope(hn.horizons(m)[k], m) / (2 * np.pi), rel=1e-6)


def test_heat_gets_worth_from_a_cold_hole():
    left = 1 - hn.worth_with_hole(hn.M_SUN, hn.T_CMB, 1.0)
    assert left == pytest.approx(4 / 3 * hn.bh.hawking_temperature(hn.M_SUN) / hn.T_CMB, rel=1e-6)
    assert left == pytest.approx(3.018e-8, rel=1e-3)
    # a hole that light can change much: straight from S = S before + S of the light
    warm, m = 1e10, hn.bh.crossover_mass(1e10) * 5
    volume = 0.5 * m * C2 / (hn.A_RAD * warm**4)
    energy = hn.A_RAD * warm**4 * volume
    after = m * np.sqrt(1 + 4 / 3 * energy / warm / hn.bh.entropy(m))
    assert hn.worth_with_hole(m, warm, volume) == pytest.approx(1 - (after - m) * C2 / energy, rel=1e-10)
    # a hole as warm as the light, hardly changed, gives nothing beyond what light's own entropy costs
    assert hn.worth_with_hole(m / 5, warm, volume * 1e-9) == pytest.approx(-1 / 3, rel=1e-6)
