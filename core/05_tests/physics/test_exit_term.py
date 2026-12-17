"""Wave SW4: exit from the cycle window by a growth that peaks in the resource.

(a) Derivation checks at 20 random draws: quiet-state Jacobian equals finite differences of the log-free ODE
    and its eigenvalues are (-1/tau, G(P0), -gamma); coexistence point zeroes the right-hand side; closed-form
    Jacobian equals finite differences; coefficients equal np.poly.
(b) Known limit with order: h -> 0 recovers SW3's Hurwitz margin at order 1 in h.
(c) Identity: exit_supply is a root of G and the quiet state changes stability exactly there.
(d) Second route: the full nonlinear ODE shows the sequence steady turbulence -> cycle -> quiet state as the
    supply rises across the entry (Hopf) and exit (G(P0) = 0) supplies.
"""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_exit_term")
sw3 = importlib.import_module("docs.core.03_lanes.persistence.uet_cycle_term")
SEEDS = range(20)


def rhs_plain(y, p):
    P0, tau, c, g, Pc, h, inv_k, a, b, gamma, K = p
    P, E, V = y
    T = E / (1 + E / K)
    return np.array([(P0 - P) / tau - c * E, E * (m.growth(P, g, Pc, h) - inv_k * E) - a * V * T, V * (b * T - gamma)])


def fd(y, p):
    J = np.zeros((3, 3))
    for j in range(3):
        hstep = 1e-6 * max(abs(y[j]), 1e-3); e = np.zeros(3); e[j] = hstep
        J[:, j] = (rhs_plain(y + e, p) - rhs_plain(y - e, p)) / (2 * hstep)
    return J


def draw(seed, scale=1.0):
    rng = np.random.default_rng(9300 + seed)
    f = lambda: rng.uniform(0.9, 1.1)
    return (0.0, 10 * f(), 0.02 * f(), 1.0 * f(), 1.0, 0.12 * f() * scale, 0.05 * f(), 1.0 * f(), 1.0 * f(),
            0.5 * f(), 1.0 * f())


def with_supply(p, P0):
    return (P0,) + tuple(p[1:])


@pytest.mark.parametrize("seed", SEEDS)
def test_quiet_state_and_coexistence_derivation(seed):
    p = draw(seed)
    _, tau, c, g, Pc, h, inv_k, a, b, gamma, K = p
    Px = m.exit_supply(g, Pc, h)
    assert abs(m.growth(Px, g, Pc, h)) < 1e-12 * g * Px
    for P0 in (0.95 * Px, 1.05 * Px):
        q = with_supply(p, P0)
        Jq = m.quiet_jacobian(P0, tau, c, g, Pc, h, gamma)
        assert np.allclose(Jq, fd(np.array([P0, 0.0, 0.0]), q), rtol=1e-6, atol=1e-9)
        lam = np.sort(np.linalg.eigvals(Jq).real)
        assert np.allclose(lam, np.sort([-1 / tau, m.growth(P0, g, Pc, h), -gamma]), rtol=1e-12)
    assert m.growth(0.95 * Px, g, Pc, h) > 0 > m.growth(1.05 * Px, g, Pc, h)
    q = with_supply(p, 3.0)
    P, E, V = m.fixed_point(*q)
    assert V > 0 and np.max(np.abs(rhs_plain(np.array([P, E, V]), q))) < 1e-12 * 3.0
    J = m.jacobian(P, E, V, tau, c, g, Pc, h, inv_k, a, b, K)
    assert np.allclose(J, fd(np.array([P, E, V]), q), rtol=1e-6, atol=1e-9 * np.abs(J).max())
    poly = np.poly(J)
    A = m.char_coeffs(P, E, V, tau, c, g, h, inv_k, a, b, K)
    for k in range(3):
        assert abs(poly[k + 1] - A[k]) <= 1e-9 * max(abs(x) for x in A)


@pytest.mark.parametrize("seed", SEEDS)
def test_small_suppression_recovers_sw3(seed):
    p = draw(seed)
    _, tau, c, g, Pc, h, inv_k, a, b, gamma, K = p
    P0 = 2.0
    ref = sw3.hurwitz_margin((P0, tau, c, g, Pc, inv_k, a, b, gamma, K))
    errs = []
    for hh in (1e-3, 5e-4, 2.5e-4):
        errs.append(abs(m.hurwitz_margin((P0, tau, c, g, Pc, hh, inv_k, a, b, gamma, K)) - ref) / abs(ref))
    order = np.log2(errs[0] / errs[1]), np.log2(errs[1] / errs[2])
    assert min(order) > 0.9 and errs[2] < 1e-2


@pytest.mark.parametrize("seed", range(5))
def test_window_steady_cycle_quiet(seed):
    p = draw(seed)
    _, tau, c, g, Pc, h, inv_k, a, b, gamma, K = p
    Px = m.exit_supply(g, Pc, h)
    grid = np.linspace(1.2, Px, 300)
    vals = [m.hurwitz_margin(with_supply(p, x)) for x in grid]
    i = next(k for k in range(len(grid) - 1) if vals[k] > 0 >= vals[k + 1])
    Ph = m.entry_supply(p, grid[i], grid[i + 1])
    assert Ph < Px
    start = lambda P0: [0.9 * P0, 0.5, 0.5]
    assert m.classify(with_supply(p, 0.97 * Ph), start(0.97 * Ph)) == "L"
    mid = 0.5 * (Ph + Px)
    assert m.classify(with_supply(p, mid), start(mid)) == "cycle"
    assert m.classify(with_supply(p, 1.02 * Px), start(1.02 * Px)) == "H"
