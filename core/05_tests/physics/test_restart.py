"""Wave RS1: when what has ended can start again. Module: 03_lanes/persistence/uet_restart.py."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_restart as rs  # noqa: E402

pytestmark = pytest.mark.physics


def none(t):
    return 0.0


def cases(n, seed):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        p, K = rng.uniform(0.5, 2, 2)
        yield p * rng.uniform(1.5, 6), p, K, rng.uniform(0.05, 0.5), rng


def grows(F0, b, S, p, K):
    """Follow dF/dt from F0 by an independent integrator until it is nearly empty or ten times larger."""
    empty = lambda t, y: y[0] - 1e-3 * F0
    large = lambda t, y: y[0] - 10 * F0
    empty.terminal = large.terminal = True
    s = solve_ivp(lambda t, y: [S * b * y[0] / (y[0] + K) - p], (0, 1e6), [F0], events=[empty, large], rtol=1e-10, atol=1e-13)
    assert s.status == 1
    return len(s.t_events[1]) > 0


def test_it_keeps_going_only_above_the_threshold():
    for S, p, K, _, rng in cases(25, 1):
        b = rng.uniform(1.2 * p / S, 1)
        Fc = float(rs.least_push(b, S, p, K))
        assert rs.intake(Fc, b, S, K) == pytest.approx(p, rel=1e-12)
        assert grows(1.01 * Fc, b, S, p, K) and not grows(0.99 * Fc, b, S, p, K)
    # without a push nothing happens, although the supply around it is ten times the need
    F, _, on, taken, burnt, _ = rs.run(0, 1, none, none, 10, 1, 1, 0, 50, 0.01, 2000)
    assert F.max() == 0 and taken == burnt == 0 and not on.any()


def test_a_form_too_worn_cannot_be_started_by_any_push():
    for S, p, K, _, rng in cases(20, 2):
        b = 0.98 * p / S
        assert np.isinf(rs.least_push(b, S, p, K)) and np.isinf(rs.push_time(100 * p, b, S, p, K))
        assert not grows(1000 * K, b, S, p, K)
    assert np.isfinite(rs.least_push(np.array([0.3, 0.6]), 2, 1, 1)).tolist() == [False, True]


def test_time_allowed_by_waiting_and_then_pushing():
    """Wait with no energy, let the form wear, then give one push; found by bisection on the wait, against the formula."""
    for S, p, K, k, rng in cases(20, 3):
        E = K * rng.uniform(1.5, 20) / (S / p - 1)
        lo, hi = 0.0, np.log(S / p) / k
        for _ in range(12):
            mid = (lo + hi) / 2
            worn = solve_ivp(lambda t, y: -k * y, (0, mid), [1.0], rtol=1e-11, atol=1e-13).y[0, -1]
            lo, hi = (mid, hi) if grows(E, worn, S, p, K) else (lo, mid)
        assert lo == pytest.approx(rs.time_allowed(S, p, k, K, E), abs=2e-3 * np.log(S / p) / k)
        assert rs.time_allowed(S, p, k, K, E) < rs.time_allowed(S, p, k, K, 2 * E) < rs.time_allowed(S, p, k)
        # just inside the time a very large push is enough, just outside it is not
        t = rs.time_allowed(S, p, k)
        assert np.isfinite(rs.least_push(np.exp(-k * t * 0.999), S, p, K)) and np.isinf(rs.least_push(np.exp(-k * t * 1.001), S, p, K))


def test_stones_wait_for_ever_and_the_barely_fed_not_at_all():
    assert np.isinf(rs.time_allowed(3, 1, 0)) and rs.time_allowed(1, 1, 0.2) == 0 and rs.time_allowed(0.5, 1, 0) == 0
    assert rs.time_allowed(3, 1, 0.2, 1, 0.4) == 0          # push below the least push of a whole form, 1/2
    assert rs.time_allowed(3, 1, 0.2, 1, 0.6) > 0
    # half the wear, twice the time; McCullough and others 1999 use this rule: 5 min at 37 C, 17 percent of the rate at 15 C, 29 min
    assert rs.time_allowed(3, 1, 0.1) == pytest.approx(2 * rs.time_allowed(3, 1, 0.2))
    assert 5 * rs.time_allowed(3, 1, 0.17) / rs.time_allowed(3, 1, 1.0) == pytest.approx(29, abs=0.5)


def test_older_forms_need_a_larger_push():
    for S, p, K, k, rng in cases(20, 4):
        t = np.linspace(0, 0.99 * rs.time_allowed(S, p, k), 50)
        need = rs.least_push(np.exp(-k * t), S, p, K)
        assert (np.diff(need) > 0).all() and need[-1] > 20 * need[0] / (S / p)
        for ti, E in zip(t[1::12], need[1::12]):
            assert rs.time_allowed(S, p, k, K, E) == pytest.approx(ti, rel=1e-9)


def test_a_push_must_be_strong_not_only_long():
    for S, p, K, _, rng in cases(20, 5):
        b = rng.uniform(1.2 * p / S, 1)
        Fc = float(rs.least_push(b, S, p, K))
        u = p * np.array([1.001, 1.1, 1.5, 3, 10, 1e5])
        T = np.array([rs.push_time(x, b, S, p, K) for x in u])
        direct = [quad(lambda F: 1 / (x - p + S * b * F / (F + K)), 0, Fc, epsabs=0, epsrel=1e-11, limit=500)[0] for x in u]
        assert T == pytest.approx(np.array(direct), rel=1e-8)
        E = np.array([rs.push_energy(x, b, S, p, K) for x in u])
        assert (np.diff(E) < 0).all() and (E > Fc).all() and E[-1] == pytest.approx(Fc, rel=1e-3)
        assert np.isinf(rs.push_time(p, b, S, p, K)) and np.isinf(rs.push_energy(0.5 * p, b, S, p, K))
    # a weak push for a very long time against a strong short one, in the full model
    weak = rs.run(0, 1, lambda t: 0.9, none, 3, 1, 1, 0, 50, 0.01, 20000)
    strong = rs.run(0, 1, lambda t: 3.0 if t < 0.5 else 0.0, none, 3, 1, 1, 0, 50, 0.01, 20000)
    assert weak[0].max() == 0 and weak[3] == pytest.approx(180, rel=1e-6)
    assert strong[0][-1] == pytest.approx(50) and 3 * 0.5 < 180


def test_repair_is_best_spent_at_the_edge():
    rng = np.random.default_rng(6)
    for _ in range(20):
        S, k, R, c = rng.uniform(1.5, 6), rng.uniform(0.05, 0.5), rng.uniform(0.2, 3), rng.uniform(0.5, 2)
        edge, best = 1 / S, rs.longest_wait(S, 1, k, R, c)

        def lasts(hold):
            b, left, t, dt = 1.0, R, 0.0, 0.002 / k
            while b > edge * (1 + 1e-9):
                r = 0.0
                if b <= hold * (1 + 1e-9) and left > 0:
                    r = min(k * b * dt, left / c)
                    left -= c * r
                b, t = b * np.exp(-k * dt) + r, t + dt
            return t

        whole, middle = lasts(1.0), lasts((1 + edge) / 2)
        assert whole == pytest.approx(rs.longest_wait(S, 1, k, R, c, 1.0), rel=0.01)
        assert middle == pytest.approx(rs.longest_wait(S, 1, k, R, c, (1 + edge) / 2), rel=0.01)
        assert np.log(S) / k < whole < middle < best
        # any other way of spending: random bursts never beat the limit
        b, left, t, dt = 1.0, R, 0.0, 0.01 / k
        while b > edge:
            r = min(rng.exponential(0.02) * (rng.random() < 0.3), left / c)
            left -= c * r
            b, t = b * np.exp(-k * dt) + r, t + dt
        assert t < best * 1.02
        assert (best - np.log(S) / k) == pytest.approx(S * (rs.longest_wait(S, 1, k, R, c, 1.0) - np.log(S) / k))


def test_the_last_of_a_group():
    rng = np.random.default_rng(7)
    for n in (1, 2, 5, 50):
        m = rng.exponential(1 / 0.3, (40000, n)).max(axis=1).mean()
        assert m == pytest.approx(rs.last_of_group(n, 0.3), rel=0.02)
    assert rs.last_of_group(10**4, 1) < 10


def test_balance_over_a_stop():
    """Run, starve, wait, start again: the account closes, and what was taken in covers the time running, not the age."""
    S, p, K, k, full, dt = 3.0, 1.0, 1.0, 0.02, 8.0, 0.005
    push = lambda t: 4.0 if 40 <= t < 41 else 0.0
    steps = 20000

    def law(F, b, t):
        return S if (t < 5 or t >= 40) else 0.0

    # supply around it switched off between 5 and 40
    F, b, on = [full], [1.0], []
    taken = burnt = spilt = 0.0
    for i in range(steps):
        t = i * dt
        f, bb, o, g, u, s = rs.run(F[-1], b[-1], lambda _: push(t), none, law(F[-1], b[-1], t), p, K, k if t < 41 else 0.0, full, dt, 1)
        F.append(f[-1]); b.append(bb[-1]); on.append(o[0])
        taken, burnt, spilt = taken + g, burnt + u, spilt + s
    F, on = np.array(F), np.array(on)
    ran, age = on.sum() * dt, steps * dt
    assert F.min() == 0 and F[-1] == pytest.approx(full)                     # it ended, and it is back where it was
    assert ran < 0.8 * age
    assert full + taken == pytest.approx(F[-1] + burnt + spilt, rel=1e-9)
    assert full + taken >= p * ran and burnt == pytest.approx(p * ran, rel=1e-3)
    assert full + taken - spilt < p * age                                      # counting the age would wrongly say more had come in
    assert taken - spilt == pytest.approx(burnt, rel=1e-9)                   # same F at both ends: all that stayed in was burnt


def test_steps_converge():
    S, p, K, F0, T = 3.0, 1.0, 1.0, 0.8, 4.0
    exact = solve_ivp(lambda t, y: [S * np.exp(-0.05 * t) * y[0] / (y[0] + K) - p], (0, T), [F0], rtol=1e-12, atol=1e-13).y[0, -1]
    err = [abs(rs.run(F0, 1, none, none, S, p, K, 0.05, 1e9, T / n, n)[0][-1] - exact) for n in (200, 400, 800, 1600)]
    order = np.log2(np.array(err[:-1]) / err[1:])
    assert order == pytest.approx(1, abs=0.05)
