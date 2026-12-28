"""Physics tests for wave WB1: what premise 1 stands on, and what must be turned back for usable energy to return."""

import importlib.util
from math import exp, log, pi
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics

_P = Path(__file__).resolve().parents[2] / "03_lanes" / "persistence" / "uet_way_back.py"
_S = importlib.util.spec_from_file_location("uet_way_back", _P)
wb = importlib.util.module_from_spec(_S)
_S.loader.exec_module(wb)


def test_nothing_usable_is_lost_from_the_whole():
    """F_S + F_B + T I + <V> is kept to rounding from any start, related or not, for 24 random cases; each part of it moves."""
    rng = np.random.default_rng(3)
    for _ in range(24):
        n = int(rng.integers(3, 30))
        a = wb.Touch(n=n, gamma=rng.uniform(0.02, 0.3), band=rng.uniform(0.4, 1.8), temp=rng.uniform(0.3, 3.0))
        z = rng.normal(size=(n + 1, n + 4)) + 1j * rng.normal(size=(n + 1, n + 4))
        s = rng.normal(size=n + 1) + 1j * rng.normal(size=n + 1), z @ z.conj().T / n
        l0 = np.array(a.ledger(s))
        l1 = np.array(a.ledger(a.run(s, rng.uniform(1.0, 60.0))))
        assert abs(l0.sum() - l1.sum()) < 1e-9 * abs(l0.sum())
        assert l0[:3].min() > 0.0 and l1[:3].min() > 0.0
        assert np.abs(l1 - l0).max() > 1e-3 * abs(l0.sum())


def test_same_ledger_by_counting_states():
    """Second route without the model: a thing and surroundings with a few levels, moved by any reshuffling of joint states of equal
    energy. T D(p || Gibbs) of the whole is kept, and equals F_S + F_B + T I taken from the shares themselves."""
    rng = np.random.default_rng(5)

    def d(p, q):
        k = p > 0
        return float(np.sum(p[k] * np.log(p[k] / q[k])))

    es, eb, temp = np.arange(3), np.arange(5), 0.8
    gs, gb = (np.exp(-e / temp) / np.exp(-e / temp).sum() for e in (es, eb))
    total = np.add.outer(es, eb).ravel()
    for _ in range(25):
        ps = rng.dirichlet(np.ones(3))
        p = np.outer(ps, gb).ravel()
        perm = np.arange(15)
        for e in set(total):
            i = np.flatnonzero(total == e)
            perm[i] = rng.permutation(i)
        q = p[perm].reshape(3, 5)
        qs, qb = q.sum(1), q.sum(0)
        parts = d(qs, gs) + d(qb, gb) + d(q.ravel(), np.outer(qs, qb).ravel())
        assert parts == pytest.approx(d(ps, gs), rel=1e-12)
        assert d(qs, gs) <= d(ps, gs) + 1e-12


def test_it_falls_on_both_sides_of_the_start():
    """From surroundings at rest and unrelated, F(-t) = F(t); it falls as exp(-gamma t) for a push, against the open-system law."""
    a = wb.Touch(n=150, gamma=0.1)
    s = a.start(push=3.0, warm=4.0)
    f0 = a.ledger(s)
    assert f0[0] == pytest.approx(9.0 + 4.0 - 1.0 - log(4.0), rel=1e-12)
    assert max(abs(v) for v in f0[1:]) < 1e-10
    last = f0[0]
    for t in (4.0, 8.0, 16.0, 32.0):
        up, down = a.ledger(a.run(s, t)), a.ledger(a.run(s, -t))
        assert up == pytest.approx(down, abs=1e-9)
        assert up[0] < last
        last = up[0]
    cold = a.start(push=5.0, warm=1.0)
    for t in (10.0, 20.0, 30.0):
        assert a.ledger(a.run(cold, t))[0] == pytest.approx(25.0 * exp(-a.gamma * t), rel=0.08)
    assert a.stays([7.0, 13.0]) == pytest.approx([abs(a.u(t)[0, 0]) ** 2 for t in (7.0, 13.0)], rel=1e-10)
    one = np.eye(151)[0].astype(complex)
    assert np.allclose(a.spread(one, 7.0), a.u(7.0)[:, 0], atol=1e-12)


def test_turned_round_it_climbs_back():
    """All motion turned at t: F climbs the same curve back to its first value, paid by what had gone out, then falls again."""
    a = wb.Touch()
    s = a.start(warm=4.0)
    mid = a.run(s, 20.0)
    turned = a.turn(mid)
    here = a.ledger(turned)
    assert here == pytest.approx(a.ledger(mid), abs=1e-10)
    for t in (5.0, 10.0, 15.0, 20.0):
        assert a.ledger(a.run(turned, t))[0] == pytest.approx(a.ledger(a.run(s, 20.0 - t))[0], rel=1e-9)
    gain = a.ledger(a.run(turned, 20.0))[0] - here[0]
    assert 9.0 < gain == pytest.approx(here[1] + here[2] + here[3], rel=1e-9)
    assert a.ledger(a.run(turned, 25.0))[0] < here[0] + gain - 3.0


def test_everything_touched_must_come_back():
    """The amplitude returned is the energy share turned, so the energy returned is its square; the thing alone brings nothing."""
    a = wb.Touch(n=400)
    assert a.returned(60.0, 0.0)[1] < 1e-4
    assert a.returned(60.0, 1.0) == pytest.approx((1.0, 1.0), rel=1e-9)
    for f in (0.25, 0.5, 0.9):
        got = np.array([a.returned(60.0, f, seed) for seed in range(60)])
        assert got[:, 0].mean() == pytest.approx(f, abs=0.015)
        # the last mode picked overshoots f a little, so compare with the share really turned
        assert got[:, 1].mean() == pytest.approx((got[:, 0] ** 2).mean(), abs=0.01)
    # by hand for one partial turn, with the whole matrix
    m = a.u(60.0)[:, 0]
    w = np.arange(401) % 2 == 0
    back = a.spread(a.turn((m, None), w)[0], 60.0)[0]
    assert back == pytest.approx(np.sum(np.abs(m[w]) ** 2) + np.sum(m[~w] ** 2), abs=1e-10)


def test_care_needed_grows_with_the_way_back():
    """The exact way back is exact; with an error eps it holds up to ln(s/eps)/lam steps and fails beyond; the limit moves with eps."""
    x = np.array([5, 1 << 47, 12345678901], dtype=np.int64)
    p = np.array([7, 3, 1 << 40], dtype=np.int64)
    x1, p1 = wb.cat(x, p, 1)
    assert list(x1) == [int(v + w) % wb.SIZE for v, w in zip(x, p)]
    assert list(p1) == [int(v + 2 * w) % wb.SIZE for v, w in zip(x, p)]
    f0, f1, f2 = wb.echo(40, None)
    assert f0 == pytest.approx(8 * log(2.0)) and f1 < 0.02 and f2 == f0
    assert wb.CAT_RATE == pytest.approx(log(max(np.linalg.eigvals([[1.0, 1.0], [1.0, 2.0]]).real)), rel=1e-12)
    half = []
    for bits in (12, 20, 28, 36):
        n = wb.longest_way_back(2.0**-4, 2.0**-bits)
        assert wb.echo(int(n) - 4, bits)[2] > 0.95 * f0
        assert wb.echo(int(n) + 6, bits)[2] < 0.05 * f0
        half.append(next(k for k in range(1, 60) if wb.echo(k, bits)[2] < 0.5 * f0))
    # eight more bits of care buy 8 ln2/lam = 5.76 more steps
    assert (half[-1] - half[0]) / 3.0 == pytest.approx(8 * log(2.0) / wb.CAT_RATE, abs=0.4)


def test_waiting_and_sizes():
    """Its own return comes later in proportion to the number of modes; the numbers quoted for air and for one joule."""
    when = []
    for n in (100, 200, 400):
        a = wb.Touch(n=n)
        ts = np.linspace(0.3, 1.6, 2000) * a.own_return_time()
        back = a.stays(ts)
        when.append(ts[int(np.argmax(back))])
        assert back.max() == pytest.approx(0.587, abs=0.01)
        assert a.own_return_time() == pytest.approx(2.0 * pi * n / 1.6)
        assert when[-1] == pytest.approx(a.own_return_time(), rel=0.06)
        assert back[ts < 0.9 * a.own_return_time()].max() < 1e-3
    assert when[2] / when[0] == pytest.approx(4.0, rel=0.05)
    n, t = wb.air_collisions()
    assert n == pytest.approx(24.0, abs=0.1) and t == pytest.approx(3.47e-9, rel=0.01)
    # a pull 368 times weaker, one collision's growth, buys one collision more
    assert wb.air_collisions(kg=1.0 / (2.0 * 6.8e-8 / 3.7e-10))[0] - n == pytest.approx(1.0, abs=1e-9)
    # tidal pull by differences: the change of the far weight's pull between two points one path apart
    r, d, l = 100.0, 0.01, 0.01
    pull = lambda y: wb.G / y**2
    tidal = (pull(r) - pull(r + l)) - (pull(r + d) - pull(r + d + l))
    fl = l / 470.0
    shift = 0.5 * tidal * fl**2
    dia = 3.7e-10
    assert wb.air_collisions(1.0, d, r, l)[0] == pytest.approx(log(dia / shift) / log(2 * l / dia), rel=1e-3)
    assert wb.luck_exponent(1.0) == pytest.approx(1.0 / (1.380649e-23 * 300.0), rel=1e-9)
