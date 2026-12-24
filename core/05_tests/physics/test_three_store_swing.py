"""Wave SW2: gradient -> turbulence -> zonal flow.

(a) Derivation checks at 20 random draws: the fixed point zeroes the full right-hand side; the closed-form
    Jacobian equals finite differences; (A1, A2, A3) equal the coefficients of the numerical characteristic
    polynomial; A2 equals the closed form of step 4.
(b) Identity: with gamma = 1/tau, A2 = G0/tau over four decades of a, b, c and inv_k.
(c) Physics identity: the Routh-Hurwitz margin is positive and every eigenvalue has a negative real part.
(d) Second route with convergence: the small-swing period of the nonlinear ODE equals 2 pi/Im(lambda); and
    as the damping scale eps falls, |omega^2 - A2|/A2 falls at order >= 1.
"""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_three_store_swing")
SEEDS = range(20)


def draw(seed):
    rng = np.random.default_rng(8100 + seed)
    while True:
        Pc = rng.uniform(0.5, 1.5)
        P0 = Pc * rng.uniform(2.0, 4.0)
        tau, c, g = rng.uniform(1, 20), rng.uniform(0.05, 1.0), rng.uniform(0.5, 3.0)
        inv_k, a, b, gamma = rng.uniform(0.01, 1.0), rng.uniform(0.2, 2.0), rng.uniform(0.5, 3.0), rng.uniform(0.05, 1.0)
        p = (P0, tau, c, g, Pc, inv_k, a, b, gamma)
        P, E, V = m.fixed_point(*p)
        if P > Pc and V > 0:
            return p


@pytest.mark.parametrize("seed", SEEDS)
def test_fixed_point_jacobian_and_coefficients(seed):
    p = draw(seed)
    P0, tau, c, g, Pc, inv_k, a, b, gamma = p
    P, E, V = m.fixed_point(*p)
    f = m.rhs(0.0, [P, E, V], *p)
    assert max(abs(x) for x in f) < 1e-12 * max(P0, 1.0)
    J = m.jacobian(P, E, V, tau, c, g, inv_k, a, b)
    y = np.array([P, E, V]); Jn = np.zeros((3, 3))
    for j in range(3):
        h = 1e-6 * y[j]; e = np.zeros(3); e[j] = h
        Jn[:, j] = (np.array(m.rhs(0, y + e, *p)) - np.array(m.rhs(0, y - e, *p))) / (2 * h)
    assert np.allclose(J, Jn, rtol=1e-6, atol=1e-9 * np.abs(J).max())
    poly = np.poly(J)
    A = m.char_coeffs(E, V, tau, c, g, inv_k, a, b)
    for k in range(3):
        assert abs(poly[k + 1] - A[k]) <= 1e-10 * max(abs(A[k]), 1e-12)
    assert abs(m.A2_closed(P0, tau, c, g, Pc, inv_k, b, gamma) - A[1]) <= 1e-10 * A[1]


@pytest.mark.parametrize("seed", SEEDS)
def test_matched_damping_gives_constant_free_frequency(seed):
    rng = np.random.default_rng(8300 + seed)
    Pc = rng.uniform(0.5, 1.5); P0 = Pc * rng.uniform(3.0, 5.0); tau = rng.uniform(2, 20); g = rng.uniform(0.5, 3)
    ref = g * (P0 - Pc) / tau
    for scale in np.logspace(-2, 2, 5):
        c, inv_k, a, b = 0.1 * scale, 0.1 / scale, 0.5 * scale, 2.0 * scale
        p = (P0, tau, c, g, Pc, inv_k, a, b, 1.0 / tau)
        P, E, V = m.fixed_point(*p)
        if not (P > Pc and V > 0):
            continue
        A2 = m.char_coeffs(E, V, tau, c, g, inv_k, a, b)[1]
        assert abs(A2 - ref) <= 1e-10 * ref


@pytest.mark.parametrize("seed", SEEDS)
def test_always_stable_no_limit_cycle(seed):
    p = draw(seed)
    P0, tau, c, g, Pc, inv_k, a, b, gamma = p
    P, E, V = m.fixed_point(*p)
    A1, A2, A3 = m.char_coeffs(E, V, tau, c, g, inv_k, a, b)
    assert A1 > 0 and A3 > 0 and m.hurwitz_margin(A1, A2, A3) > 0
    assert np.max(np.linalg.eigvals(m.jacobian(P, E, V, tau, c, g, inv_k, a, b)).real) < 0


def weak(seed, eps):
    rng = np.random.default_rng(8500 + seed)
    Pc = rng.uniform(0.5, 1.5); P0 = Pc * rng.uniform(3.0, 5.0)
    r0, c0, k0 = rng.uniform(0.5, 2.0), rng.uniform(0.2, 1.0), rng.uniform(0.2, 1.0)
    g, a, b, gamma = rng.uniform(0.5, 2), rng.uniform(0.5, 2), rng.uniform(1, 3), rng.uniform(0.2, 1.0)
    return (P0, 1.0 / (eps * r0), eps * c0, g, Pc, eps * k0, a, b, gamma)


@pytest.mark.parametrize("seed", SEEDS)
def test_small_swing_period_and_weak_damping_limit(seed):
    p = weak(seed, 0.05)
    Tm, Tl = m.measured_period(p, eps=1e-4)
    assert abs(Tm - Tl) / Tl < 2e-3
    errs = []
    for eps in (0.08, 0.04, 0.02):
        q = weak(seed, eps)
        P, E, V = m.fixed_point(*q)
        J = m.jacobian(P, E, V, q[1], q[2], q[3], q[5], q[6], q[7])
        w2 = float(np.max(np.abs(np.linalg.eigvals(J).imag))) ** 2
        A2 = m.char_coeffs(E, V, q[1], q[2], q[3], q[5], q[6], q[7])[1]
        errs.append(abs(w2 - A2) / A2)
    order = np.log2(errs[0] / errs[1]), np.log2(errs[1] / errs[2])
    assert min(order) > 0.9
