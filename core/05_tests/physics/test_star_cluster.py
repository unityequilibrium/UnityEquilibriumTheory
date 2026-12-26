"""Physics tests for wave GC1 (core/03_lanes/persistence/uet_star_cluster.py)."""

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_star_cluster as gc  # noqa: E402

pytestmark = pytest.mark.physics


def none(rho, T):
    return 0 * rho


def power(A, p, q):
    return lambda rho, T: A * rho**p * T**q


@lru_cache(None)
def alone(n, tol):
    return gc.evolve(none, 40, n=n, tol=tol)[0]


@lru_cache(None)
def fed(A, p, q, until=60):
    return gc.evolve(power(A, p, q), until, tol=0.01)


def test_start_is_a_plummer_ball_in_balance():
    """Energy -1/4 and pressure against weight: the found radii agree with the closed form."""
    err = []
    for n in (40, 80, 160):
        m, r, T = gc.plummer(n)
        K = T / (np.diff(m) / (gc.FOUR_PI / 3 * np.diff(r**3))) ** (2 / 3)
        r2 = gc.settle(m, r, K)
        U, W = gc.look(m, r2, K)[2:4]
        assert U / -W == pytest.approx(0.5, abs=1e-9)
        w = (m[1:] > 0.01) & (m[1:] < 0.9)
        err.append(np.abs(r2[1:][w] / r[1:][w] - 1).max())
    assert err[0] > err[1] > err[2] and err[2] < 0.01
    assert U + W == pytest.approx(-0.25, rel=0.03)


def test_energy_is_kept_and_the_error_shrinks_with_the_step():
    drift = [abs(alone(80, tol)[-1, 4] - alone(80, tol)[0, 4]) for tol in (0.02, 0.01, 0.005)]
    assert drift[0] / drift[1] == pytest.approx(2, rel=0.25) and drift[1] / drift[2] == pytest.approx(2, rel=0.25)
    assert drift[2] < 0.002 * 0.25


def test_unfed_middle_collapses_at_a_time_that_does_not_depend_on_the_grid():
    t = [alone(n, 0.005)[-1, 0] for n in (40, 80, 160)]
    assert max(t) - min(t) < 0.03 * t[1]
    assert 14 < t[1] < 17                      # field: about 16 for this ball
    o = alone(80, 0.005)
    assert o[-1, 2] > 5 * o[0, 2]              # hotter, with nothing coming in
    assert o[-1, 4] == pytest.approx(o[0, 4], rel=0.002)


def test_collapse_has_the_known_shape():
    """Lynden-Bell and Eggleton: density ~ r^-2.21, so central T ~ density^((2.21 - 2)/2.21)."""
    s = []
    for n in (40, 80, 160):
        o = alone(n, 0.005)
        w = (o[:, 1] > 1e4) & (o[:, 1] < 1e8)
        s.append(np.polyfit(np.log(o[w, 1]), np.log(o[w, 2]), 1)[0])
    assert s[0] > s[1] > s[2]
    assert s[2] == pytest.approx(0.21 / 2.21, rel=0.08)


SOURCES = [(1e-8, 2, -3.5), (1e-7, 2, -3.5), (1e-6, 2, -3.5), (1e-5, 2, -3.5), (1e-4, 2, -3.5), (1e-4, 2, 0), (1e-6, 3, 0)]


def test_the_need_and_not_the_source_sets_what_is_burnt():
    z = np.array([gc.need(fed(*s)[0], 25, 60) for s in SOURCES])
    assert z.min() > 0.06 and z.max() < 0.085
    assert np.abs(z / 0.0926 - 1).max() < 0.35          # Henon 1965, another method (Fokker-Planck)
    dens = [np.median(fed(*s)[0][-50:, 1]) for s in SOURCES[2:5]]
    assert dens[0] > 2 * dens[1] > 4 * dens[2]             # a weaker source is met by a denser middle


def test_weak_sources_give_in_bursts_with_the_same_sum():
    calm, wild = fed(1e-5, 2, -3.5)[0], fed(1e-8, 2, -3.5)[0]
    late = lambda o: o[o[:, 0] > 25, 5]
    assert late(wild).max() / np.median(late(wild)) > 20 and late(calm).max() / np.median(late(calm)) < 3
    got = [np.interp(60, o[:, 0], o[:, 6]) for o in (calm, wild)]
    assert got[1] == pytest.approx(got[0], rel=0.1)


def test_books_close_while_fed():
    for s in SOURCES[2:]:
        o = fed(*s)[0]
        assert o[-1, 4] - o[0, 4] == pytest.approx(o[-1, 6], abs=0.002)


def test_middle_is_fed_what_it_loses_and_goes_on_losing_after_the_cut():
    o, (m, r, K) = fed(1e-5, 2, -3.5)
    rho, T = gc.look(m, r, K)[:2]
    flow = gc.leak(m, r, rho, T) * (T[:-1] - T[1:])
    assert 0.8 < flow.max() / o[-1, 5] < 1.0                # nearly all goes out through the edge of the middle
    cut = gc.evolve(none, 60, tol=0.005, start=(m, r, K))[0]
    now = gc.relax_time(o[-1, 3]) / gc.relax_time(fed(1e-5, 2, -3.5)[0][0, 3])
    assert cut[-1, 1] > 1e8 and cut[-1, 0] < 1              # own clock: less than one relaxation time to the end
    assert cut[-1, 4] == pytest.approx(cut[0, 4], rel=2e-3)    # the whole lost nothing
    assert cut[5, 2] > cut[0, 2] * 0.99 and cut[-1, 2] > 3 * cut[0, 2] and now > 1


def test_feeding_spreads_the_cluster():
    o = gc.evolve(power(1e-5, 2, -3.5), 200, tol=0.01)[0]
    w = o[:, 0] > 40
    x = o[w, 3] ** 1.5
    line = np.polyfit(o[w, 0], x, 1)
    assert np.abs(np.polyval(line, o[w, 0]) / x - 1).max() < 0.03 and line[0] > 0
    assert o[-1, 6] < 0.25 < o[-1, 6] + 0.06                 # never needs more than |E| at the start


def test_middle_loses_use_while_it_heats():
    """F against heat given away, step by step, with E = -3T/2 and disorder q/T inside."""
    rng = np.random.default_rng(3)
    for T0, up in zip(rng.uniform(0.2, 2, 20), rng.uniform(1.5, 8, 20)):
        T = np.linspace(T0, up * T0, 200001)
        heat = 1.5 * np.diff(T)                              # each step up in T gives this much away
        mid = (T[1:] + T[:-1]) / 2
        assert gc.middle_usable(T[-1], T0) - gc.middle_usable(T0, T0) == pytest.approx(-np.sum((1 - T0 / mid) * heat), rel=1e-6)
        q = np.linspace(0.3 * T0, 3 * T0, 2701)
        assert q[np.argmax(gc.middle_usable(q, T0))] == pytest.approx(T0, rel=2e-3)


def test_pair_floor():
    """Low T0: Z near contact is T0/depth, so F = depth + T0 ln(T0/depth) - T0 ln(room^3/3)."""
    for T0 in (1e-3, 1e-4, 1e-5):
        known = 1 + T0 * np.log(T0) - T0 * np.log(1e18 / 3)
        assert gc.pair_usable(T0, 1, 1e6) == pytest.approx(known, abs=5 * T0**2)
    assert gc.pair_usable(1e3, 1, 1e3) == pytest.approx(0, abs=0.01)          # no depth to speak of: nothing to give


def test_numbers_of_one_cluster():
    c = gc.real_cluster(4e5, 0.5, 3)
    assert 0.05 < c["feed"] / gc.L_SUN < 0.5
    assert 300 < c["E"] / c["pair"] < 700
    assert c["sky"] / c["E"] < 1e-59
    t = 0.5 * gc.M_SUN * c["speed"] ** 2 / 3                       # k T of the stars' motion
    assert 0.97 < gc.pair_usable(t, 2 * c["pair"], 1e6) / (2 * c["pair"]) < 1
