"""Wave OG1: the premises of paper 1 with the energy of gravity itself counted. Module: 03_lanes/persistence/uet_own_gravity.py."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_own_gravity as og  # noqa: E402

pytestmark = pytest.mark.physics


def test_there_is_a_floor():
    assert og.most_years(og.M_SUN, og.L_SUN) == pytest.approx(1.48e13, rel=0.01)
    assert og.most_from_merging(2) == pytest.approx(1 - np.sqrt(0.5))                # 29 percent for a pair
    n = np.array([2, 10, 1e4, 1e8])
    s = og.most_from_merging(n)
    assert (np.diff(s) > 0).all() and (s < 1).all()
    # merging in steps never gives more than merging at once
    assert 1 - (1 - og.most_from_merging(2)) ** 2 == pytest.approx(og.most_from_merging(4))


def test_it_heats_for_the_first_half_of_what_it_gives():
    rng = np.random.default_rng(1)
    for _ in range(25):
        a, b = rng.uniform(0.5, 3), rng.uniform(0.1, 2)
        R0 = og.last_radius(a, b)
        R = np.linspace(R0, 60 * R0, 200001)
        E, U = og.shrinking(R, a, b)
        assert U[0] == pytest.approx(0, abs=1e-9 * a / R0) and (np.diff(E) > 0).all()
        assert R[U.argmax()] == pytest.approx(2 * R0, rel=1e-3)
        Etop = og.shrinking(2 * R0, a, b)[0]
        assert Etop / E[0] == pytest.approx(0.5)
        # the balance radius is where the energy of the cold ball is least, and warmth keeps the virial relation
        cold = lambda r: b / r**2 - a / r
        assert cold(R0) < min(cold(R0 * 0.99), cold(R0 * 1.01)) and cold(R0) == pytest.approx(E[0])
        r = R0 * rng.uniform(1.1, 20)
        e, u = og.shrinking(r, a, b)
        assert 2 * (u + b / r**2) == pytest.approx(a / r) and u + cold(r) == pytest.approx(e)


def test_far_from_stiff_half_is_kept_and_half_shone():
    a, b = 1.0, 1e-6
    (E1, U1), (E2, U2) = og.shrinking(1.0, a, b), og.shrinking(0.5, a, b)
    fall = a / 0.5 - a / 1.0
    assert E1 - E2 == pytest.approx(fall / 2) and U2 - U1 == pytest.approx(fall / 2, rel=1e-4)


def test_cold_electrons():
    for x in (0.003, 0.02, 0.7, 5.0):
        P, e = og.cold_matter(x)
        # e is the sum over the filled momenta of the kinetic energy, and P = n^2 d(e/n)/dn
        want = og._P0 / np.pi**2 * quad(lambda q: q**4 / (np.sqrt(1 + q * q) + 1), 0, x)[0]
        assert e == pytest.approx(want, rel=1e-5)
        h = 1e-4 * x
        g = lambda y: og.cold_matter(y)[1] / y**3
        assert P == pytest.approx(x**4 / 3 * (g(x + h) - g(x - h)) / (2 * h), rel=1e-4)


def test_cold_stars():
    for xc in (0.1, 1.0, 4.0):
        M, R, W, U, P3 = og.cold_star(xc, 2.0)
        assert P3 == pytest.approx(-W, rel=1e-4)                                  # balance of push and pull
        k = og.cold_star(xc, 1.0)                                                 # M goes as mu^-2, R as mu^-1 at one xc
        assert k[0] / M == pytest.approx(4, rel=1e-5) and k[1] / R == pytest.approx(2, rel=1e-5)
    M1, R1 = og.cold_star(0.05, 2.0)[:2]
    M2, R2 = og.cold_star(0.1, 2.0)[:2]
    assert (M2 / M1) ** (1 / 3) * R2 / R1 == pytest.approx(1, rel=5e-3)              # heavier is smaller while the electrons are slow
    assert og.cold_star(300.0, 2.0)[0] / og.M_SUN == pytest.approx(1.456, rel=2e-3)   # Chandrasekhar's largest mass
    # slow electrons: the even-n polytrope of index 3/2 has W = -6/7 G M^2/R, of which half is given away
    M, R, W, U, _ = og.cold_star(0.05, 2.0)
    assert -W == pytest.approx(6 / 7 * og.G * M**2 / R, rel=5e-3) and U == pytest.approx(-W / 2, rel=5e-3)


def test_the_sun_counted_to_its_last_cold_state():
    now = [og.fall_years(c) for c in (0.3, 1.0)]
    assert 9e6 < now[0] < 10e6 and 31e6 < now[1] < 32e6
    years = []
    for mu in (1.17, 2.0):                                                       # as made (70 percent hydrogen) and with no hydrogen
        R, E = og.cold_state(og.M_SUN, mu)
        assert E > 0 and og.cold_star(1.0, mu)[0] > 0
        years.append(E / og.L_SUN / og.YEAR)
    assert years[0] == pytest.approx(0.45e9, rel=0.03) and years[1] == pytest.approx(1.36e9, rel=0.03)
    assert 3 < 4.57e9 / years[1] < 4.57e9 / years[0] < 11
    assert 4.57e9 < og.most_years(og.M_SUN, og.L_SUN)                              # the outermost bound alone does not decide


def test_the_store_of_a_pair_belongs_to_neither():
    rng = np.random.default_rng(3)
    for _ in range(30):
        n = 5
        x, v, m = rng.normal(size=(n, 3)), rng.normal(size=(n, 3)), rng.uniform(0.2, 2, n)
        drag = rng.uniform(0, 0.5, (n, n))
        drag = np.triu(drag, 1) + np.triu(drag, 1).T
        f, W, q = og.pulls(x, v, m, drag)
        h = 1e-6
        dW = (og.pulls(x + h * v, v, m, drag)[1] - og.pulls(x - h * v, v, m, drag)[1]) / (2 * h)
        A, B = [0, 1], [2, 3, 4]
        into = lambda P, Q: sum(f[i, j] @ v[i] for i in P for j in Q)
        across = sum(dW[i, j] for i in A for j in B)
        rub = sum(q[i, j] for i in A for j in B)
        assert into(A, B) + into(B, A) == pytest.approx(-across - rub, rel=1e-5, abs=1e-6)
        assert abs(into(A, B) + into(B, A) + rub) > 1e-4                           # not closed without the pair


def test_a_loose_group_burns_the_store_of_its_pairs():
    m, x0 = np.array([1.0, 1.0, 0.5]), np.array([[1.0, 0, 0], [-1.0, 0, 0], [0, 4.0, 0]])
    v0 = np.array([[0, 0.5, 0], [0, -0.5, 0], [0.7, 0, 0]])
    drag = 0.03 * (1 - np.eye(3))

    def g(t, y):
        x, v = y[:9].reshape(3, 3), y[9:18].reshape(3, 3)
        f, _, q = og.pulls(x, v, m, drag)
        return np.r_[v.ravel(), (f.sum(1) / m[:, None]).ravel(), q.sum() / 2]

    y = solve_ivp(g, (0, 6), np.r_[x0.ravel(), v0.ravel(), 0], rtol=1e-10, atol=1e-12).y[:, -1]
    total = lambda x, v: 0.5 * (m * (v**2).sum(1)).sum() + og.pulls(x, v, m, drag)[1].sum() / 2
    own = lambda v: 0.5 * (m * (v**2).sum(1)).sum()
    x, v = y[:9].reshape(3, 3), y[9:18].reshape(3, 3)
    assert y[18] > 0.05 and total(x0, v0) - total(x, v) == pytest.approx(y[18], rel=1e-7)
    assert own(v) + y[18] > own(v0) + 0.05                                        # counted without the pairs, energy comes from nothing


def test_when_its_own_gravity_can_be_left_out():
    # the shell sum of an even ball
    rho, R = 5500.0, 6.371e6
    W = quad(lambda r: og.G * (4 / 3 * np.pi * r**3 * rho) * 4 * np.pi * r**2 * rho / r, 0, R)[0]
    assert og.own_gravity(rho, R) == pytest.approx(W / (4 / 3 * np.pi * R**3 * rho))
    assert og.size_where_gravity_gives(og.own_gravity(rho, R), rho) == pytest.approx(R)
    assert 6.5e6 < og.size_where_gravity_gives(4.5e7, rho) < 7.5e6 and 0.4 < og.own_gravity(2700, 1e3) < 0.5


def test_a_shrinking_cloud_gets_tidier_and_gives_more_disorder_away():
    for s in (0.9, 0.3, 0.01):
        lost, given = og.shrink_entropy(5.0, 1.0, 1.0, s)
        T = lambda R: 1 / (3 * R)                                                 # 3T/2 = a/2R, a = 1
        heat = quad(lambda R: 1 / (2 * R * R) / T(R), 1.0, 5.0)[0]
        assert lost == pytest.approx(heat) and given == pytest.approx(quad(lambda R: 1 / (2 * R * R) / (s * T(R)), 1.0, 5.0)[0])
        assert given > lost > 0
