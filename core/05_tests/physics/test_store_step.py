"""Physics tests for wave ST1 (03_lanes/persistence/uet_store_step.py): exact store step, death time, sharing, Strang order, and the
Patankar step's immortal members. References are independent high-precision integrations (solve_ivp, DOP853)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


st = load("persistence/uet_store_step.py")
RNG = np.random.default_rng(20261220)


def reference(F0, t, g, b, m, s=0.0):
    sol = solve_ivp(lambda _, F: st.rhs(F, g, b, m, s), (0.0, t), np.atleast_1d(F0), method="DOP853", rtol=1e-13, atol=1e-15)
    return sol.y[:, -1]


def test_exact_step_matches_integration_at_random_points():
    """Derivation check: one step of any size equals the integrated law (members that stay alive), 24 random cases, m above and
    below 1."""
    n = 0
    while n < 24:
        g, b = RNG.uniform(0.2, 2.0), RNG.uniform(0.2, 2.0)
        m = RNG.choice([RNG.uniform(0.1, 0.9), RNG.uniform(1.2, 3.0)])
        F0, dt = RNG.uniform(0.1, 5.0), RNG.uniform(0.05, 3.0)
        if st.death_time(np.array([F0]), g, b, m)[0] < 1.5 * dt:
            continue
        F1, _ = st.store_step(np.array([F0]), dt, g, b, m)
        assert abs(F1[0] / reference(F0, dt, g, b, m)[0] - 1.0) < 1e-10
        n += 1


def test_death_time_matches_quadrature():
    """Independent route: t_d = integral_0^F0 dF / (b F^m - g F), done by quadrature with the algebraic weight F^(-m) (20 random members
    below F*)."""
    for _ in range(20):
        g, b, m = RNG.uniform(0.2, 2.0), RNG.uniform(0.2, 2.0), RNG.uniform(0.1, 0.9)
        Fstar = (b / g) ** (1.0 / (1.0 - m))
        F0 = RNG.uniform(0.05, 0.95) * Fstar
        t_quad, _ = quad(lambda F: 1.0 / (b - g * F ** (1.0 - m)), 0.0, F0, weight="alg", wvar=(-m, 0.0), epsabs=0, epsrel=1e-13,
                         limit=200)
        assert abs(st.death_time(np.array([F0]), g, b, m)[0] / t_quad - 1.0) < 1e-10


def test_no_food_limit_through_general_path():
    """Known limit g -> 0 through the same code: the store burns down as u = u0 - (1-m) b t; m = 0 is the constant burn of OS1
    result 3 (death at F0/b)."""
    F0, b = 3.0, 0.7
    for g in (1e-12, 1e-10):
        assert abs(st.death_time(np.array([F0]), g, b, 0.0)[0] / (F0 / b) - 1.0) < 1e-8
        F1, _ = st.store_step(np.array([F0]), 2.0, g, b, 0.0)
        assert abs(F1[0] - (F0 - b * 2.0)) < 1e-9
    F1, t_die = st.store_step(np.array([F0]), 10.0, 0.0, b, 0.0)
    assert F1[0] == 0.0 and abs(t_die[0] - F0 / b) < 1e-12


def test_m_to_one_limit_is_exponential():
    """Known limit m -> 1 through the general Bernoulli path: F0 e^((g-b) t)."""
    F0, g, b, t = 2.0, 0.9, 0.4, 3.0
    exact = F0 * np.exp((g - b) * t)
    for eps in (1e-4, 1e-5):
        F1, _ = st.store_step(np.array([F0]), t, g, b, 1.0 - eps)
        assert abs(F1[0] / exact - 1.0) < 30 * eps


def test_carrying_store_for_m_above_one():
    """Identity: for m > 1 a long step lands on the carrying store (g/b)^(1/(m-1)) from above and below."""
    g, b, m = 1.3, 0.5, 2.0
    K = (g / b) ** (1.0 / (m - 1.0))
    F1, _ = st.store_step(np.array([0.01, 50.0]), 60.0, g, b, m)
    assert np.allclose(F1, K, rtol=1e-12)


def test_sharing_keeps_total_and_sign():
    """Conservation: sharing keeps the total of the living to rounding and never makes a store negative, for any step size."""
    for _ in range(20):
        F = RNG.uniform(0.0, 5.0, 12)
        F[RNG.integers(0, 12, 3)] = 0.0
        for dt in (1e-3, 1.0, 1e3):
            G = st.share_step(F, dt, RNG.uniform(0.1, 3.0))
            assert abs(G.sum() - F.sum()) < 1e-12 * F.sum()
            assert (G >= 0).all() and (G[F == 0] == 0).all()


def test_strang_step_is_second_order():
    """Convergence: the coupled law (store plus sharing) converges at order 2 over four grids against the reference."""
    F0 = np.array([1.5, 2.5, 4.0, 3.2])
    g, b, m, s, T = 0.8, 0.6, 0.5, 1.1, 4.0
    ref = reference(F0, T, g, b, m, s)
    errs = [np.abs(st.run(F0, T, n, g, b, m, s) - ref).max() for n in (10, 20, 40, 80)]
    orders = np.log2(np.array(errs[:-1]) / np.array(errs[1:]))
    assert (np.abs(orders - 2.0) < 0.15).all()


def test_patankar_death_is_late_and_first_order_while_exact_step_is_on_time():
    """Measured: for m < 1 the modified Patankar Euler step removes a dying member (below a floor of 1e-6 F0) late, with an error that
    falls about tenfold per tenfold smaller step (first order); the exact step empties it at the right time in one step of any size."""
    g, b, m, F0 = 0.5, 1.0, 0.5, 1.0
    td = st.death_time(np.array([F0]), g, b, m)[0]
    late = []
    for dt in (0.1, 0.01, 0.001):
        F, t = np.array([F0]), 0.0
        while F[0] > 1e-6 * F0:
            F, t = st.patankar_step(F, dt, g, b, m), t + dt
        late.append(t / td - 1.0)
    assert all(x > 0 for x in late)
    ratios = np.array(late[:-1]) / np.array(late[1:])
    assert ((ratios > 7) & (ratios < 13)).all()
    for big in (0.5 * td, 10 * td):
        F1, t_die = st.store_step(np.array([F0]), big, g, b, m)
        if big > td:
            assert F1[0] == 0.0 and abs(t_die[0] / td - 1.0) < 1e-14
        else:
            assert F1[0] > 0.0
