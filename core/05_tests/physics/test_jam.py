"""Physics tests for wave JM1 (core/03_lanes/persistence/uet_jam.py): enough in total, but it does not arrive."""

import importlib
from math import inf, pi, sin

import numpy as np
import pytest
from scipy.integrate import solve_ivp

jam = importlib.import_module("core.03_lanes.persistence.uet_jam")
one = importlib.import_module("core.03_lanes.persistence.uet_one_store")

pytestmark = pytest.mark.physics


def _system(rng, n):
    S = rng.uniform(0, 2, n) * (rng.random(n) < 0.5)
    P = rng.uniform(0.1, 1.0, n)
    K = rng.uniform(0, 1, (n, n)) * (rng.random((n, n)) < 0.5)
    np.fill_diagonal(K, 0)
    return S, P, K


def test_every_part_condition_equals_existence_of_a_feeding_routing():
    """Listing every group (cuts) and solving for a routing (linear program) are independent routes to the same answer."""
    rng = np.random.default_rng(1)
    fed = jammed = poor = 0
    for _ in range(300):
        S, P, K = _system(rng, int(rng.integers(2, 7)))
        bad = jam.worst_part(S, P, K)[0]
        m = jam.best_worst_margin(S, P, K)
        assert abs(bad) > 1e-9 and (bad > 0) == (m < 0)
        fed += bad <= 0
        jammed += bad > 0 and S.sum() >= P.sum()
        poor += S.sum() < P.sum()
    assert min(fed, jammed, poor) > 20  # all three cases occur, also 'rich as a whole, starving in a part'


def test_no_routing_outlives_the_time_left_and_the_whole_gets_richer():
    rng = np.random.default_rng(2)
    seen = 0
    while seen < 25:
        S, P, K = _system(rng, 5)
        bad, A = jam.worst_part(S, P, K)
        if bad < 0.05 or S.sum() <= P.sum():
            continue
        seen += 1
        F = rng.uniform(0.5, 2.0, 5)
        limit = jam.time_left(F, S, P, K, A)
        w = rng.random((5, 5))
        for routing in (lambda F, t: K, lambda F, t: K * w, lambda F, t: 5 * np.maximum(F[:, None] - F[None, :], 0)):
            t, _, total = jam.first_death(F, S, P, K, routing, 1e-3, 2 * limit)
            assert t <= limit * (1 + 1e-9)
            assert total == pytest.approx(F.sum() + (S.sum() - P.sum()) * t, rel=1e-9) and total > F.sum()


def test_time_left_is_reached_by_the_best_routing():
    """One rich member, one behind a narrow path: full use of the path gives exactly F/(P - K)."""
    F, S, P, K = [1.0, 2.0], [5.0, 0.0], [1.0, 1.0], [[0, 0.6], [0, 0]]
    t, who, _ = jam.first_death(F, S, P, K, lambda F, t: np.array(K), 1e-3, 100)
    assert who == 1 and t == pytest.approx(2.0 / 0.4, rel=1e-9) == jam.time_left(F, S, P, K, (1,))
    # no path at all: the member lives on its own store, F/P; a path that covers the burn: it lasts
    assert jam.time_left(F, S, P, np.zeros((2, 2)), (1,)) == pytest.approx(2.0)
    assert jam.time_left(F, S, P, [[0, 1.0], [0, 0]], (1,)) == inf


def test_wide_paths_give_back_the_old_threshold_and_its_store_law():
    rng = np.random.default_rng(3)
    for _ in range(50):
        S, P, _ = _system(rng, 5)
        K = 1e3 * (1 - np.eye(5))
        assert jam.worst_part(S, P, K)[0] == pytest.approx(P.sum() - S.sum(), abs=1e-9) or S.sum() > P.sum()
        assert (jam.worst_part(S, P, K)[0] > 0) == (P.sum() > S.sum())
    # the same flow as the registered store law: linear sharing is a routing J_ij = k F_i / n
    F, k, R = rng.uniform(1, 2, 5), 0.3, 0.7
    J = np.repeat(k * F[:, None] / 5, 5, axis=1)
    mine = 0.4 * R - 0.2 + J.sum(0) - J.sum(1)
    assert mine == pytest.approx(one.flow(F, R, lambda x: 0.4 + 0 * x, lambda x: 0.2 + 0 * x, share=k), rel=1e-12)


@pytest.mark.parametrize("load", [0.3, 0.7, 0.95])
def test_a_push_past_the_threshold_jams_a_path_that_could_carry_the_load(load):
    K, top = 1.3, 2.0
    a = load * K
    low, high = jam.rest_points(a, K, top)
    assert low * high == pytest.approx(top**2, rel=1e-12)
    for q in (low, high):
        assert jam.clogging_flow(q, K, top) == pytest.approx(a, rel=1e-12)

    def end(q0):
        return solve_ivp(lambda t, q: a - jam.clogging_flow(q, K, top), (0, 400), [q0], rtol=1e-9, atol=1e-12).y[0, -1]

    lo, hi = low, 20 * high
    for _ in range(40):  # find the threshold from the motion alone
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if end(mid) < high else (lo, mid)
    assert lo == pytest.approx(high, rel=1e-3)
    assert end(0.0) == pytest.approx(low, rel=1e-6)


def test_the_margin_closes_as_the_load_nears_the_top():
    gap = [np.subtract(*jam.rest_points(x, 1.0, 1.0)[::-1]) for x in (0.5, 0.9, 0.99, 0.9999)]
    assert all(b < a for a, b in zip(gap, gap[1:])) and gap[-1] < 0.03


def test_paying_and_freezing_are_both_self_consistent_in_the_stated_band():
    rng = np.random.default_rng(4)
    n = 0
    for _ in range(4000):
        c, p, z, h, nu = rng.uniform(0, 2), rng.uniform(0.5, 2), rng.uniform(0.3, 2), rng.uniform(0, 1), rng.uniform(0, 3)
        both = jam.paid_share(0, c, p, z, h, nu) == 0 and jam.paid_share(1, c, p, z, h, nu) == 1
        assert both == jam.both_hold(c, p, z, h, nu)
        n += both
    assert n > 100


def test_old_news_makes_a_ripple_grow_exactly_above_one_half():
    for r in (0.2, 1.0, 7.0):
        assert jam.largest_gain(r, 0.499 / r) == pytest.approx(1.0, abs=1e-9)
        assert jam.largest_gain(r, 0.52 / r) > 1 + 1e-5
        assert jam.largest_gain(r, 1.0 / r) > 1.5
    w = np.linspace(0.01, 5, 50)  # closed form in the module docstring
    for x in w:
        assert jam.ripple_gain(x, 1.4, 0.6) ** 2 == pytest.approx(1.96 / (x * x + 1.96 - 2.8 * x * sin(0.6 * x)), rel=1e-10)


def _swing(ra, n=8, dt=0.02):
    """Swing of each store for a small ripple at the frequency of the largest gain, slope 1 at F0."""
    w = np.linspace(0.05, 3, 600)
    f = float(w[np.argmax([jam.ripple_gain(x, 1.0, ra) for x in w])])
    return f, jam.row(lambda F: F, 1.0, n, ra, lambda t: 1e-3 * sin(f * t), 400.0, dt)


def test_the_moving_row_shows_the_same_limit():
    f, s = _swing(0.8)
    assert np.all(np.diff(s) > 0)
    assert s[-1] / s[-2] == pytest.approx(jam.ripple_gain(f, 1.0, 0.8), rel=0.1)
    _, s = _swing(0.4)
    assert np.all(np.diff(s) < 0)


def test_one_store_alone_stays_steady_far_beyond_the_row_limit():
    kick = lambda t: 0.1 if t < 1 else 0.0
    late = lambda ra: jam.row(lambda F: F, 1.0, 1, ra, kick, 400, 0.02)[0]
    assert late(0.95 * jam.SINGLE_LIMIT) < 1.0 < 1e3 < late(1.2 * jam.SINGLE_LIMIT)
    assert jam.ROW_LIMIT < 1.0 < jam.SINGLE_LIMIT


def test_row_solver_converges_at_second_order():
    ref = _swing(0.8, 3, 0.0025)[1]
    err = [np.abs(_swing(0.8, 3, d)[1] - ref).max() for d in (0.08, 0.04, 0.02)]
    order = np.log2(np.array(err[:-1]) / np.array(err[1:]))
    assert np.all(order > 1.7)
