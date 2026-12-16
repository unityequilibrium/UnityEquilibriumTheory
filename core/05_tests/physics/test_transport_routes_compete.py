"""Wave RC1: heat-transport routes sharing one Carnot contrast (layer-3 competition in the two-box climate).

(a) Derivation checks at 20 random draws: the steady state of the route equation (fixed point, steps 2-3)
    equals the long-time solution of the route ODE (independent route); one self-limited route matches the
    closed-form quadratic root (step 5); the box inverse x(eta) inverts eta(F).
(b) Known limits: threshold routes pin eta at theta_min, so d eta/d T0* = 0 (Tilman), while a self-limited
    route has d eta/d T0* > 0; as k -> infinity the self-limited contrast tends to 0 with order 1 in 1/k.
(c) Identities: at steady state total work F eta equals total friction (Lorenz W = D); a pinned system lies
    right of the work peak exactly when theta_min < eta_W.
"""

from __future__ import annotations

import importlib
from math import inf, log

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_transport_routes_compete")
R = m.Route
SEEDS = range(20)


def draw(seed: int):
    rng = np.random.default_rng(1000 + seed)
    T0s, T1s, B = 1.0, rng.uniform(0.6, 0.9), rng.uniform(0.5, 2.0)
    eta0 = 1.0 - T1s
    routes = [
        R(theta=rng.uniform(0.05, 0.5) * eta0, k=inf, g=rng.uniform(0.5, 2.0)),
        R(theta=rng.uniform(0.3, 0.9) * eta0, k=inf, g=rng.uniform(0.5, 2.0)),
        R(theta=rng.uniform(0.0, 0.6) * eta0, k=rng.uniform(0.05, 1.0), g=rng.uniform(0.5, 2.0)),
    ]
    return T0s, T1s, B, routes


@pytest.mark.parametrize("seed", SEEDS)
def test_inverse_box_relation(seed: int) -> None:
    T0s, T1s, B, _ = draw(seed)
    for F in np.linspace(0.0, 0.4 * B * (T0s - T1s), 7):
        assert m.F_of_eta(m.eta_of_F(F, T0s, T1s, B), T0s, T1s, B) == pytest.approx(F, rel=1e-12, abs=1e-14)


@pytest.mark.parametrize("seed", SEEDS)
def test_fixed_point_equals_ode(seed: int) -> None:
    T0s, T1s, B, routes = draw(seed)
    eta, flux = m.steady_state(routes, T0s, T1s, B)
    out = m.integrate(routes, T0s, T1s, B, [1e-3] * 3, t_end=4e4)
    total = sum(out)
    assert total == pytest.approx(sum(flux), rel=1e-6)
    for got, want in zip(out, flux):
        assert abs(got - want) <= 1e-6 * total  # the loser of the threshold pair is excluded
    assert m.eta_of_F(total, T0s, T1s, B) == pytest.approx(eta, rel=1e-6)


@pytest.mark.parametrize("seed", SEEDS)
def test_single_selflimited_closed_form(seed: int) -> None:
    T0s, T1s, B, _ = draw(seed)
    k = 0.05 + seed * 0.07
    eta, _ = m.steady_state([R(0.0, k)], T0s, T1s, B)
    assert eta == pytest.approx(m.single_selflimited_eta(k, T0s, T1s, B), rel=1e-10)


@pytest.mark.parametrize("seed", SEEDS)
def test_work_equals_friction(seed: int) -> None:
    T0s, T1s, B, routes = draw(seed)
    _, flux = m.steady_state(routes, T0s, T1s, B)
    W = m.total_work(routes, flux, T0s, T1s, B)
    assert W == pytest.approx(m.total_friction(routes, flux), rel=1e-11)


def test_threshold_pins_contrast_selflimit_does_not() -> None:
    T1s, B, h = 0.75, 1.0, 1e-4
    pinned = [R(0.05, inf), R(0.12, inf)]
    soft = [R(0.0, 0.4)]
    d_pin = (m.steady_state(pinned, 1.0 + h, T1s, B)[0] - m.steady_state(pinned, 1.0 - h, T1s, B)[0]) / (2 * h)
    d_soft = (m.steady_state(soft, 1.0 + h, T1s, B)[0] - m.steady_state(soft, 1.0 - h, T1s, B)[0]) / (2 * h)
    assert abs(d_pin) < 1e-12
    assert d_soft > 0.05
    # more forcing still moves more heat in the pinned case
    F_hi = sum(m.steady_state(pinned, 1.0 + h, T1s, B)[1])
    F_lo = sum(m.steady_state(pinned, 1.0 - h, T1s, B)[1])
    assert F_hi > F_lo


def test_large_k_limit_order_one() -> None:
    T0s, T1s, B = 1.0, 0.7, 1.0
    ks = [1e3, 1e4, 1e5]
    errs = [abs(m.single_selflimited_eta(k, T0s, T1s, B) - B * (T0s - T1s) / (2 * k)) * k for k in ks]
    # eta * k -> B (a - c)/2; the remaining error in eta*k falls as 1/k
    orders = [log(errs[i] / errs[i + 1]) / log(ks[i + 1] / ks[i]) for i in range(2)]
    assert all(0.95 < p < 1.05 for p in orders)


@pytest.mark.parametrize("seed", SEEDS)
def test_pinned_side_of_work_peak(seed: int) -> None:
    T0s, T1s, B, routes = draw(seed)
    th = min(r.theta for r in routes[:2])
    eta, flux = m.steady_state(routes[:2], T0s, T1s, B)
    F_W, _ = m.wp.work_peak_closed_form(T0s, T1s, B)
    assert eta == pytest.approx(th, rel=1e-14)
    assert (sum(flux) > F_W) == (th < m.work_peak_eta(T0s, T1s, B))
