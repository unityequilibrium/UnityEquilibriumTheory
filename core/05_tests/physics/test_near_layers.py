"""Physics tests for wave NY1: layers whose speeds are close (uet_near_layers.py)."""

import importlib

import numpy as np
import pytest
from scipy.integrate import quad

pytestmark = pytest.mark.physics

ny = importlib.import_module("core.03_lanes.persistence.uet_near_layers")
ps = importlib.import_module("core.03_lanes.open_system.uet_pair_store")


def rate(t, p, last):
    """Mean rate over the last part of a run."""
    i = np.searchsorted(t, t[-1] - last)
    return (p[-1] - p[i]) / (t[-1] - t[i])


def test_held_or_slipping_by_running_the_equation():
    rng = np.random.default_rng(1)
    for _ in range(12):
        K, wl = rng.uniform(0.3, 1.5), rng.uniform(1, 3)
        for d in (rng.uniform(-0.9, 0.9) * K, rng.choice([-1, 1]) * rng.uniform(1.3, 3) * K):
            period = 2 * np.pi / abs(ny.slip(d, K)) if not ny.held(d, K) else 5.0
            t, p = ny.run([wl + d, wl], [[0, K], [0, 0]], rng.uniform(0, 6, 2), 60 + 4 * period, 0.02)
            phi = p[:, 0] - p[:, 1]
            assert rate(t, phi, 3 * period) == pytest.approx(ny.slip(d, K), abs=3e-3 * K)
            if ny.held(d, K):
                assert np.angle(np.exp(1j * (phi[-1] - ny.lead(d, K)))) == pytest.approx(0, abs=1e-6)


def test_the_edge_of_holding_is_where_a_rest_phase_exists():
    """Second route: a rest phase exists if and only if d - K sin(phi) changes sign over a turn."""
    x = np.linspace(0, 2 * np.pi, 100001)
    for K in (0.3, 1.0):
        for f in (-1.01, -0.99, 0.0, 0.99, 1.01, 1.1):
            v = f * K - K * np.sin(x)
            assert bool(ny.held(f * K, K)) == bool(v.min() <= 0 <= v.max()) == (ny.slip(f * K, K) == 0)


def test_slip_is_the_mean_over_one_turn():
    """Second route: time for one turn = integral of dphi / (d - K sin phi)."""
    for d, K in ((1.0, 0.9), (2.0, 0.5), (-1.5, 1.2)):
        turn = quad(lambda x: 1 / (d - K * np.sin(x)), 0, 2 * np.pi, epsabs=1e-12, limit=400)[0]
        assert 2 * np.pi / turn == pytest.approx(ny.slip(d, K), rel=1e-9)


def test_far_layers_fade_as_one_over_the_distance():
    K = 0.3
    d = np.array([3.0, 6.0, 12.0, 24.0])
    left = d - ny.slip(d, K)
    assert np.allclose(left, K**2 / (2 * d), rtol=6e-3)
    assert np.allclose(np.log2(left[:-1] / left[1:]), 1, atol=5e-3)


def test_pulls_of_one_rate_add_like_arrows():
    rng = np.random.default_rng(2)
    for _ in range(30):
        K, a, x = rng.uniform(0.1, 1, 4), rng.uniform(-np.pi, np.pi, 4), rng.uniform(0, 6)
        k, b = ny.joint_pull(K, a)
        assert (K * np.sin(a - x)).sum() == pytest.approx(k * np.sin(b - x), abs=1e-12)
    assert ny.joint_pull([0.7, 0.7], [0, np.pi])[0] < 1e-12
    k, b = ny.joint_pull([3.0, 1.0], [0.02, 0.0])                       # small disagreement: weights
    assert b == pytest.approx(0.02 * 3 / 4, rel=1e-3) and k == pytest.approx(4, rel=1e-3)


def test_two_that_pull_each_other_make_a_beat_of_neither():
    rng = np.random.default_rng(3)
    for _ in range(10):
        k1, k2, w1 = rng.uniform(0.1, 1, 3)
        for f in (0.8, 1.25):
            w2 = w1 + f * (k1 + k2)
            joined, common = ny.join(w1, w2, k1, k2)
            t, p = ny.run([w1, w2], [[0, k1], [k2, 0]], [0, 0], 150, 0.02)
            got = (rate(t, p[:, 0], 60), rate(t, p[:, 1], 60))
            assert joined == (f < 1) and (abs(got[0] - got[1]) < 1e-6) == joined
            if joined:
                assert got[0] == pytest.approx(common, abs=1e-6) and w1 < common < w2


def test_many_small_ones_carry_the_large_one():
    n, k, K, ws, wl = 6, 0.4, 1.0, 1.3, 1.0
    pull = np.zeros((n + 1, n + 1))
    pull[:n, n], pull[n, :n] = K, k
    t, p = ny.run([ws] * n + [wl], pull, np.linspace(0, 1, n + 1), 120, 0.02)
    want = ny.join(ws, wl, K, n * k)[1]
    assert rate(t, p[:, -1], 40) == pytest.approx(want, abs=1e-6)
    share = (want - wl) / (ws - wl)
    assert share == pytest.approx(n * k / (n * k + K)) and share > 0.5


def test_a_joined_pair_answers_as_one():
    w1, w2, k1, k2, K3 = 0.9, 1.3, 40.0, 25.0, 0.5
    W = ny.join(w1, w2, k1, k2)[1]
    for f in (0.97, 1.03):
        w3 = W + f * K3
        turn = 2 * np.pi / abs(ny.slip(W - w3, K3)) if f > 1 else 30.0                    # whole turns, or the mean is off
        t, p = ny.run([w1, w2, w3], [[0, k1, K3], [k2, 0, K3], [0, 0, 0]], [0, 0, 0], 160 + 3 * turn, 0.02)
        slipping = abs(rate(t, p[:, 0] - p[:, 2], 3 * turn))
        assert abs(p[-1, 0] - p[-1, 1]) < 0.02 and (slipping < 1e-6) == (f < 1)
        if f > 1:
            assert slipping == pytest.approx(abs(ny.slip(W - w3, K3)), rel=0.02)


def test_order_under_noise_and_the_store_of_the_boundary():
    for K, D in ((0.2, 1.0), (1.0, 1.0), (5.0, 0.5)):
        Z = quad(lambda x: np.exp(K / D * np.cos(x)), 0, 2 * np.pi)[0]
        r = quad(lambda x: np.cos(x) * np.exp(K / D * np.cos(x)) / Z, 0, 2 * np.pi)[0]
        got = ny.order(K, D)
        assert got[0] == pytest.approx(r, rel=1e-9)
        q = quad(lambda x: np.exp(K / D * np.cos(x)) / Z * np.log(2 * np.pi * np.exp(K / D * np.cos(x)) / Z), 0, 2 * np.pi)[0]
        assert got[1] == pytest.approx(q, rel=1e-8)
    assert ny.order(1e-6, 1.0)[1] < 1e-12
    assert ny.order(4e4, 1.0)[1] - ny.order(1e4, 1.0)[1] == pytest.approx(np.log(4) / 2, abs=1e-4)
    # by counting: spread the layer's phase evenly over a ring of m places; S_thing + S_layer - S_both of the joint table is the same I
    m = 240
    x = 2 * np.pi * np.arange(m) / m
    joint = np.exp(2.0 * np.cos(x[:, None] - x[None, :]))
    joint /= joint.sum()

    def S(p):
        return -(p * np.log(p)).sum()

    assert S(joint.sum(0)) + S(joint.sum(1)) - S(joint) == pytest.approx(ny.order(2.0, 1.0)[1], rel=1e-9)


def test_a_boundary_store_is_t_times_the_shared_information():
    """The same quantity as in C_PAIR_STORE, here for two two-state things that agree with probability (1 + c)/2."""
    c = 0.6
    p = np.array([(1 + c) / 4, (1 - c) / 4, (1 - c) / 4, (1 + c) / 4])
    I = np.log(2) - (-(1 + c) / 2 * np.log((1 + c) / 2) - (1 - c) / 2 * np.log((1 - c) / 2))
    assert ps.merged(np.diag(p).astype(complex), 3.0, (0, 1))[1] == pytest.approx(3.0 * I, rel=1e-12)
