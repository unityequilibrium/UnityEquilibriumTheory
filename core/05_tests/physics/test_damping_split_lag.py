"""Physics tests for SW8 (uet_damping_split_lag): lag between gradient and storms for two damping placements."""

import importlib

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_damping_split_lag")
SEEDS = range(20)


def draw(seed):
    rng = np.random.default_rng(9100 + seed)
    w0sq = rng.uniform(0.02, 0.1)
    D = rng.uniform(0.05, 1.8) * np.sqrt(w0sq)
    tau_b = rng.uniform(1.5 / D, 200.0)
    return w0sq, D, tau_b, rng.uniform(0.0, 1.0)


@pytest.mark.parametrize("seed", SEEDS)
def test_lyapunov_identity(seed):
    w0sq, D, tau_b, q_b = draw(seed)
    for p in m.placements(w0sq, D, tau_b):
        A = m.drift(*p)
        S = m.stationary_cov(A, q_b, 1.0)
        R = A @ S + S @ A.T + np.diag([q_b, 1.0])
        assert np.max(np.abs(R)) < 1e-10 * np.max(np.abs(S))
        assert S[0, 0] > 0 and S[1, 1] > 0 and np.linalg.det(S) > 0


@pytest.mark.parametrize("seed", SEEDS)
def test_same_frequency_and_decay_for_both_placements(seed):
    w0sq, D, tau_b, _ = draw(seed)
    for p in m.placements(w0sq, D, tau_b):
        A = m.drift(*p)
        assert abs(np.trace(A) + D) < 1e-12 * D
        assert abs(np.linalg.det(A) - w0sq) < 1e-12 * w0sq


@pytest.mark.parametrize("seed", SEEDS)
def test_lagged_covariance_by_ode_second_route(seed):
    # Second route: the lagged covariance column obeys dC/dtau = A C with C(0) = S.
    w0sq, D, tau_b, q_b = draw(seed)
    A = m.drift(*m.placements(w0sq, D, tau_b)[1])
    S = m.stationary_cov(A, q_b, 1.0)
    T = 15.0
    sol = solve_ivp(lambda t, y: A @ y, (0, T), S[:, 0], rtol=1e-12, atol=1e-14)
    direct = sol.y[1, -1] / np.sqrt(S[0, 0] * S[1, 1])
    assert abs(m.cross_corr(T, A, S) - direct) < 1e-8


@pytest.mark.parametrize("seed", SEEDS)
def test_lag_independent_of_storm_scale(seed):
    # Rescaling F (a -> s a, c -> c / s) must not change the normalised lag when noise acts on F only.
    w0sq, D, tau_b, _ = draw(seed)
    gamma, delta, a, c = m.placements(w0sq, D, tau_b)[1]
    tmax = 2 * np.pi / np.sqrt(w0sq)
    l1 = m.peak_lag(m.drift(gamma, delta, a, c), m.stationary_cov(m.drift(gamma, delta, a, c)), tmax)[0]
    A2 = m.drift(gamma, delta, 3.7 * a, c / 3.7)
    l2 = m.peak_lag(A2, m.stationary_cov(A2), tmax)[0]
    assert abs(l1 - l2) < 1e-6 * max(1.0, abs(l1))


def test_quarter_period_limit():
    # Weak, equal damping on both stores: the lag tends to a quarter period through the general code path.
    w0 = 0.2
    errs = []
    for eps in (4e-3, 2e-3, 1e-3):
        A = m.drift(eps, eps, w0, w0)
        S = m.stationary_cov(A, 1.0, 1.0)
        lag = m.peak_lag(A, S, 2 * np.pi / w0, n=20001)[0]
        errs.append(abs(lag - 0.5 * np.pi / w0) / (0.5 * np.pi / w0))
    # First-order convergence in the damping (error halves when eps halves), and the Richardson
    # extrapolation lands on the quarter period.
    assert abs(errs[0] / errs[1] - 2.0) < 0.02 and abs(errs[1] / errs[2] - 2.0) < 0.02
    assert abs(2 * errs[2] - errs[1]) < 1e-4


def test_storm_self_damping_shortens_the_lag():
    # Physical ordering: moving damping from the gradient to the storms shortens the lag, for every BAM-like
    # case tried (frequency 0.05 per day^2, decay 0.15-0.35 per day, radiative time 20-80 days).
    for D in (0.15, 0.25, 0.35):
        for tau_b in (20.0, 40.0, 80.0):
            for q_b in (0.0, 0.5, 1.0):
                (lf, _), (ls, _) = m.lags(0.05, D, tau_b, q_b=q_b)
                assert 0.0 < ls < lf
