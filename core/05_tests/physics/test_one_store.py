"""Physics tests for wave OS1 (03_lanes/persistence/uet_one_store.py). The earlier waves are used as independent references."""

from __future__ import annotations

import importlib.util
import itertools
import sys
from math import exp, inf, log, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp
from scipy.optimize import minimize

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


os1 = load("persistence/uet_one_store.py")
sc1 = load("persistence/uet_store_closure.py")
rp1 = load("persistence/uet_ripening_selection.py")
ag1 = load("persistence/uet_scale_free_burn.py")
hs1 = load("persistence/uet_house_store.py")
d1 = load("persistence/uet_entropy_divider.py")
d2 = load("persistence/uet_entropy_chain.py")
RNG = np.random.default_rng(53)


def const(v):
    return lambda e: np.full_like(np.asarray(e, float), v)


def power(a, m):
    return lambda e: a * np.maximum(np.asarray(e, float), 0.0) ** m


# 1 one threshold --------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("c,P,h,s", [(1, 0.5, 0, 0.4), (2, 0.5, 0, 0.6), (1, 0.5, 0.3, 0.5), (0.7, 0.2, 0.6, 0.35)])
def test_constant_burn_and_uptake_give_the_threshold_of_wave_sc1_for_every_noise(c, P, h, s):
    R, av = os1.threshold(0.05, 4.0, uptake=const(c), burn=const(P), noise=s, E=1.0, hit=h)
    assert R == pytest.approx(sc1.threshold(P, c, h, av["store"]), rel=2e-4)


@pytest.mark.parametrize("qc,m,h,s", [(0.5, 1, 0, 0.5), (0, 2, 0.2, 0.4), (1, 0.5, 0.1, 0.5), (0.3, 3, 0.4, 0.6), (0.7, 1.5, 0, 0.35)])
@pytest.mark.parametrize("R", [0.6, 1.1])
def test_growth_rate_obeys_the_store_balance_for_any_laws(qc, m, h, s, R):
    spec = dict(uptake=power(1.0, qc), burn=power(0.6, m), noise=s, E=1.0, hit=h)
    lam, av = os1.shape(R, **spec)
    assert lam == pytest.approx(os1.balance(R, av, h), abs=2e-4)
    assert abs(lam) > 1e-3


def test_store_balance_converges_at_second_order():
    spec = dict(uptake=power(1.0, 0.5), burn=power(0.6, 2), noise=0.5, E=1.0, hit=0.2)
    err = []
    for n in (50, 100, 200):
        lam, av = os1.shape(0.9, n=n, **spec)
        err.append(abs(lam - os1.balance(0.9, av, 0.2)))
    assert np.log2(err[0] / err[1]) == pytest.approx(2, abs=0.15) and np.log2(err[1] / err[2]) == pytest.approx(2, abs=0.15)


def test_growth_rate_agrees_with_wave_sc1_for_constant_drift():
    for v, D in ((0.1, 0.08), (-0.05, 0.1), (0.4, 0.15)):
        lam = os1.shape(1.0, uptake=const(v + 0.5), burn=const(0.5), noise=sqrt(2 * D), E=1.0, n=400)[0]
        assert lam == pytest.approx(sc1.growth_rate_noise(v, D, 1.0, 400), abs=2e-3)


def test_growth_rate_against_members_followed_one_by_one():
    rng, n, dt, R = np.random.default_rng(3), 20000, 0.001, 0.9
    c, P, h, s = power(1.0, 0.5), power(0.6, 2), 0.2, 0.5
    lam, _ = os1.shape(R, uptake=c, burn=P, noise=s, E=1.0, hit=h)
    F, logn = rng.uniform(0.2, 0.9, n), 0.0
    for i in range(5000):
        F = F + os1.flow(F, R, c, P) * dt + s * sqrt(dt) * rng.standard_normal(F.size)
        F = F[(F > 0) & (rng.random(F.size) > h * dt)]
        d = F >= 1.0
        F = np.concatenate([np.where(d, F / 2, F), F[d] / 2])
        if i >= 2000:
            logn += log(F.size / n)
        F = F[rng.integers(0, F.size, n)]
    # resampling to n each step: log of the size before it is the growth of one step
    assert logn / (3000 * dt) == pytest.approx(lam, abs=0.06)


@pytest.mark.parametrize("g", [0.4, 0.75])
def test_food_and_sink_enter_as_one_product(g):
    spec = dict(uptake=power(1.0, 0.3), burn=power(0.4, 1.5), noise=0.5, E=1.0, hit=0.1)
    a, _ = os1.threshold(0.05, 6.0, **spec)
    b, av = os1.threshold(0.05, 12.0, gain=g, **spec)
    assert b * g == pytest.approx(a, rel=1e-8)
    assert b == pytest.approx(os1.threshold_from(av, 0.1, g), rel=1e-3)


# 2 earlier closures and sharing -------------------------------------------------------------------------------------
@pytest.mark.parametrize("R,h", [(0.8, 0.3), (1.5, 0.2), (0.5, 0.6)])
def test_loss_only_by_hits_is_the_registered_layer_3(R, h):
    lam, av = os1.shape(R, uptake=const(1.0), burn=const(0.0), noise=0.4, E=1.0, hit=h)
    assert lam == pytest.approx(R / av["store"] - h, abs=5e-4)  # a R - 1/tau, a = c/E[F], tau = 1/h


@pytest.mark.parametrize("k", [0.0, 1.0, 5.0])
def test_sharing_leaves_the_threshold_alone_for_constant_burn(k):
    R, _ = os1.threshold(0.1, 2.0, uptake=const(1.0), burn=const(0.5), noise=0.5, E=1.0, share=k, n=120)
    assert R == pytest.approx(0.5, rel=2e-4)


def test_sharing_lowers_the_threshold_for_burn_m_2_and_raises_it_for_m_half_in_this_case():
    def R(m, k):
        return os1.threshold(0.05, 2.0, uptake=const(1.0), burn=power(0.5 / 0.7**m, m), noise=0.3, E=1.0, share=k, n=120)

    for m, sign in ((2.0, -1), (0.5, 1)):
        (a, _), (b, av) = R(m, 0.0), R(m, 1.0)
        assert sign * (b - a) > 1e-3
        assert b == pytest.approx(os1.threshold_from(av), rel=5e-4)


@pytest.mark.parametrize("p,q", [(0.3, 0.6), (0.6, 0.3), (0.0, 0.5), (1.2, 0.4)])
def test_two_members_on_a_closed_pool_part_at_the_rate_of_wave_rp1(p, q):
    P, c = power(0.7, p), power(1.3, q)

    def rhs(t, y):
        d = os1.flow(y[:2], y[2], c, P)
        return [*d, -d.sum()]  # closed: what leaves the members is in the pool

    R0 = P(1.0) / c(1.0)
    s = solve_ivp(rhs, (0, 0.5), [1 + 1e-6, 1 - 1e-6, R0], rtol=1e-12, atol=1e-14)
    rate = log((s.y[0, -1] - s.y[1, -1]) / 2e-6) / 0.5
    assert rate == pytest.approx(rp1.difference_rate(1.0, P, c), rel=1e-4, abs=1e-5)


@pytest.mark.parametrize("m", [1.5, 2.0, 3.5])
def test_a_member_left_alone_decays_as_in_wave_ag1(m):
    s = solve_ivp(lambda t, y: os1.flow(y, 0.0, const(1.0), power(0.8, m)), (0, 40), [1.3], rtol=1e-11, atol=1e-14)
    assert s.y[0, -1] == pytest.approx(ag1.store(40.0, 1.3, 0.8, m), rel=1e-7)


@pytest.mark.parametrize("u", [0.3, 1.0, 2.0])
def test_a_house_under_a_fixed_draw_gives_the_take_of_wave_hs1(u):
    b, g = 0.2, 0.3
    C = g + b / u

    def empty(t, y):
        return y[0] - 1e-13

    empty.terminal = True
    s = solve_ivp(lambda t, y: os1.flow(y, 0.0, const(0), const(0), inflow=g, draw=C), (0, 100), [1.0], events=empty, rtol=1e-11, atol=1e-13)
    T = s.t[-1]
    take = quad(lambda t: C * exp(-b * t), 0, T, epsabs=0, epsrel=1e-12)[0]
    assert take == pytest.approx(hs1.take_scaled(u, g / b), rel=1e-6)


# 3 sharing, eating, number of systems -------------------------------------------------------------------------------
@pytest.mark.parametrize("k", [-40.0, -1.0, -0.1, 0.0, 0.2, 1.0, 30.0])
def test_sum_of_lives_is_total_store_over_burn(k):
    F = np.exp(np.random.default_rng(5).normal(0, 0.5, 7))
    d = os1.deaths(F, 0.8, k)
    if k >= 0:
        assert d.sum() == pytest.approx(F.sum() / 0.8, rel=1e-9)
    else:  # one eaten at a time: members given all they can lose
        assert d.sum() == pytest.approx(F.sum() / 0.8, rel=1e-9)
        assert d.max() > os1.deaths(F, 0.8, 0.0).max()
    if k == 30.0:
        assert d.std() < 1e-3 * d.mean()


def test_deaths_against_direct_integration():
    F0, k, P = np.array([1.7, 1.0, 0.4]), 0.6, 0.5
    F, t, out, dt = F0.copy(), 0.0, np.full(3, np.nan), 1e-4
    while np.isnan(out).any():
        al = np.isnan(out)
        F[al] += os1.flow(F[al], 0.0, const(0), const(P), share=k) * dt
        t += dt
        out[al & (F <= 0)] = t
    assert os1.deaths(F0, P, k) == pytest.approx(out, abs=2e-3)


def test_shared_members_are_one_store_with_the_sum_of_stores_and_burns():
    F = np.array([1.5, 0.5, 1.0])
    for k, close in ((300.0, 1e-6), (0.01, None)):
        d = os1.deaths(F, 1.0, k)
        if close:
            assert d == pytest.approx(np.full(3, F.sum() / 3.0), rel=close)
        else:
            assert d.max() - d.min() > 0.95


def nested(rates, b=3):
    n = b ** len(rates)
    K = np.zeros((n, n))
    for i, j in itertools.permutations(range(n), 2):
        l = next(l for l in range(len(rates)) if i // b ** (l + 1) == j // b ** (l + 1))
        K[i, j] = rates[l] / b ** (l + 1)
    return K


def test_number_of_systems_has_plateaus_for_nested_exchange_and_none_for_even_exchange():
    K = nested((1.0, 1e-2, 1e-4))
    assert [os1.slow_modes(K, T) for T in (0.1, 0.4, 3, 30, 60, 300, 3000, 6000, 1e5)] == [27, 27, 9, 9, 9, 3, 3, 3, 1]
    C = np.zeros((27, 27))
    for i in range(26):
        C[i, i + 1] = C[i + 1, i] = 1.0
    lam = np.sort(4 * np.sin(np.pi * np.arange(27) / 54) ** 2)  # exact modes of a chain
    for T in (0.5, 1, 3, 10, 40):
        assert os1.slow_modes(C, T) == int((lam * T < 1).sum())
    assert len({os1.slow_modes(C, T) for T in (0.4, 1, 3, 10, 40)}) == 5


# 4 full table, one sink ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("q", [2.5, 4.0, 8.0])
def test_crowd_number_from_the_dynamics(q):
    Th, Ts, G, P = 600.0, 300.0, 1.0, 1.0

    def rhs(t, y):
        n, Tc = y
        return [0.2 * n * (os1.gain(Tc, Th) * q - P), (n * q - G * (Tc - Ts)) / 5.0]

    y = solve_ivp(rhs, (0, 600), [1.0, Ts], method="LSODA", rtol=1e-10).y[:, -1]
    n, Tc = os1.crowd(q, P, G, Th, Ts)
    assert y[0] == pytest.approx(n, rel=1e-6) and y[1] == pytest.approx(Tc, rel=1e-6)
    q_best, most = os1.crowd_most(P, G, Th, Ts)
    assert n <= most * (1 + 1e-12) and os1.crowd(q_best, P, G, Th, Ts)[0] == pytest.approx(most, rel=1e-12)
    for f in (0.97, 1.03):
        assert os1.crowd(f * q_best, P, G, Th, Ts)[0] < most


@pytest.mark.parametrize("S,G", [(30.0, 1.0), (20.0, 0.02)])
@pytest.mark.parametrize("c,P", [((1, 2), (1, 1.8)), ((1, 0.5), (1, 0.45)), ((1, 1), (0.9, 1.0))])
def test_lowest_burn_per_uptake_wins_under_food_and_under_sink_limit(S, G, c, P):
    n, R, Tc = os1.rivals(c, P, S, 1.0, G, 600.0, 300.0, 5.0, 0.05, 60000.0)
    ratio = np.array(P) / np.array(c)
    assert R * os1.gain(Tc, 600.0) == pytest.approx(ratio.min(), rel=1e-4)
    assert n[ratio.argmax()] < 1e-6 * n[ratio.argmin()]
    assert (Tc > 500) == (G < 0.1)  # the sink limits in one case, food in the other


# 5 own use and exported work ----------------------------------------------------------------------------------------
PAIRS = [(310, 300), (600, 300), (3000, 300), (6000, 3)]


@pytest.mark.parametrize("Th,Tc", PAIRS)
def test_own_use_against_exported_ceiling_of_wave_d1(Th, Tc):
    exported = d1.max_power_closed_form(Th, Tc, 1.0, 1.0)
    cold, hot = (os1.own_ceiling(Th, Tc, 1.0, 1.0, w)[0] for w in ("cold", "hot"))
    assert cold < exported < hot
    big = 1e8
    e = d1.max_power_closed_form(Th, Tc, big, 1.0)
    assert os1.own_ceiling(Th, Tc, big, 1.0, "cold")[0] / e == pytest.approx((1 + sqrt(Tc / Th)) ** 2 / 4, rel=2e-6)
    assert os1.own_ceiling(Th, Tc, big, 1.0, "hot")[0] / e == pytest.approx(1.0, rel=2e-6)
    J = os1.own_ceiling(Th, Tc, 1.0, 1.0, "cold")[1]
    grid = np.linspace(1e-6, (Th - Tc) / 2 - 1e-6, 200001)
    assert os1.own_use(J, Th, Tc, 1.0, 1.0, "cold") >= os1.own_use(grid, Th, Tc, 1.0, 1.0, "cold").max() * (1 - 1e-12)


@pytest.mark.parametrize("Th,Tc", PAIRS)
@pytest.mark.parametrize("where", ["cold", "hot"])
def test_own_use_is_allowed_by_energy_and_entropy(Th, Tc, where):
    """Nothing is exported, so heat in = heat out = J; contacts and burning make all entropy; the engine itself makes none."""
    Kh, Kc = 1.3, 0.6
    for f in (0.1, 0.5, 0.9):
        J = f * (Th - Tc) / (1 / Kh + 1 / Kc)
        a, b = Th - J / Kh, Tc + J / Kc
        W = os1.own_use(J, Th, Tc, Kh, Kc, where)
        hot, cold = (J, J - W) if where == "cold" else (J + W, J)  # heat the reversible engine takes at a and gives at b
        assert hot / a == pytest.approx(cold / b, rel=1e-10)
        made = J / a - J / Th + J / Tc - J / b + W / (b if where == "cold" else a)
        assert made == pytest.approx(J / Tc - J / Th, rel=1e-9) and W > 0


# 6 structures in a row ----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("N", [1, 2, 3, 5, 12])
def test_row_without_contact_drops(N):
    T0, TN = 5800.0, 250.0
    tot, a, b = os1.row(1.0, N, T0, TN, 0.0)
    assert tot == pytest.approx(os1.row_limit(1.0, N, T0, TN), rel=1e-9)
    assert os1.row_limit(1.0, N, T0, TN) < log(T0 / TN) == os1.row_limit(1.0, inf, T0, TN)
    entropy = sum((1 - y / x) / y for x, y in zip(a, b))  # work J (1 - b/a) burnt at b
    assert entropy == pytest.approx(1 / TN - 1 / T0, rel=1e-9)
    if N == 1:
        assert tot == pytest.approx(1 - TN / T0, rel=1e-12)
    else:
        assert tot > 1 - TN / T0


@pytest.mark.parametrize("N", [2, 3, 5])
@pytest.mark.parametrize("drop", [20.0, 100.0, 300.0])
def test_row_is_the_best_split(N, drop):
    T0, TN = 5800.0, 250.0
    tot, a, b = os1.row(1.0, N, T0, TN, drop)
    assert b[-1] == pytest.approx(TN + drop, rel=1e-9) and all(x >= y for x, y in zip(a, b))

    def use(cold):
        hot = [T0 - drop] + [y - 2 * drop for y in cold]
        ends = [*cold, TN + drop]
        return -sum(1 - y / x for x, y in zip(hot, ends)) if min(hot) > 0 and all(x >= y for x, y in zip(hot, ends)) else 10.0

    best = min(minimize(use, np.array(b[:-1]) * f, method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-13, maxiter=20000)).fun for f in (1.0, 0.98, 1.02))
    assert tot == pytest.approx(-best, rel=1e-7)


def test_contact_drops_give_a_best_number_and_impossible_rows_give_nothing():
    tot = {N: os1.row(1.0, N, 5800.0, 250.0, 100.0)[0] for N in range(1, 25)}
    assert 1 < max(tot, key=tot.get) < 10
    assert os1.row(1.0, 3, 5800.0, 250.0, 1000.0)[0] == 0.0
    assert os1.row(1.0, 1, 5800.0, 250.0, 1000.0)[0] > os1.row(1.0, 2, 5800.0, 250.0, 1000.0)[0] > 0


@pytest.mark.parametrize("T0,TN", [(600.0, 300.0), (6000.0, 300.0)])
def test_with_free_heat_each_hand_off_lowers_the_total_as_in_wave_d2(T0, TN):
    best = []
    for N in (1, 2, 3):
        J = np.linspace(1e-3, (T0 - TN) / (2 * N) * 0.999, 4000)
        best.append(max(os1.row(j, N, T0, TN, j)[0] for j in J))
    assert best[0] > best[1] > best[2]
    assert best[0] < d2.max_total_closed_form(T0, TN, 1.0, [], 1.0)
    assert best[0] == pytest.approx(os1.own_ceiling(T0, TN, 1.0, 1.0, "cold")[0], rel=1e-5)


# 7 a warming sink ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("C,T,A,B", [tuple(x) for x in np.column_stack([np.exp(RNG.uniform(-1, 1, 20)), RNG.uniform(500, 900, 20), RNG.uniform(200, 300, 20), RNG.uniform(310, 480, 20)])])
def test_idle_heat_store_loses_entropy_times_warming(C, T, A, B):
    F = lambda Tc: os1.heat_store(C, T, Tc)[0]
    assert F(A) == pytest.approx(d1.exergy_constant_c(C, T, A), rel=1e-12)
    s = solve_ivp(lambda t, y: os1.flow(y, 0.0, const(0), const(0), sink_rate=1.0, entropy=lambda F: os1.heat_store(C, T, A + t)[1]), (0, B - A), [F(A)], rtol=1e-11, atol=1e-12)
    assert s.y[0, -1] == pytest.approx(F(B), rel=1e-9)
    assert F(B) < F(A)


def test_work_store_does_not_notice_the_sink():
    assert os1.flow([1.0], 0.0, const(0), const(0), sink_rate=5.0) == pytest.approx([0.0], abs=0)


def test_a_member_in_balance_with_food_and_sink_stays_as_it_is():
    """The flow of one member vanishes at the threshold of the population: R (1 - Tc/Th) = P/c."""
    c, P, g = power(1.3, 0.4), power(0.7, 1.2), 0.35
    for F in (0.4, 1.0, 2.2):
        R = P(F) / (c(F) * g)
        assert os1.flow([F], R, c, P, gain=g) == pytest.approx([0.0], abs=1e-12)
        assert os1.flow([F], 2 * R, c, P, gain=g) == pytest.approx([P(F)], rel=1e-12)
