"""Wave SW1: swing frequency of a consumer store on a refilled resource.

(a) Derivation checks at 20 random draws: det and trace from the fixed-point formulas equal the closed-form
    Jacobian; the closed-form Jacobian equals a finite-difference Jacobian of the ODE (second route); the
    fixed point is a zero of the full right-hand side.
(b) Known limits through the general code path: RC4 (linear growth, intake free of R) gives sigma_E/tau_b and
    matches the RC4 module; the Monod chemostat (inv_k = 0) gives the field's D (S0 - S*) mu'(S*) with the
    closed-form S* = Ks D/(mu_max - D).
(c) Identity: with linear growth and R-free intake the determinant does not depend on the self-limit inv_k
    over four decades; with resource-limited intake it does (the boundary of the identity).
(d) Second route: the period of a small swing of the full nonlinear ODE equals 2 pi/omega_d, with the error
    falling at least linearly with the perturbation size.
"""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_store_resource_swing")
rc4 = importlib.import_module("docs.core.03_lanes.persistence.uet_baroclinic_store")
SEEDS = range(20)


def draw(seed):
    rng = np.random.default_rng(7100 + seed)
    R0 = rng.uniform(1.0, 5.0)
    tau = rng.uniform(1.0, 30.0)
    c, Ku = rng.uniform(0.2, 2.0), rng.uniform(0.1, 2.0)
    g1, gmax, Kg = rng.uniform(0.0, 0.5), rng.uniform(0.2, 2.0), rng.uniform(0.1, 2.0)
    mloss = 0.3 * m.G(R0, g1, gmax, Kg, 0.0)
    inv_k = rng.uniform(0.01, 1.0)
    return R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k


@pytest.mark.parametrize("seed", SEEDS)
def test_det_trace_formulas_match_jacobian(seed):
    R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k = draw(seed)
    R, F = m.fixed_point(R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k)
    J = m.jacobian(R, F, tau, c, Ku, g1, gmax, Kg, inv_k)
    detJ = J[0, 0] * J[1, 1] - J[0, 1] * J[1, 0]
    assert abs(m.det_formula(R, F, R0, tau, c, Ku, g1, gmax, Kg, mloss) - detJ) <= 1e-10 * abs(detJ)
    assert abs(m.trace_formula(R, F, tau, c, Ku, g1, gmax, Kg, mloss) - np.trace(J)) <= 1e-10 * abs(np.trace(J))
    f = m.rhs(0.0, [R, F], R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k)
    assert abs(f[0]) < 1e-11 * R0 / tau and abs(f[1]) < 1e-11 * F


@pytest.mark.parametrize("seed", SEEDS)
def test_jacobian_against_finite_differences(seed):
    p = draw(seed)
    R, F = m.fixed_point(*p)
    R0, tau, c, Ku, g1, gmax, Kg, mloss, inv_k = p
    J = m.jacobian(R, F, tau, c, Ku, g1, gmax, Kg, inv_k)
    Jn = np.zeros((2, 2))
    y = np.array([R, F])
    for j in range(2):
        h = 1e-6 * y[j]
        e = np.zeros(2); e[j] = h
        Jn[:, j] = (np.array(m.rhs(0, y + e, *p)) - np.array(m.rhs(0, y - e, *p))) / (2 * h)
    assert np.allclose(J, Jn, rtol=1e-6, atol=1e-9 * np.abs(J).max())


@pytest.mark.parametrize("seed", SEEDS)
def test_rc4_limit_through_general_path(seed):
    rng = np.random.default_rng(7300 + seed)
    sc = rng.uniform(0.5, 1.5); bs = sc * rng.uniform(1.5, 3.0)
    tau, c, g, k = rng.uniform(2, 20), rng.uniform(0.2, 2), rng.uniform(0.5, 3), rng.uniform(2, 20)
    p = (bs, tau, c, 0.0, g, 0.0, 1.0, g * sc, g / k)  # u = c, G = g (b - s_c), inv_k = g/k
    R, F = m.fixed_point(*p)
    d = m.det_formula(R, F, bs, tau, c, 0.0, g, 0.0, 1.0, g * sc)
    ref = rc4.natural_frequency_sq(bs, sc, tau, g)
    assert abs(d - ref) <= 1e-10 * ref
    assert abs(d - np.linalg.det(rc4.jacobian(bs, sc, tau, c, g, k))) <= 1e-9 * ref
    assert abs(d - m.det_linear_free_intake(bs, tau, g, g * sc)) <= 1e-10 * ref


@pytest.mark.parametrize("seed", SEEDS)
def test_chemostat_limit(seed):
    rng = np.random.default_rng(7500 + seed)
    mu, Ks, Y = rng.uniform(0.5, 2.0), rng.uniform(0.1, 2.0), rng.uniform(0.2, 1.0)
    D = mu * rng.uniform(0.1, 0.7)
    S0 = Ks * D / (mu - D) * rng.uniform(2.0, 10.0)
    p = (S0, 1.0 / D, mu / Y, Ks, 0.0, mu, Ks, D, 0.0)
    S, x = m.fixed_point(*p)
    S_ref = Ks * D / (mu - D)
    assert abs(S - S_ref) <= 1e-10 * S_ref and abs(x - Y * (S0 - S_ref)) <= 1e-9 * Y * S0
    ref = D * (S0 - S_ref) * mu * Ks / (Ks + S_ref) ** 2
    assert abs(m.det_formula(S, x, S0, 1.0 / D, mu / Y, Ks, 0.0, mu, Ks, D) - ref) <= 1e-9 * ref


@pytest.mark.parametrize("seed", SEEDS)
def test_det_free_of_self_limit_only_for_linear_growth_and_free_intake(seed):
    R0, tau, c, Ku, g1, gmax, Kg, mloss, _ = draw(seed)
    g1 = g1 + 0.1
    mloss = 0.4 * g1 * R0
    ref = m.det_linear_free_intake(R0, tau, g1, mloss)
    dets = []
    for ik in np.logspace(-2, 2, 9):
        R, F = m.fixed_point(R0, tau, c, 0.0, g1, 0.0, 1.0, mloss, ik)
        dets.append(m.det_formula(R, F, R0, tau, c, 0.0, g1, 0.0, 1.0, mloss))
    assert max(abs(d - ref) for d in dets) <= 1e-10 * ref
    lim = []
    for ik in (0.01, 1.0):
        R, F = m.fixed_point(R0, tau, c, Ku, g1, 0.0, 1.0, mloss, ik)
        lim.append(m.det_formula(R, F, R0, tau, c, Ku, g1, 0.0, 1.0, mloss))
    assert abs(lim[0] - lim[1]) > 1e-2 * abs(lim[1])


def underdamped(seed):
    rng = np.random.default_rng(7700 + seed)
    while True:
        R0, tau = rng.uniform(1, 5), rng.uniform(10, 60)
        p = (R0, tau, rng.uniform(0.2, 2), rng.uniform(0.1, 2), rng.uniform(0.0, 0.3),
             rng.uniform(0.2, 1.0), rng.uniform(0.1, 2), 0.0, rng.uniform(0.001, 0.05))
        p = p[:7] + (0.3 * m.G(R0, p[4], p[5], p[6], 0.0), p[8])
        R, F = m.fixed_point(*p)
        J = m.jacobian(R, F, *p[1:7], p[8])
        dt, tr = np.linalg.det(J), np.trace(J)
        w = m.swing_frequency(dt, tr)
        if np.isfinite(w) and abs(tr) / 2 * 2 * np.pi / w < 1.5:
            return p


@pytest.mark.parametrize("seed", SEEDS)
def test_small_swing_period_matches_linear_frequency(seed):
    p = underdamped(seed)
    errs = []
    for eps in (4e-3, 1e-3):
        Tm, Tl = m.measured_period(*p, eps=eps)
        errs.append(abs(Tm - Tl) / Tl)
    assert errs[1] < 2e-3
    assert errs[1] <= errs[0] / 2 + 1e-6
