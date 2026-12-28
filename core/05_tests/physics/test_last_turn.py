"""Physics tests for wave LM1 (core): the last mirror, and what is out of reach for good from our side."""

import sys
from math import inf, log, pi, sin, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_last_turn as lt  # noqa: E402

pytestmark = pytest.mark.physics


def _random_state(rng, d, rank):
    g = rng.normal(size=(d, rank)) + 1j * rng.normal(size=(d, rank))
    r = g @ g.conj().T
    return r / np.trace(r).real


def _random_turn(rng, d):
    q, r = np.linalg.qr(rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d)))
    return q * (np.diag(r) / abs(np.diag(r)))


def test_what_is_beyond_is_a_definite_amount_and_our_side_can_not_fetch_it():
    """F_all = F_ours + F_beyond + T I; whatever is done on our side, the thing holds at most F_ours + work brought in."""
    rng = np.random.default_rng(3)
    for _ in range(25):
        temp = rng.uniform(0.3, 3.0)
        e_thing, e_rest, e_far = rng.uniform(0, 2, 2), rng.uniform(0, 2, 3), rng.uniform(0, 2, 4)
        ours = np.add.outer(e_thing, e_rest).ravel()
        rho = _random_state(rng, 24, rng.integers(1, 6))
        whole, f_ours, f_far, tie = lt.split(rho, ours, e_far, temp)
        assert whole == pytest.approx(f_ours + f_far + tie, rel=1e-10)
        assert min(f_ours, f_far, tie) > 0.0
        a = lt.keep_first(rho, 6, 4)
        assert np.allclose(a, sum(rho[k::4, k::4] for k in range(4)), rtol=0, atol=1e-14)
        for _ in range(10):
            u = _random_turn(rng, 6)
            b = u @ a @ u.conj().T
            work = float(np.sum(np.diag(b - a).real * ours))
            f_thing = lt.usable(lt.keep_first(b, 2, 3), e_thing, temp)
            assert f_thing <= f_ours + work + 1e-10
            # nothing done here changes what is beyond
            both = np.kron(u, np.eye(4)) @ rho @ np.kron(u, np.eye(4)).conj().T
            assert lt.split(both, ours, e_far, temp)[2:] == pytest.approx((f_far, tie), rel=1e-9)
    # direct check of the usable energy: a level pair wholly in its upper state
    assert lt.usable(np.diag([0.0, 1.0]), [0.0, 1.0], 0.5) == pytest.approx(1.0 + 0.5 * log(1 + np.exp(-2.0)), rel=1e-12)


def test_turning_all_of_ours_brings_back_the_square_of_what_is_left():
    """A share h beyond the door: (1 - h)^2 comes home; the gap closes as the door gets thin beside what passes it."""
    gaps = []
    for touch, sites in ((0.4, 400), (0.2, 500), (0.1, 700)):
        line = lt.Line(sites=sites, touch=touch, door=100)
        t = brentq(lambda t: line.back(t)[0] - 0.5, 40.0, 150.0)
        # what leaves runs at 2 sites per unit time, and the thing loses its energy at rate 2 touch^2
        if touch < 0.15:
            assert t == pytest.approx(50.0 + log(2.0) / (2.0 * touch**2), rel=0.03)
        h, home, best = line.back(t)
        assert best == pytest.approx(1.0 - h, abs=1e-12)
        assert home < best
        gaps.append(abs(home - (1.0 - h) ** 2))
    assert gaps[0] > 1.7 * gaps[1] > 1.7 * 1.7 * gaps[2]
    assert gaps[2] < 0.01
    line = lt.Line()
    assert line.back(30.0)[1] == pytest.approx(1.0, abs=1e-9)  # nothing beyond yet: all comes back
    assert line.back(120.0)[1] < 1e-4


def _fly(space, a_leave, a_turn, a_end):
    """Second route: follow the light in ordinary time; distance x now-lengths, dx/dt = +-1/a, da/dt = a H."""
    def out(t, y):
        return [y[0] * space.rate(y[0]), 1.0 / y[0]]

    def back(t, y):
        return [y[0] * space.rate(y[0]), -1.0 / y[0]]

    turn = lambda t, y: y[0] - a_turn  # noqa: E731
    turn.terminal = True
    one = solve_ivp(out, (0, 1e4), [a_leave, 0.0], events=turn, rtol=1e-11, atol=1e-13)
    here = lambda t, y: y[1]  # noqa: E731
    here.terminal = True
    end = lambda t, y: y[0] - a_end  # noqa: E731
    end.terminal = True
    two = solve_ivp(back, (0, 1e4), one.y[:, -1], events=(here, end), rtol=1e-11, atol=1e-13)
    return float(one.t[-1]), float(two.t[-1]), float(two.y[0, -1]), float(two.y[1, -1])


def test_the_last_mirror_against_light_followed_step_by_step():
    s = lt.Space()
    last = s.last_turn(1.0)
    t_turn, _, _, left = _fly(s, 1.0, last * 0.98, 1e7)
    assert left == pytest.approx(0.0, abs=1e-6)  # home
    _, _, size, left = _fly(s, 1.0, last * 1.02, 1e7)
    assert size == pytest.approx(1e7, rel=1e-6) and left > 0.1  # for ever on its way
    for a_leave, a_turn in ((1.0, 1.3), (0.5, 0.9), (1.5, 2.0)):
        t1, t2, size, _ = _fly(s, a_leave, a_turn, 1e7)
        assert s.home(a_leave, a_turn) == pytest.approx(size, rel=1e-7)
        assert s.share_home(a_leave, a_turn) == pytest.approx(a_leave / size, rel=1e-7)
        assert s.age(a_turn) - s.age(a_leave) == pytest.approx(t1, rel=1e-7)


def test_only_dark_energy_shuts_the_door():
    """Dark energy only: ln2/H, share 1 - 2x. Matter only: never shut, and the share falls as (2 (1 + 3 H t/2)^(1/3) - 1)^-2."""
    d = lt.Space(matter=1e-10, light=0.0)
    assert (d.age(d.last_turn(1.0)) - d.age(1.0)) * d.h0 == pytest.approx(log(2.0), rel=1e-7)
    for x in (0.1, 0.25, 0.45):  # distance of the mirror in units c/H
        assert d.share_home(1.0, 1.0 / (1.0 - x)) == pytest.approx(1.0 - 2.0 * x, rel=1e-7)
    m = lt.Space(matter=1.0, light=0.0, dark=0.0)
    assert m.last_turn(1.0) == inf
    for t in (1.0, 30.0, 1000.0):
        want = (2.0 * (1.0 + 1.5 * m.h0 * t) ** (1.0 / 3.0) - 1.0) ** -2
        assert m.share_home(1.0, m.size_after(t)) == pytest.approx(want, rel=1e-6)
    # light only: age 1/(2 H), reach 1/H
    g = lt.Space(matter=0.0, light=1.0, dark=0.0)
    assert (g.age(1.0) * g.h0, g.reach(0.0, 1.0) * g.h0) == pytest.approx((0.5, 1.0), rel=1e-8)
    # the less dark energy, the later the last turn, without end
    waits = []
    for dark in (0.5, 0.05, 0.005):
        s = lt.Space(matter=1.0 - dark, light=0.0, dark=dark)
        waits.append((s.age(s.last_turn(1.0)) - s.age(1.0)) * s.h0)
    assert waits[0] < waits[1] < waits[2] and waits[2] > 5.0 * waits[0]


def test_dates_for_our_space():
    s = lt.Space()
    now = s.age(1.0)
    assert s.rate(1.0) == pytest.approx(s.h0, rel=1e-12)
    assert s.home(1.0, s.last_turn(1.0) * 1.01) == inf and s.share_home(1.0, 50.0) == 0.0
    assert now == pytest.approx(13.79, abs=0.02)
    assert s.age(s.last_turn(1.0)) - now == pytest.approx(11.90, abs=0.01)
    assert s.reach(1.0, s.last_turn(1.0)) == pytest.approx(8.34, abs=0.01)
    old = s.oldest_still_turnable()
    assert now - s.age(old) == pytest.approx(10.30, abs=0.01)
    assert s.last_turn(old) == pytest.approx(1.0, rel=1e-6)  # the same rule read the other way
    assert s.age(s.last_turn(s.size_after(-4.57))) - now == pytest.approx(7.01, abs=0.01)
    assert s.share_home(1.0, s.size_after(0.5)) == pytest.approx(0.933, abs=0.001)
    assert s.share_home(1.0, s.size_after(4.63)) == pytest.approx(0.5, abs=0.001)
    assert s.share_home(1.0, s.last_turn(1.0) * 0.999) < 0.002


def _falls_in(r0, angle):
    """Second route: follow one ray outside a hole; angle from straight outward, measured by the one who holds the lamp."""
    f = 1.0 - 2.0 / r0
    b = r0 * sin(angle) / sqrt(f)
    if b < 1e-12:
        return angle > pi / 2
    u0 = 1.0 / r0
    slope = 1.0 / b**2 - u0**2 * (1.0 - 2.0 * u0)
    up = -sqrt(max(slope, 0.0)) if angle < pi / 2 else sqrt(max(slope, 0.0))
    hole = lambda p, y: y[0] - 0.5  # noqa: E731
    away = lambda p, y: y[0] - 1e-6  # noqa: E731
    hole.terminal = away.terminal = True
    run = solve_ivp(lambda p, y: [y[1], 3.0 * y[0] ** 2 - y[0]], (0, 200), [u0, up], events=(hole, away), rtol=1e-10, atol=1e-12)
    return len(run.t_events[0]) > 0


def test_share_that_falls_into_a_hole_against_rays_followed_one_by_one():
    for r in (2.4, 4.0, 6.0, 10.0, 30.0):
        lo, hi = 0.0, pi  # straight outward escapes, straight inward falls
        for _ in range(26):
            mid = 0.5 * (lo + hi)
            lo, hi = (lo, mid) if _falls_in(r, mid) else (mid, hi)
        falls = (1.0 + np.cos(hi)) / 2.0
        assert lt.share_into_hole(r) == pytest.approx(falls, rel=1e-5)
    assert lt.share_into_hole(3.0) == pytest.approx(0.5, rel=1e-9)
    assert lt.share_into_hole(2.0 + 1e-9) == pytest.approx(1.0, abs=1e-6)
    assert lt.share_into_hole(1e4) * 1e8 == pytest.approx(27.0 / 4.0, rel=1e-3)
