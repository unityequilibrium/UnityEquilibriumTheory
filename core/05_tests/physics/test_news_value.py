"""Physics tests for wave NV1 (03_lanes/observation/uet_news_value.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import exp, inf, log, sqrt
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


nv = load("observation/uet_news_value.py")
tr = load("persistence/uet_trace_reading.py")
hs = load("persistence/uet_house_store.py")
os1 = load("persistence/uet_one_store.py")

CASES = [(1.0, 2.0, 0.2, 0.7), (1.0, 2.0, 0.8, 0.7), (0.3, 1.0, 0.1, 2.0), (0.6, 5.0, 0.4, 0.3), (2.0, 2.5, 0.75, 1.0)]


# 1 square root ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("seed", range(20))
def test_worth_is_between_zero_and_the_square_root_bound(seed):
    rng = np.random.default_rng(seed)
    s, m, a = rng.integers(2, 5, 3)
    joint = rng.dirichlet(np.full(s * m, rng.uniform(0.1, 3))).reshape(s, m)
    pay = rng.normal(size=(a, s))
    v = nv.worth(joint, pay)
    assert -1e-14 <= v <= nv.worth_bound(joint, pay) + 1e-14
    assert nv.information(joint) == pytest.approx(tr.mutual_information(joint), rel=1e-10)
    best = sum(max(sum(pay[k, i] * joint[i, j] for i in range(s)) for k in range(a)) for j in range(m))
    assert v == pytest.approx(best - max(sum(pay[k, i] * joint[i].sum() for i in range(s)) for k in range(a)), abs=1e-12)


def test_spread_of_the_payoff_difference():
    assert nv.spread(nv.eat_or_hide(1.0, 3.0)) == pytest.approx(3.0, rel=1e-14)
    assert nv.spread([[1, 5, 2], [0, 0, 4], [1, 1, 1]]) == pytest.approx(7.0, rel=1e-14)  # 5 - 0 against 2 - 4


@pytest.mark.parametrize("p", [0.5, 0.2])
def test_faint_cue_at_indifference_is_worth_the_square_root_of_its_information(p):
    B, L = 2.0, 1.0
    for a in (6.0, 8.0):
        J = nv.old_news(p, L, a)
        v = nv.worth(J, nv.eat_or_hide(B * p, B))
        assert v == pytest.approx(B * p * (1 - p) * sqrt(2 * nv.information(J)), rel=5e-3)
        assert v == pytest.approx(B * p * (1 - p) * exp(-L * a), rel=1e-9)
    r = [nv.worth(J, nv.eat_or_hide(B * p, B)) / nv.information(J) for J in (nv.old_news(p, L, 3.0), nv.old_news(p, L, 6.0))]
    assert r[1] > 10 * r[0]


def test_multiplying_growth_gains_at_most_the_information():
    joint = nv.old_news(0.3, 1.0, 0.8)
    odds = np.array([2.0, 5.0])
    gain = tr.best_rate_numerical(joint, odds, True) - tr.best_rate_numerical(joint, odds, False)
    assert gain == pytest.approx(nv.information(joint), rel=1e-3)


# 2, 3 expiry --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("A,B,p,L", CASES)
def test_worth_of_old_news_against_the_general_decision(A, B, p, L):
    for a in (0.0, 0.1, 0.5, 2.0):
        assert nv.news_worth(A, B, p, L, a) == pytest.approx(nv.worth(nv.old_news(p, L, a), nv.eat_or_hide(A, B)), abs=1e-13)


@pytest.mark.parametrize("A,B,p,L", CASES)
def test_news_is_worth_something_before_expiry_and_nothing_after(A, B, p, L):
    e = nv.expiry(A, B, p, L)
    assert 0 < e < inf
    J = lambda a: nv.worth(nv.old_news(p, L, a), nv.eat_or_hide(A, B))
    assert J(0.999 * e) > 0 and J(1.001 * e) == pytest.approx(0, abs=1e-15)
    assert nv.information(nv.old_news(p, L, 1.5 * e)) > 1e-6  # it still tells something
    assert nv.raw_worth(A, B, p, L, e) == pytest.approx(0, abs=1e-12)


def test_no_expiry_at_indifference_and_no_worth_when_the_act_is_settled():
    assert nv.expiry(0.4, 1.0, 0.4, 1.0) == inf
    assert nv.expiry(1.2, 1.0, 0.4, 1.0) == 0.0 and nv.news_worth(1.2, 1.0, 0.4, 1.0, 0.0) == 0.0
    assert nv.worth(nv.old_news(0.4, 1.0, 0.0), nv.eat_or_hide(1.2, 1.0)) == pytest.approx(0, abs=1e-15)


def telegraph(p, L, T, dt, rng):
    """States (True = danger) on a grid, from exact switching probabilities."""
    n = int(T / dt)
    up, down = p * (1 - exp(-L * dt)), (1 - p) * (1 - exp(-L * dt))
    r, x, s = rng.random(n), np.empty(n, bool), rng.random() < p
    for i in range(n):
        s = (r[i] < up) if not s else (r[i] >= down)
        x[i] = s
    return x


@pytest.mark.parametrize("A,B,p,L", CASES[:2])
def test_reading_old_states_of_a_switching_world(A, B, p, L):
    rng, dt = np.random.default_rng(4), 0.1
    x = telegraph(p, L, 60000, dt, rng)
    assert x.mean() == pytest.approx(p, abs=0.01)
    e = nv.expiry(A, B, p, L)
    default = max(A - B * p, 0.0)
    for a in (0.3 * e, 1.6 * e):
        k = int(round(a / dt))
        now, seen = x[k:], x[: len(x) - k]
        believer = ((A - B * now) * ~seen).mean() - default
        assert believer == pytest.approx(nv.raw_worth(A, B, p, L, k * dt), abs=0.02)
        assert (believer > 0) == (a < e)


@pytest.mark.parametrize("A,B,p,L", CASES)
def test_believing_old_news_harms_after_expiry_down_to_a_floor(A, B, p, L):
    e = nv.expiry(A, B, p, L)
    assert nv.raw_worth(A, B, p, L, 0.5 * e) > 0 > nv.raw_worth(A, B, p, L, 2 * e)
    floor = -p * (A - B * p) if A > B * p else (1 - p) * (A - B * p)
    assert nv.raw_worth(A, B, p, L, 200 / L) == pytest.approx(floor, rel=1e-9) and floor < 0


def test_wrong_news_is_worth_less_and_expires_sooner():
    A, B, p, L = CASES[0]
    v = lambda a, w: nv.worth(nv.old_news(p, L, a, w), nv.eat_or_hide(A, B))
    assert v(0.2, 0.0) > v(0.2, 0.1) > v(0.2, 0.3) >= 0
    e = nv.expiry(A, B, p, L)
    assert v(0.9 * e, 0.0) > 0 and v(0.9 * e, 0.1) == pytest.approx(0, abs=1e-15) and v(0.3 * e, 0.1) > 0
    assert nv.old_news(p, L, 0.4, 0.2).sum() == pytest.approx(1, rel=1e-14)


# 4 store law --------------------------------------------------------------------------------------------------------
def test_threshold_without_news_is_the_one_of_os1():
    c, B, p, L, P = 1.3, 2.0, 0.2, 0.7, 0.5
    R = nv.threshold(c, B, p, L, P)
    assert R == pytest.approx(os1.threshold_from(dict(burn=P, store=1.0, uptake=c), hit=B * p), rel=1e-10)
    assert nv.threshold(c, B, p, L, P, gain=0.5) == pytest.approx(2 * R, rel=1e-10)


@pytest.mark.parametrize("p", [0.2, 0.6])
def test_news_lowers_the_threshold_until_it_expires_or_costs_too_much(p):
    c, B, L, P = 1.3, 2.0, 0.7, 0.5
    R0 = nv.threshold(c, B, p, L, P)
    e = nv.expiry(c * R0, B, p, L)
    assert nv.threshold(c, B, p, L, P, a=0.0) < nv.threshold(c, B, p, L, P, a=0.5 * e) < R0
    assert nv.threshold(c, B, p, L, P, a=1.01 * e) == pytest.approx(R0, rel=1e-9)
    k = nv.price(c, B, p, L, P, 0.4 * e)
    assert k > 0 and nv.threshold(c, B, p, L, P, a=0.4 * e, news_burn=k) == pytest.approx(R0, rel=1e-9)
    assert nv.threshold(c, B, p, L, P, a=0.4 * e, news_burn=1.1 * k) > R0 > nv.threshold(c, B, p, L, P, a=0.4 * e, news_burn=0.9 * k)


def test_a_store_fed_by_decisions_grows_at_the_mean_take():
    c, B, p, L, R = 1.3, 2.0, 0.3, 0.5, 0.9
    a = 0.6
    x = telegraph(p, L, 40000, 0.1, np.random.default_rng(9))
    k = 6
    A = c * R
    eat = ~x[: len(x) - k]  # with this age the news changes the act, so it is followed
    assert a < nv.expiry(A, B, p, L)
    assert ((A - B * x[k:]) * eat).mean() == pytest.approx(nv.mean_take(R, c, B, p, L, a), abs=0.02)
    assert nv.mean_take(R, c, B, p, L) == pytest.approx(max(A - B * p, 0), rel=1e-12)


# 5 refreshing -------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("A,B,p,L", CASES)
def test_best_refresh_is_where_the_worth_falls_to_the_mean(A, B, p, L):
    e = nv.expiry(A, B, p, L)
    whole = nv.net(e, 0.0, A, B, p, L) * e
    for k in (0.05 * whole, 0.5 * whole):
        D, g = nv.best_refresh(k, A, B, p, L)
        assert 0 < D < e and g > 0
        assert nv.news_worth(A, B, p, L, D) == pytest.approx(g, rel=1e-6)
        for f in (0.8, 0.97, 1.03, 1.3):
            assert nv.net(f * D, k, A, B, p, L) < g
    assert nv.best_refresh(0.05 * whole, A, B, p, L)[0] < nv.best_refresh(0.5 * whole, A, B, p, L)[0]
    assert nv.best_refresh(1.2 * whole, A, B, p, L) == (inf, 0.0)


# 6 agreement --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("n,s", [(2, 2.0), (5, 2.0), (20, 1.0), (20, 2.0)])
def test_agreement_is_worth_what_de_finetti_gives_and_expires_accordingly(n, s):
    g, b, M = 1.0, 0.2, 3.0
    mu, sig = n * g, s * sqrt(n)
    a = hs.best_barrier(mu, sig, b)
    assert hs.barrier_value(a, a, mu, sig, b) / n == pytest.approx(g / b, rel=1e-9)
    assert nv.agreement_worth(n, g, b, a) == pytest.approx(hs.barrier_value(a, a, mu, sig, b) / n - a / n, rel=1e-9)
    e = nv.agreement_expiry(n, g, b, a, M)
    if a <= g / b:
        assert e == inf and nv.breaking_gain(n, g, b, a, M, 1e9) <= 0
    else:
        assert nv.breaking_gain(n, g, b, a, M, 0.99 * e) < 0 < nv.breaking_gain(n, g, b, a, M, 1.01 * e)
        assert nv.agreement_expiry(n, g, b, a, 2 * M) == pytest.approx(e / 2, rel=1e-12)


def test_agreement_that_is_worth_nothing_never_holds():
    assert nv.agreement_expiry(3, 1.0, 0.5, 8.0, 1.0) == 0.0 and nv.breaking_gain(3, 1.0, 0.5, 8.0, 1.0, 0.0) > 0


def test_many_members_need_news_younger_than_the_life_yield_over_the_speed():
    g, b, M = 1.0, 0.2, 3.0
    a = 10.0
    assert nv.agreement_expiry(10**6, g, b, a, M) == pytest.approx(g / (b * M), rel=1e-4)


def test_member_that_would_hide_lives_by_its_news():
    c, B, p, L, R = 1.0, 5.0, 0.4, 0.3, 0.6
    assert nv.mean_take(R, c, B, p, L) == 0.0
    J = nv.old_news(p, L, 0.5)
    assert nv.mean_take(R, c, B, p, L, 0.5) == pytest.approx(nv.worth(J, nv.eat_or_hide(c * R, B)), rel=1e-12) and nv.mean_take(R, c, B, p, L, 0.5) > 0


def test_nobody_can_take_more_than_there_is():
    n, g, b, a, M = 5, 1.0, 0.2, 9.0, 3.0
    assert nv.breaking_gain(n, g, b, a, M, 3.0) == pytest.approx(a - g / b, rel=1e-12) == nv.breaking_gain(n, g, b, a, M, 300.0)
