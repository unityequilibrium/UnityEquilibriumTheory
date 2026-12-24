"""Physics tests for wave RT1: can a lone body still get back (uet_still_returnable.py)."""

import importlib

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics

rt = importlib.import_module("core.03_lanes.observation.uet_still_returnable")


def test_einsteins_equation_demands_the_law():
    """Einstein tensor worked out from the metric of a radiating, accelerating body with Lambda (Podolsky 0806.2966 eq. 12)."""
    u, r, th, ph, L = sp.symbols("u r theta phi Lambda", real=True)
    m, al = sp.Function("m")(u), sp.Function("alpha")(u)
    X, s, c = (u, r, th, ph), sp.sin(th), sp.cos(th)
    H2 = 1 - 2 * m / r - L * r ** 2 / 3 - 2 * al * r * c - al ** 2 * r ** 2 * s ** 2
    g = sp.Matrix([[-H2, -1, al * r ** 2 * s, 0], [-1, 0, 0, 0], [al * r ** 2 * s, 0, r ** 2, 0], [0, 0, 0, r ** 2 * s ** 2]])
    gi = g.inv().applyfunc(sp.simplify)
    G = [[[sp.expand(sum(gi[a, d] * (sp.diff(g[d, b], X[e]) + sp.diff(g[d, e], X[b]) - sp.diff(g[b, e], X[d])) for d in range(4)) / 2)
           for e in range(4)] for b in range(4)] for a in range(4)]
    R = sp.zeros(4)
    for b in range(4):
        for e in range(b, 4):
            v = sum(sp.diff(G[a][b][e], X[a]) - sp.diff(G[a][b][a], X[e])
                    + sum(G[a][a][d] * G[d][b][e] - G[a][e][d] * G[d][b][a] for d in range(4)) for a in range(4))
            R[b, e] = R[e, b] = sp.simplify(v)
    S = sp.simplify(sum(gi[a, b] * R[a, b] for a in range(4) for b in range(4)))
    E = (R - g * S / 2 + L * g).applyfunc(sp.simplify)
    assert all(E[a, b] == 0 for a in range(4) for b in range(4) if (a, b) != (0, 0))      # nothing but light going out
    n2 = sp.expand(E[0, 0] * r ** 2 / (8 * sp.pi))
    ball = lambda f: sp.simplify(sp.integrate(sp.integrate(sp.expand(f) * s, (th, 0, sp.pi)), (ph, 0, 2 * sp.pi)))
    assert sp.simplify(ball(n2) + sp.diff(m, u)) == 0                                     # energy sent out = -dm/du
    assert sp.simplify(ball(n2 * c) - al * m) == 0                                        # momentum sent out = m x acceleration


def send_out(rng, aimed, n=40):
    p = np.array([1.0, 0, 0, 0])
    for _ in range(n):
        m = np.sqrt(p[0] ** 2 - p[1:] @ p[1:])
        e = m * rng.uniform(0, 0.06)
        d = rng.normal(size=3) + np.array([rng.uniform(0, 3), 0, 0])
        k = e * np.array([1.0, 0, 0]) if aimed else e * rng.uniform(0, 1) * d / np.linalg.norm(d)
        v = p[1:] / m
        w = v @ k
        p = p - np.concatenate([[p[0] / m * e + w], k + v * (w / (p[0] / m + 1) + e)])
    m = np.sqrt(p[0] ** 2 - p[1:] @ p[1:])
    return np.arcsinh(np.linalg.norm(p[1:]) / m), rt.budget(1 - m, m)


def test_no_sending_out_turns_a_body_by_more_than_its_budget():
    rng = np.random.default_rng(1)
    for _ in range(300):
        y, Y = send_out(rng, False)
        assert y <= Y + 1e-12
    y, Y = send_out(rng, True)
    assert y == pytest.approx(Y, rel=1e-10)


def test_energy_with_a_partner_by_four_momentum():
    """Second route: least total rest energy whose leftovers can make a partner of mass mu that takes all the momentum."""
    from scipy.optimize import brentq
    rng = np.random.default_rng(2)
    for _ in range(40):
        M, mu, y = rng.uniform(0.5, 2), 10 ** rng.uniform(-2, 3), rng.uniform(0.01, 2)
        f = lambda W: (np.cosh(y) * W - M) ** 2 - (np.sinh(y) * W) ** 2 - mu * mu
        W = brentq(f, M * np.exp(y), (M + mu) * np.exp(y) * 4 + 1, xtol=1e-13)
        assert rt.energy_to_stop(M, mu, y) == pytest.approx(W - M - mu, rel=1e-6, abs=1e-9)
        assert rt.rapidity_with(rt.energy_to_stop(M, mu, y), M, mu) == pytest.approx(y, rel=1e-9)


def test_reach_by_falling_freely():
    """Closed forms against the integral along the way, and the shares q and sqrt(q)."""
    for f in np.geomspace(1e-3, 1e3, 25):
        q = rt.share(f, 1.0)
        alone, pushed = rt.budget(f, 1.0), np.arccosh(1 + f)
        assert rt.reach(alone) == pytest.approx(q, rel=1e-12)
        assert rt.reach(pushed) == pytest.approx(np.sqrt(q), rel=1e-10)
        assert rt.reach_in(alone, lambda a: 1.0) == pytest.approx(q, rel=1e-8)
        assert rt.reach_in(pushed, lambda a: 1.0) == pytest.approx(np.sqrt(q), rel=1e-8)


def test_any_partner_lies_between_and_light_is_the_limit():
    rng = np.random.default_rng(3)
    for _ in range(200):
        f, mu = 10 ** rng.uniform(-3, 2), 10 ** rng.uniform(-4, 4)
        q, d = rt.share(f, 1.0), rt.reach(rt.rapidity_with(f, 1.0, mu))
        assert q * (1 - 1e-9) <= d <= np.sqrt(q) * (1 + 1e-9)
    assert rt.reach(rt.rapidity_with(0.3, 1.0, 1e9)) == pytest.approx(np.sqrt(rt.share(0.3, 1)), rel=1e-6)
    assert 1 - rt.reach(rt.budget(1e9, 1.0)) < 3e-9


def fly(y_of, amax=300.0, n=6000):
    """Way covered with bursts y_of[i] along ln a (constant expansion), Runge-Kutta between bursts."""
    ln = np.linspace(0, np.log(amax), n)
    h, y, x = ln[1] - ln[0], 0.0, 0.0
    dy, dx = lambda y: -np.tanh(y), lambda l, y: np.tanh(y) * np.exp(-l)
    for i in range(n - 1):
        y += y_of[i]
        k1, l1 = dy(y), dx(ln[i], y)
        k2, l2 = dy(y + h * k1 / 2), dx(ln[i] + h / 2, y + h * k1 / 2)
        k3, l3 = dy(y + h * k2 / 2), dx(ln[i] + h / 2, y + h * k2 / 2)
        k4, l4 = dy(y + h * k3), dx(ln[i] + h, y + h * k3)
        y, x = y + h * (k1 + 2 * k2 + 2 * k3 + k4) / 6, x + h * (l1 + 2 * l2 + 2 * l3 + l4) / 6
    return x + rt.reach(y) / amax


def test_burning_at_once_is_the_best():
    rng = np.random.default_rng(4)
    n = 6000
    for Y in (0.2, 1.0, 3.0):
        first = np.zeros(n)
        first[0] = Y
        assert fly(first) == pytest.approx(rt.reach(Y), rel=1e-6)
        for _ in range(4):
            b = np.zeros(n)
            np.add.at(b, rng.integers(0, 3000, 12), rng.random(12))
            assert fly(Y * b / b.sum()) < rt.reach(Y)
    z, Y = rng.uniform(0, 4, 5000), rng.uniform(0, 4, 5000)              # the bound never grows while falling
    t = np.tanh((z + Y) / 2)
    assert np.all(np.tanh(z) * (1 + t * t) / 2 <= t + 1e-15)


def test_what_is_seen_tells_whether_home_is_in_reach():
    """Second route: follow the light that arrives now back to when it left; its stretching must equal the distance."""
    from scipy.integrate import quad
    for d in (0.05, 0.4, 0.95):
        from scipy.optimize import brentq
        ae = brentq(lambda a: quad(lambda b: 1 / b ** 2, a, 1)[0] - d, 0.3, 1)
        z = 1 / ae - 1
        assert z == pytest.approx(d, rel=1e-9)
        f = 2 * d / (1 - d)                                                # F/M0 with q = d
        assert rt.still_returnable(z, 1.01 * f, 1.0) and not rt.still_returnable(z, 0.99 * f, 1.0)
        assert rt.still_returnable(z, 0.99 * f, 1.0, partner=1e6)


def test_waiting_loses_home():
    f, d = 1.0, 0.1
    t = rt.time_left(d, f, 1.0)
    assert d * np.exp(t) == pytest.approx(rt.share(f, 1.0), rel=1e-12)
    assert rt.still_returnable(d * np.exp(0.99 * t), f, 1.0) and not rt.still_returnable(d * np.exp(1.01 * t), f, 1.0)


def test_with_matter_the_late_limit_is_reached():
    y = 0.7
    gap = [abs(rt.reach_in(y, lambda a: np.sqrt(e / a ** 3 + 1 - e)) - rt.reach(y)) for e in (0.3, 0.03, 0.003)]
    assert gap[0] > 5 * gap[1] > 25 * gap[2] > 0
