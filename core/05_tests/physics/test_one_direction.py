"""Physics tests for wave OD1 (core): what the common direction of the fall of usable energy rests on."""

import sys
from math import exp, log
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_one_direction as od  # noqa: E402

pytestmark = pytest.mark.physics

FULL2, FULL3 = 4 * log(2.0), 6 * log(2.0)  # F/kT of a cloud in one cell of a 4x4 and of an 8x8 grid


def test_the_joint_motion_runs_back_exactly_and_is_the_cat_map_with_a_push():
    rng = np.random.default_rng(0)
    s = [od.anywhere(rng, 2000) for _ in range(3)]
    for touch in (0.0, 1e-6, 0.3):
        back = od.run(od.run(s, 25, touch), -25, touch)
        assert all(np.array_equal(u, v) for a, b in zip(s, back) for u, v in zip(a, b))
    # one step against the law written out with ordinary numbers
    x = [np.asarray(t[0], float) / od.SIZE for t in s]
    p = [np.asarray(t[1], float) / od.SIZE for t in s]
    X = [(a + b) % 1 for a, b in zip(x, p)]
    P = [(a + 2 * b) % 1 for a, b in zip(x, p)]
    k01, k12 = (0.05 * np.sin(2 * np.pi * (X[j] - X[i])) for i, j in ((0, 1), (1, 2)))
    P = [P[0] + k01, P[1] - k01 + k12, P[2] - k12]
    for t, a, b in zip(od.step(s, 0.05), X, P):
        for got, want in ((t[0], a), (t[1], b)):
            d = (got / od.SIZE - want + 0.5) % 1 - 0.5
            assert np.abs(d).max() < 1e-12


def test_a_touch_spoils_the_rise_and_never_the_fall():
    free = od.set_at_one_time(12, 0.0)
    assert free[0, 0] == pytest.approx(FULL3, rel=1e-12) and free[-1, 1] == pytest.approx(FULL3, rel=1e-12)
    assert np.allclose(free[:, 0], free[::-1, 1], atol=0.02)  # the two ways are mirror images
    for touch in (1e-9, 1e-6, 1e-3):
        r = od.set_at_one_time(12, touch)
        assert np.allclose(r[:, 0], free[:, 0], atol=0.02)
    assert od.set_at_one_time(12, 1e-9)[-1, 1] > 0.99 * FULL3
    assert od.set_at_one_time(12, 1e-3)[-1, 1] < 0.01


def test_how_long_a_rise_can_be_and_still_arrive():
    """Half of F arrives at n = ln(cell/e)/lam: slope exactly one step per factor exp(lam) of the touch."""
    assert od.RATE == pytest.approx(log(max(abs(np.linalg.eigvals([[1, 1], [1, 2]])))), rel=1e-12)
    half = []
    for touch in (1e-9, 1e-6, 1e-3):
        n0 = int(od.longest_rise(touch))
        f = [od.set_at_one_time(k, touch, n=8000)[-1, 1] / FULL3 for k in range(max(1, n0 - 3), n0 + 6)]
        k = next(i for i, v in enumerate(f) if v < 0.5)
        half.append(max(1, n0 - 3) + k - 1 + (f[k - 1] - 0.5) / (f[k - 1] - f[k]))
        assert abs(half[-1] - od.longest_rise(touch)) < 2.0  # the law gives the slope; the place of the half is good to a step or two
    for a, b in zip(half, half[1:]):
        assert a - b == pytest.approx(log(1e3) / od.RATE, abs=0.35)


@pytest.mark.parametrize("touch", [0.0, 0.1, 0.3])
def test_states_with_both_ways_exist_and_are_not_fewer(touch):
    s, share = od.set_at_two_times(12, touch)
    assert share * 256 == pytest.approx(1.0, abs=0.015)  # v^2, v = 1/16; sampling error 0.4 %
    r = od.follow(s, 12, touch)
    assert r[0, 0] == pytest.approx(FULL2, rel=1e-12) and r[-1, 1] == pytest.approx(FULL2, rel=1e-12)
    assert r[6:, 0].max() < 0.03 and r[:7, 1].max() < 0.03
    assert np.all(np.diff(r[:4, 0]) < 0) and np.all(np.diff(r[-4:, 1]) > 0)
    if touch:
        assert r[2, 0] < 0.8 * 0.524 and r[-3, 1] < 0.8 * 0.524  # the touch hastens both, it does not turn either


def test_all_patterns_of_direction_are_equally_many():
    for touch in (0.0, 0.1):
        shares = od.pattern_shares(12, touch)
        assert len(shares) == 8
        assert np.allclose(shares * 64, 1.0, atol=0.03)  # v^3, v = 1/4; sampling error 0.55 %
    # with a strong touch and too little time to mix, opposite pairs are fewer; the difference dies out
    assert od.set_at_two_times(2, 0.3)[1] * 256 < 0.85
    assert od.set_at_two_times(6, 0.3)[1] * 256 == pytest.approx(1.0, abs=0.015)
    assert (shares[0] + shares[-1]) / shares.sum() == pytest.approx(od.chance_all_agree(3), abs=0.01)
    assert od.chance_all_agree(1) == 1.0 and od.chance_all_agree(100) == pytest.approx(1.6e-30, rel=0.02)


def test_given_one_start_for_all_a_reverse_is_luck():
    for touch in (0.0, 0.1):
        c = od.chance_of_a_reverse(12, touch)
        assert c == pytest.approx(exp(-FULL2), rel=0.02)  # v = exp(-F/kT)


def test_a_push_from_outside_takes_the_start_that_lies_ahead():
    s, _ = od.set_at_two_times(16, 0.1)
    mid = od.run(s, 8, 0.1)
    bad = [od.nudge(t, 1e-3, i) for i, t in enumerate(mid)]
    on, off = od.run(mid, 8, 0.1), od.run(bad, 8, 0.1)
    assert od.usable(on[1], 2) == pytest.approx(FULL2, rel=1e-12) and od.usable(off[1], 2) < 0.02
    assert od.usable(on[0], 2) < 0.01 and od.usable(off[0], 2) < 0.01  # A runs down either way
    assert od.usable(od.run(mid, -8, 0.1)[0], 2) == pytest.approx(FULL2, rel=1e-12)
    assert od.usable(od.run(bad, -8, 0.1)[0], 2) < 0.02  # only its way back is lost
