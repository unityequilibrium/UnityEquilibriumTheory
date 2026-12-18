"""Wave SW5: a consumer that raises its own supply (storms that help keep their own gradient).

(a) Derivation checks at 20 random draws: the storm state zeroes the right-hand side; the closed-form Jacobian
    equals finite differences; det and trace equal the closed forms; det = -g E H'(E).
(b) Known limit with order: a -> 0 recovers the no-help state E0 = (P0 - Pc)/A_c at order 1 in a.
(c) Identities: with help, E* > E0 at the same supply; for a > A_c the fold supply has H = H' = 0 and lies below
    Pc, with two storm states between P_fold and Pc; for a < A_c there is no storm state below Pc.
(d) Second routes with the full nonlinear ODE: hysteresis (same supply, two end states from two starts), and
    the measured swing period of a small perturbation equals 2 pi / sqrt(det - trace^2/4).
"""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_self_supply")
SEEDS = range(20)


def draw(seed, help_frac=None):
    rng = np.random.default_rng(1000 + seed)
    tau = rng.uniform(2.0, 10.0)
    c = rng.uniform(0.5, 2.0)
    g = rng.uniform(0.5, 2.0)
    Pc = rng.uniform(0.5, 1.5)
    inv_k = rng.uniform(0.01, 0.1)
    K = rng.uniform(0.5, 2.0)
    Ac = m.critical_help(tau, c, g, inv_k)
    frac = rng.uniform(0.0, 0.8) if help_frac is None else help_frac
    a = frac * Ac
    P0 = Pc + rng.uniform(0.5, 2.0)
    return dict(P0=P0, tau=tau, c=c, g=g, Pc=Pc, inv_k=inv_k, a=a, K=K)


def fd_jac(p, y, h=1e-7):
    args = (p["P0"], p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"], p["a"], p["K"])
    J = np.zeros((2, 2))
    for j in range(2):
        e = np.zeros(2); e[j] = h
        J[:, j] = (np.array(m.rhs(0, y + e, *args)) - np.array(m.rhs(0, y - e, *args))) / (2 * h)
    return J


def state(p):
    roots = m.storm_states(p["P0"], p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"], p["a"], p["K"])
    assert len(roots) == 1
    E = roots[0]
    return np.array([p["Pc"] + p["inv_k"] * E / p["g"], E])


@pytest.mark.parametrize("seed", SEEDS)
def test_storm_state_zeroes_rhs(seed):
    p = draw(seed)
    y = state(p)
    r = m.rhs(0, y, p["P0"], p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"], p["a"], p["K"])
    assert np.max(np.abs(r)) < 1e-10


@pytest.mark.parametrize("seed", SEEDS)
def test_jacobian_det_trace_closed_forms(seed):
    p = draw(seed)
    y = state(p)
    J = m.jacobian(p["P0"], y[1], p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"], p["a"], p["K"])
    assert np.allclose(J, fd_jac(p, y), rtol=1e-6, atol=1e-8)
    det = m.det_closed(y[1], p["tau"], p["c"], p["g"], p["inv_k"], p["a"], p["K"])
    tr = m.trace_closed(y[1], p["tau"], p["inv_k"])
    assert abs(det - np.linalg.det(J)) <= 1e-10 * max(1.0, abs(det))
    assert abs(tr - np.trace(J)) <= 1e-12 * max(1.0, abs(tr))
    dH = m.dH(y[1], p["tau"], p["c"], p["g"], p["inv_k"], p["a"], p["K"])
    assert abs(det - (-p["g"] * y[1] * dH)) <= 1e-10 * max(1.0, abs(det))


@pytest.mark.parametrize("seed", SEEDS)
def test_no_help_limit_order_one(seed):
    p = draw(seed, help_frac=0.0)
    E0 = m.no_help_state(p["P0"], p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"])
    assert abs(state(p)[1] - E0) <= 1e-10 * E0
    Ac = m.critical_help(p["tau"], p["c"], p["g"], p["inv_k"])
    errs = []
    for f in (1e-2, 5e-3, 2.5e-3):
        q = dict(p, a=f * Ac)
        errs.append(abs(state(q)[1] - E0))
    ratios = [errs[0] / errs[1], errs[1] / errs[2]]
    assert all(abs(r - 2.0) < 0.05 for r in ratios)


@pytest.mark.parametrize("seed", SEEDS)
def test_help_gives_more_storms_at_same_supply(seed):
    p = draw(seed)
    if p["a"] == 0.0:
        pytest.skip("no help in this draw")
    E0 = m.no_help_state(p["P0"], p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"])
    assert state(p)[1] > E0


@pytest.mark.parametrize("seed", SEEDS)
def test_fold_below_threshold_with_strong_help(seed):
    p = draw(seed, help_frac=1.5 + 0.1 * seed)
    args = (p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"], p["a"], p["K"])
    Pf, Ef = m.fold_supply(*args)
    assert Pf < p["Pc"]
    assert abs(m.H(Ef, Pf, *args)) < 1e-12
    assert abs(m.dH(Ef, p["tau"], p["c"], p["g"], p["inv_k"], p["a"], p["K"])) < 1e-12
    assert abs(m.det_closed(Ef, p["tau"], p["c"], p["g"], p["inv_k"], p["a"], p["K"])) < 1e-10
    P_mid = 0.5 * (Pf + p["Pc"])
    roots = m.storm_states(P_mid, *args)
    assert len(roots) == 2
    dets = [m.det_closed(E, p["tau"], p["c"], p["g"], p["inv_k"], p["a"], p["K"]) for E in roots]
    assert dets[0] < 0.0 < dets[1]  # lower branch saddle, upper branch stable
    assert m.storm_states(Pf - 0.05 * (p["Pc"] - Pf), *args) == []


@pytest.mark.parametrize("seed", SEEDS)
def test_no_storms_below_threshold_with_weak_help(seed):
    p = draw(seed)
    args = (p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"], p["a"], p["K"])
    assert m.fold_supply(*args) is None
    assert m.storm_states(p["Pc"] - 0.1, *args) == []


@pytest.mark.parametrize("seed", range(5))
def test_ode_hysteresis(seed):
    p = draw(seed, help_frac=2.0)
    args = (p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"], p["a"], p["K"])
    Pf, _ = m.fold_supply(*args)
    P_mid = 0.5 * (Pf + p["Pc"])
    upper = max(m.storm_states(P_mid, *args))
    hi = m.settle(P_mid, [p["Pc"], 2.0 * upper], *args)
    lo = m.settle(P_mid, [P_mid, 1e-6], *args)
    assert abs(hi[1] - upper) < 1e-5 * upper
    assert lo[1] < 1e-8


@pytest.mark.parametrize("seed", range(5))
def test_swing_period_matches_linear_frequency(seed):
    p = draw(seed)
    p.update(tau=20.0, inv_k=0.005)
    y = state(p)
    args = (p["P0"], p["tau"], p["c"], p["g"], p["Pc"], p["inv_k"], p["a"], p["K"])
    w2 = m.swing_w2(y[1], p["tau"], p["c"], p["g"], p["inv_k"], p["a"], p["K"])
    assert w2 > 0.0
    from scipy.integrate import solve_ivp
    T = 2 * np.pi / np.sqrt(w2)
    t = np.linspace(0, 6 * T, 60001)
    sol = solve_ivp(m.rhs, (0, t[-1]), [y[0] + 1e-6 * y[0], y[1]], args=args, t_eval=t, rtol=1e-11, atol=1e-14)
    x = sol.y[0] - y[0]
    up = np.nonzero((x[:-1] < 0) & (x[1:] >= 0))[0]
    tc = t[up] - x[up] * (t[up + 1] - t[up]) / (x[up + 1] - x[up])
    assert len(tc) >= 3
    assert abs(np.mean(np.diff(tc)) - T) < 1e-3 * T
