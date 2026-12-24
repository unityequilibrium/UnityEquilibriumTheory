"""Wave SW3: finite transfer capacity gives the cycle that SW2 lacks.

(a) Derivation checks at 20 random draws: fixed point zeroes the right-hand side; closed-form Jacobian equals
    finite differences; its (2,2) entry equals the escape feedback D; (A1, A2, A3) equal np.poly coefficients.
(b) Known limit with convergence order: K -> infinity recovers SW2's coefficients at order 1 in 1/K.
(c) Identity: at the Hopf supply the leading pair is +/- i sqrt(A2) and D > 0 there.
(d) Second route: the full nonlinear ODE settles just below the Hopf supply and keeps swinging just above it.
"""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_cycle_term")
sw2 = importlib.import_module("docs.core.03_lanes.persistence.uet_three_store_swing")
SEEDS = range(20)


def draw(seed, P0=None):
    rng = np.random.default_rng(9100 + seed)
    tau, c, g, Pc = rng.uniform(5, 20), rng.uniform(0.01, 0.05), rng.uniform(0.5, 2.0), 1.0
    inv_k, a, b, gamma, K = rng.uniform(0.02, 0.1), rng.uniform(0.5, 2), rng.uniform(0.5, 2), 0.0, rng.uniform(0.5, 2)
    gamma = b * K * rng.uniform(0.2, 0.6)
    E = (gamma / b) / (1 - gamma / (b * K))
    P0min = Pc + c * tau * E + inv_k * E / g
    return (P0min * (1.5 if P0 is None else P0), tau, c, g, Pc, inv_k, a, b, gamma, K), P0min


@pytest.mark.parametrize("seed", SEEDS)
def test_fixed_point_jacobian_coefficients(seed):
    p, _ = draw(seed)
    P0, tau, c, g, Pc, inv_k, a, b, gamma, K = p
    P, E, V = m.fixed_point(*p)
    assert V > 0
    f = m.rhs(0.0, [P, E, V], *p)
    assert max(abs(x) for x in f) < 1e-12 * max(P0, E * V, 1.0)
    J = m.jacobian(P, E, V, tau, c, g, Pc, inv_k, a, b, K)
    y = np.array([P, E, V]); Jn = np.zeros((3, 3))
    for j in range(3):
        h = 1e-6 * y[j]; e = np.zeros(3); e[j] = h
        Jn[:, j] = (np.array(m.rhs(0, y + e, *p)) - np.array(m.rhs(0, y - e, *p))) / (2 * h)
    assert np.allclose(J, Jn, rtol=1e-6, atol=1e-9 * np.abs(J).max())
    assert abs(J[1, 1] - m.escape_feedback(E, V, inv_k, a, K)) <= 1e-10 * np.abs(J).max()
    poly = np.poly(J)
    A = m.char_coeffs(E, V, tau, c, g, inv_k, a, b, K)
    for k in range(3):
        assert abs(poly[k + 1] - A[k]) <= 1e-9 * max(abs(x) for x in A)


@pytest.mark.parametrize("seed", SEEDS)
def test_large_capacity_recovers_sw2(seed):
    p, _ = draw(seed)
    P0, tau, c, g, Pc, inv_k, a, b, gamma, _K = p
    gamma = 0.3 * b
    q2 = (P0 + 1.0, tau, c, g, Pc, inv_k, a, b, gamma)
    P, E, V = sw2.fixed_point(*q2)
    ref = np.array(sw2.char_coeffs(E, V, tau, c, g, inv_k, a, b))
    errs = []
    for K in (1e2, 2e2, 4e2):
        q = q2 + (K,)
        P, E, V = m.fixed_point(*q)
        errs.append(np.max(np.abs(np.array(m.char_coeffs(E, V, tau, c, g, inv_k, a, b, K)) - ref) / np.abs(ref)))
    order = np.log2(errs[0] / errs[1]), np.log2(errs[1] / errs[2])
    assert min(order) > 0.9 and errs[2] < 1e-1


def bracket(p, P0min):
    grid = P0min * np.linspace(1.001, 6.0, 400)
    vals = [m.hurwitz_margin((x,) + tuple(p[1:])) for x in grid]
    for i in range(len(grid) - 1):
        if vals[i] > 0 >= vals[i + 1]:
            return grid[i], grid[i + 1]
    return None


@pytest.mark.parametrize("seed", SEEDS)
def test_hopf_point_pure_imaginary_pair(seed):
    p, P0min = draw(seed)
    br = bracket(p, P0min)
    assert br is not None, "no Hopf crossing on the supply path"
    PH = m.hopf_supply(p, *br)
    q = (PH,) + tuple(p[1:])
    P0, tau, c, g, Pc, inv_k, a, b, gamma, K = q
    P, E, V = m.fixed_point(*q)
    lam = np.linalg.eigvals(m.jacobian(P, E, V, tau, c, g, Pc, inv_k, a, b, K))
    A1, A2, A3 = m.char_coeffs(E, V, tau, c, g, inv_k, a, b, K)
    pair = lam[np.argmax(np.abs(lam.imag))]
    assert abs(pair.real) < 1e-8 * abs(pair.imag)
    assert abs(abs(pair.imag) - np.sqrt(A2)) < 1e-8 * np.sqrt(A2)
    assert m.escape_feedback(E, V, inv_k, a, K) > 0


@pytest.mark.parametrize("seed", range(5))
def test_nonlinear_settles_below_and_cycles_above(seed):
    p, P0min = draw(seed)
    PH = m.hopf_supply(p, *bracket(p, P0min))
    below = m.late_swing((PH * 0.97,) + tuple(p[1:]))
    above = m.late_swing((PH * 1.05,) + tuple(p[1:]))
    assert below < 1e-4
    assert above > 1e-2
