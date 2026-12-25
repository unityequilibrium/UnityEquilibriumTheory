"""Wave PL1: where the premises of paper 1 stop holding. Module: 03_lanes/persistence/uet_premise_limits.py."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_foundation as fn  # noqa: E402
import uet_premise_limits as pl  # noqa: E402

pytestmark = pytest.mark.physics


def test_the_balance_with_a_dump_that_changes_temperature():
    # a warm body leaks to a dump whose temperature swings; F runs by leak burn plus the dump term
    rng = np.random.default_rng(1)
    for _ in range(20):
        C, g, m, a, w = rng.uniform(0.5, 3), rng.uniform(0.05, 1), rng.uniform(1, 3), rng.uniform(0.05, 0.4), rng.uniform(0.5, 3)
        dump, turn = lambda t: m * (1 + a * np.sin(w * t)), lambda t: m * a * w * np.cos(w * t)
        T1 = m * rng.uniform(0.7, 2)

        def f(t, y):
            T, T0 = y[0], dump(t)
            return [-g * (T - T0) / C, -g * (T - T0) ** 2 / T + pl.dump_term(T, T0, turn(t), C)]

        y = solve_ivp(f, (0, 6), [T1, pl.heat_store(T1, dump(0), C)], rtol=1e-10, atol=1e-12).y[:, -1]
        assert y[1] == pytest.approx(pl.heat_store(y[0], dump(6), C), rel=1e-6, abs=1e-8)


def test_a_cooler_night_makes_usable_energy_with_nothing_coming_in():
    C, day, night = 4186.0, 303.15, 293.15                               # one kilogram of water as warm as the day
    assert pl.heat_store(day, day, C) == 0
    assert pl.heat_store(day, night, C) == pytest.approx(C * 100 / (2 * night), rel=0.03) and 690 < pl.heat_store(day, night, C) < 720
    assert pl.dump_term(day, night, -1.0, C) > 0 > pl.dump_term(night, day, -1.0, C)     # a cold thing loses as the dump cools towards it


def test_flows_inside_a_group_cancel_only_with_the_road_counted():
    rng = np.random.default_rng(2)
    for _ in range(20):
        send, delay, dt, worn = rng.uniform(0, 3, 300), int(rng.integers(5, 60)), 0.01, rng.uniform(0, 0.3)
        a, b, on_road, burnt = pl.road(send, delay, dt, (50.0, 5.0), burn=(0.4, 0.7), worn=worn)
        t = np.arange(301) * dt
        assert np.allclose(a + b + on_road + burnt + 1.1 * t, 55.0)
        assert np.max(np.abs(a + b + burnt + 1.1 * t - 55.0)) > 0.02              # without the road the account does not close
        k = 200
        assert on_road[k] == pytest.approx((1 - worn) * send[k - delay:k].sum() * dt)


def test_supply_still_arrives_after_the_sender_has_stopped():
    send = np.where(np.arange(300) < 100, 2.0, 0.0)
    _, b, on_road, _ = pl.road(send, 50, 0.01, (2.0, 1.0))
    assert b[150] > b[100] and on_road[100] > 0 and on_road[150] == pytest.approx(0)


def test_a_body_can_end_with_energy_left_and_the_end_is_the_jam_formula():
    rng = np.random.default_rng(3)
    for _ in range(30):
        x, y, p = rng.uniform(1, 5), rng.uniform(5, 50), rng.uniform(1, 4)
        k = p * rng.uniform(0, 1.3)
        end, left = pl.inner_end(x, y, p, k)
        r = fn.run([x, y], lambda F, t: 0 * F, lambda F, t: np.array([p, 0.0]), lambda F, t: 0 * F,
                   lambda F, t: np.array([[0, 0], [k if F[0] < x or k < p else p, 0]], float), end / 4000, 4400)
        ends = np.nonzero(r["F"][:, 0] <= 0)[0][0] * end / 4000
        assert end <= (x + y) / p + 1e-12                                       # the upper limit of result 2 holds either way
        if left > 0.02 * y:
            assert ends == pytest.approx(end, rel=3e-3) and r["F"][-1, 1] == pytest.approx(left, abs=0.02 * y)
            assert k < p


def test_late_and_narrow_are_different_things():
    wide_but_late = fn.worked_case(K=1e9, news_age=15.0)
    narrow_but_prompt = fn.worked_case(K=2.0, news_age=0.0)
    assert not wide_but_late["says"]["a part ends while the total grows"] and narrow_but_prompt["says"]["a part ends while the total grows"]
    assert narrow_but_prompt["town ends"] == narrow_but_prompt["seen until"] == 10


def test_no_ray_field_carries_more_than_its_energy_density_times_c():
    # random directions and strengths: the flux through any plane is at most u c; a one-way beam reaches it, blackbody light gives a quarter
    rng = np.random.default_rng(4)
    for _ in range(50):
        d = rng.normal(size=(200, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        u = rng.exponential(size=200)
        assert abs((u * d[:, 0]).sum()) * pl.C_LIGHT <= pl.flux_limit(u.sum())
    assert pl.C_LIGHT * 1.0 == pl.flux_limit(1.0)
    a_rad, sigma, T = 7.565733e-16, 5.670374e-8, 5772.0
    assert sigma * T**4 == pytest.approx(pl.flux_limit(a_rad * T**4) / 4, rel=1e-5)


def test_the_seen_mix_is_the_present_mix_only_for_equal_weights():
    rng = np.random.default_rng(5)
    for _ in range(50):
        n, w = rng.uniform(0.1, 1, 4), rng.uniform(0.1, 10, 4)
        assert np.allclose(pl.seen(n, np.full(4, w[0])), n / n.sum())
        assert not np.allclose(pl.seen(n, w), n / n.sum(), atol=1e-3)
        back = pl.seen(n, w) / w
        assert np.allclose(back / back.sum(), n / n.sum())                  # with the weights known the present mix comes back


def test_reach_of_each_way_of_being_seen_by_placing_things_at_random():
    # things of two kinds spread evenly in a ball; count which pass the limit. The burn enters for own light only
    rng = np.random.default_rng(6)
    d = 10 * rng.uniform(0, 1, 2_000_000) ** (1 / 3)
    count = lambda flux: np.count_nonzero(flux > 1)
    own = count(16 / d**2) / count(4 / d**2)
    lit = count(16.0**2 / d**4) / count(4.0**2 / d**4)
    assert own == pytest.approx(pl.reach("own light", burn=4) / pl.reach("own light", burn=1), rel=0.03)
    assert lit == pytest.approx(pl.reach("lit", area=16) / pl.reach("lit", area=1), rel=0.03)
    M, b = 4.0, rng.uniform(0, 10, 2_000_000)                                # passing distances on the sky
    pull = np.count_nonzero(b < np.sqrt(M)) / np.count_nonzero(b < 1)
    assert pull == pytest.approx(pl.reach("pull", mass=M) / pl.reach("pull", mass=1), rel=0.03)
    assert all(pl.reach(k, burn=100) == pl.reach(k, burn=1) for k in ("lit", "pull"))


def test_surroundings_that_remember_give_back_but_the_whole_only_falls():
    par = (1.0, 1.05, 0.2)
    s = solve_ivp(pl.with_memory, (0, 80), [1, 0, 0, 0], args=(*par, 0.03), rtol=1e-10, atol=1e-12, t_eval=np.linspace(0, 80, 4000))
    mine, whole = pl.swing_energy(s.y, *par)
    assert np.max(mine - np.minimum.accumulate(mine)) > 0.3 * mine[0]         # the seen part regains much of what it lost
    assert np.all(np.diff(whole) <= 1e-9) and whole[-1] < 0.5 * whole[0]
