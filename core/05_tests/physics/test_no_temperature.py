"""Wave NT1: the premises for things without a temperature. Module: 03_lanes/persistence/uet_no_temperature.py."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_no_temperature as nt  # noqa: E402

pytestmark = pytest.mark.physics


def things(n, seed, levels=6):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        yield rng.dirichlet(np.ones(levels)), np.sort(rng.uniform(0, 4, levels)), rng.uniform(0.4, 2), rng


def speeds(rng, levels=6):
    a = rng.uniform(0.1, 1, (levels, levels))
    return a + a.T


def test_usable_energy_needs_no_temperature_of_the_thing():
    for q, e, T0, rng in things(25, 1):
        g = nt.thermal(e, T0)
        assert nt.usable(q, e, T0) == pytest.approx(T0 * np.sum(q * np.log(q / g)), rel=1e-10)
        assert nt.usable(g, e, T0) == pytest.approx(0, abs=1e-12) and nt.usable(q, e, T0) > 0
        # for a thing that does have a temperature it is the usual E - T0 S, less its value at rest
        T = rng.uniform(0.3, 5)
        h = nt.thermal(e, T)
        S = lambda p: -np.sum(p * np.log(p))
        assert nt.usable(h, e, T0) == pytest.approx((h - g) @ e - T0 * (S(h) - S(g)), rel=1e-9, abs=1e-12)


def test_most_work_reached_by_a_path():
    """Second route to F: shift the levels at once so that q is at rest, then move them back slowly touching T0. The work got tends to F."""
    q, e, T0, rng = next(things(1, 2, 4))
    got = []
    for steps in (100, 400, 1600):
        e1 = -T0 * np.log(q)
        work, p = q @ (e - e1), q
        path = np.linspace(0, 1, steps + 1)[:, None] * (e - e1) + e1
        for a, b in zip(path[:-1], path[1:]):
            work += nt.thermal(a, T0) @ (a - b)
        got.append(work)
    F = nt.usable(q, e, T0)
    miss = F - np.array(got)
    assert (miss > 0).all() and miss[-1] < 0.002 * F
    assert miss[:-1] / miss[1:] == pytest.approx(4, rel=0.05)


def test_an_average_temperature_gives_too_little():
    for q, e, T0, rng in things(25, 3):
        T = nt.average_temperature(q, e)
        h = nt.thermal(e, T)
        assert h @ e == pytest.approx(q @ e, rel=1e-9)
        assert nt.usable(h, e, T0) < nt.usable(q, e, T0)
    # least over all spreads of that energy, found without knowing the answer
    r = minimize(lambda x: nt.usable(np.exp(x) / np.exp(x).sum(), e, T0), np.log(q), method="SLSQP", options={"maxiter": 500, "ftol": 1e-13},
                 constraints={"type": "eq", "fun": lambda x: np.exp(x) @ e / np.exp(x).sum() - q @ e})
    assert np.exp(r.x) / np.exp(r.x).sum() == pytest.approx(h, abs=2e-4)
    # atoms pumped upwards: average temperature below zero, usable energy ordinary and finite
    up = np.array([0.1, 0.9])
    assert nt.average_temperature(up, [0, 1]) < 0 and 0 < nt.usable(up, [0, 1], 0.3) < 0.9 + 0.3 * np.log(1 + np.exp(-1 / 0.3)) + 1e-12


def test_wind_is_worth_far_more_than_its_warmth():
    E = nt.wind_usable(10.0)
    assert E == 50 and E / 718 == pytest.approx(0.0696, rel=1e-3)
    assert nt.warmth_usable(E, 300) == pytest.approx(50**2 / (2 * 718 * 300), rel=1e-3)
    assert 8000 < E / nt.warmth_usable(E, 300) < 9000
    # molecules of a wind: a shifted bell curve against the resting one gives v^2/2 by direct sum
    u, T0, v = np.linspace(-14, 15, 200001), 1.0, 1.3
    bell = lambda c: np.exp(-(u - c) ** 2 / (2 * T0)) / np.sqrt(2 * np.pi * T0)
    assert T0 * np.trapezoid(bell(v) * (np.log(bell(v)) - np.log(bell(0))), u) == pytest.approx(v * v / 2, rel=1e-9)


def test_balance_with_several_temperatures_around():
    for q, e, T0, rng in things(20, 4):
        parts = [(T0, speeds(rng)), (T0 * rng.uniform(1.1, 6), speeds(rng)), (T0 * rng.uniform(1.1, 6), speeds(rng))]

        def rhs(t, y):
            dq, intake, burn = nt.balance(y[:6], e, parts, T0)
            assert burn >= -1e-14
            return np.concatenate([dq, [intake, burn]])

        s = solve_ivp(rhs, (0, 1.5), np.concatenate([q, [0, 0]]), rtol=1e-10, atol=1e-12).y[:, -1]
        assert s[:6].sum() == pytest.approx(1)
        assert nt.usable(s[:6], e, T0) - nt.usable(q, e, T0) == pytest.approx(s[6] - s[7], abs=1e-8)


def test_one_temperature_around_only_ever_falls():
    for q, e, T0, rng in things(20, 5):
        dq, intake, burn = nt.balance(q, e, [(T0, speeds(rng))], T0)
        assert intake == 0 and burn > 0
        h = 1e-6
        rate = (nt.usable(q + h * dq, e, T0) - nt.usable(q - h * dq, e, T0)) / (2 * h)
        assert rate == pytest.approx(-burn, rel=1e-5)


def test_two_temperatures_feed_and_keep_burning_at_rest():
    rng = np.random.default_rng(6)
    e, cold, warm = np.sort(rng.uniform(0, 4, 6)), 0.7, 2.1
    parts = [(cold, speeds(rng)), (warm, speeds(rng))]
    s = solve_ivp(lambda t, q: nt.balance(q, e, parts, cold)[0], (0, 60), nt.thermal(e, cold), rtol=1e-11, atol=1e-13)
    q = s.y[:, -1]
    dq, intake, burn = nt.balance(q, e, parts, cold)
    assert np.abs(dq).max() < 1e-9 and nt.usable(q, e, cold) > 1e-3                    # it started with none
    assert intake == pytest.approx(burn, rel=1e-6) and burn > 0.01
    # measured against the warmer part the same rest looks fed by the cold one: heat goes out to it
    _, intake2, burn2 = nt.balance(q, e, parts, warm)
    assert intake2 == pytest.approx(burn2, rel=1e-6) and burn2 / burn == pytest.approx(warm / cold, rel=1e-6)


def test_without_a_dump_less_can_be_got():
    for q, e, T0, rng in things(25, 7):
        W = nt.without_dump(q, e)
        assert 0 <= W <= nt.usable(q, e, T0)
        best = max(q @ e - q[rng.permutation(6)] @ e for _ in range(3000))
        assert W - 0.02 * abs(W) - 1e-9 <= best <= W + 1e-12
    # a hot thing holds much and gives nothing without a dump
    e = np.arange(6.0)
    h = nt.thermal(e, 5.0)
    assert nt.without_dump(h, e) == pytest.approx(0, abs=1e-12) and nt.usable(h, e, 0.5) > 1


def test_thin_gas_with_two_temperatures():
    """Sort a grid of velocity cells: fullest cell to the slowest place."""
    T1, T2 = 1.0, 3.0
    exact = nt.two_way_gas_without_dump(T1, T2)
    miss = []
    for n in (40, 80, 160):
        x, y = (np.arange(n) + 0.5) / n * 6.5, (np.arange(n) + 0.5) / n * 11.0
        f = (np.exp(-x[:, None, None] ** 2 / (2 * T1) - x[None, :, None] ** 2 / (2 * T1) - y[None, None, :] ** 2 / (2 * T2))).ravel()
        E = ((x[:, None, None] ** 2 + x[None, :, None] ** 2 + y[None, None, :] ** 2) / 2).ravel()
        miss.append(nt.without_dump(f / f.sum(), E) / exact - 1)
    assert abs(miss[-1]) < 0.005 and abs(miss[-1]) < abs(miss[0])
    for a, b, T0 in np.random.default_rng(8).uniform(0.2, 4, (25, 3)):
        W, F = nt.two_way_gas_without_dump(a, b), nt.two_way_gas_usable(a, b, T0)
        assert -1e-12 <= W <= F
        m = (2 * a + b) / 3
        assert nt.two_way_gas_usable(m, m, T0) <= F
    same = (T1 * T1 * T2) ** (1 / 3)                      # with a dump at just that warmth nothing more is to be got
    assert nt.two_way_gas_usable(T1, T2, same) == pytest.approx(exact)


def test_light():
    # a red pointer of 1 mW whose colour is sharp to 1 MHz
    n, bright, lost = nt.beam(1e-3, 4.74e14, 1e6, 300)
    assert n == pytest.approx(3.18e9, rel=0.01) and bright == pytest.approx(7.2e13, rel=0.02) and 0 < lost < 1e-9
    # full sunlight against the known share of black-body light in flight, 1 - 4x/3 + x^4/3
    x = 300 / 5772
    full = nt.scattered_light_share(5772, 1.0, 300)
    assert full == pytest.approx(1 - 4 * x / 3 + x**4 / 3, abs=1e-6)
    cloud = nt.scattered_light_share(5772, nt.SUN_DILUTION, 300)
    shares = [nt.scattered_light_share(5772, d, 300) for d in (1e-1, 1e-2, 1e-3, 1e-4)]
    assert (np.diff(shares) < 0).all() and cloud < shares[-1] < full
    assert 0.70 < cloud < 0.80
    # thin light far above the surroundings: loss per photon k T0 (1 + ln 1/n), summed by hand on a grid
    y = np.linspace(1e-3, 30, 400001)
    m, m0 = nt.SUN_DILUTION / np.expm1(y), 1 / np.expm1(y / x)
    s = lambda k: (1 + k) * np.log(1 + k) - k * np.log(k)
    with np.errstate(all="ignore"):
        g = np.where(m > m0, (m - m0) * y - x * (s(m) - np.where(m0 > 0, s(m0), 0)), 0)
    by_hand = np.trapezoid(np.nan_to_num(g) * y * y, y) / (nt.SUN_DILUTION * np.pi**4 / 15)
    assert cloud == pytest.approx(by_hand, rel=2e-3)
    assert nt.light_disorder(2.5) == pytest.approx(s(2.5))


def test_disorder_counted_directly_replaces_burn_over_temperature():
    """Three users in a row, spreads without a temperature, each between two parts: the disorder they make adds up to the room there is."""
    rng = np.random.default_rng(9)
    T = np.array([4.0, 2.0, 1.0, 0.5])
    total, room = 0.0, 0.0
    for hot, cold in zip(T[:-1], T[1:]):
        e, parts = np.sort(rng.uniform(0, 4, 6)), [(hot, speeds(rng)), (cold, speeds(rng))]
        q = solve_ivp(lambda t, y: nt.balance(y, e, parts, cold)[0], (0, 80), np.ones(6) / 6, rtol=1e-11, atol=1e-13).y[:, -1]
        Q = nt.balance(q, e, [parts[0]], cold)[0] @ e                        # heat taken from the hot side
        made = nt.balance(q, e, parts, cold)[2] / cold / Q                   # per unit of heat handed down
        far = max(abs(np.log(q[1:] / q[:-1]) + np.diff(e) / nt.average_temperature(q, e)))
        assert far > 0.02 and made == pytest.approx(1 / cold - 1 / hot, rel=1e-6)
        total += made
    assert total == pytest.approx(1 / T[-1] - 1 / T[0], rel=1e-6)
