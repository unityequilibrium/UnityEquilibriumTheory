"""Wave RC2: eddies as a threshold consumer of two resources (contrast and stability).

(a) Derivation checks at 20 random draws: the closed-form steady flux (threshold and self-limited) equals the
    long-time solution of the route ODE (independent route); the pass-through e matches the response of the
    general steady state to a change of eta*.
(b) Known limits through the general code path: gamma -> 0 gives e -> 0 (RC1 pinning) with order 1 in gamma;
    B_v -> 0 gives e -> 1.
(c) Identities: with threshold eddies eta/S = s_c at every forcing (the pinned ratio), and dS/d eta* = e/s_c.
"""

from __future__ import annotations

import importlib
from math import inf, log

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_two_resource_routes")
SEEDS = range(20)


def draw(seed: int):
    rng = np.random.default_rng(2000 + seed)
    sc = rng.uniform(0.5, 1.5)
    S_s = rng.uniform(0.5, 2.0)
    eta_s = sc * S_s * rng.uniform(1.2, 3.0)  # supercritical forced state
    return eta_s, S_s, rng.uniform(0.3, 3.0), rng.uniform(0.3, 3.0), rng.uniform(0.1, 2.0), sc, rng.uniform(0.05, 2.0)


@pytest.mark.parametrize("seed", SEEDS)
def test_threshold_flux_equals_ode(seed: int) -> None:
    eta_s, S_s, Bh, Bv, gam, sc, _ = draw(seed)
    F = m.steady_flux(eta_s, S_s, Bh, Bv, gam, sc)
    assert m.integrate(eta_s, S_s, Bh, Bv, gam, sc, inf, 1e-3, 4e4) == pytest.approx(F, rel=1e-7)


@pytest.mark.parametrize("seed", SEEDS)
def test_selflimited_flux_equals_ode(seed: int) -> None:
    eta_s, S_s, Bh, Bv, gam, sc, k = draw(seed)
    F = m.steady_flux(eta_s, S_s, Bh, Bv, gam, sc, k)
    eta, S = m.resources(F, eta_s, S_s, Bh, Bv, gam)
    assert eta / S == pytest.approx(sc + F / k, rel=1e-12)
    assert m.integrate(eta_s, S_s, Bh, Bv, gam, sc, k, 1e-3, 4e4) == pytest.approx(F, rel=1e-7)


@pytest.mark.parametrize("seed", SEEDS)
def test_ratio_pinned_and_pass_through(seed: int) -> None:
    eta_s, S_s, Bh, Bv, gam, sc, _ = draw(seed)
    d = 0.05 * eta_s  # the model is linear, so a finite step is exact
    st = []
    for e in (eta_s, eta_s + d):
        F = m.steady_flux(e, S_s, Bh, Bv, gam, sc)
        st.append(m.resources(F, e, S_s, Bh, Bv, gam))
    for eta, S in st:
        assert eta / S == pytest.approx(sc, rel=1e-12)
    e_num = (st[1][0] - st[0][0]) / d
    assert e_num == pytest.approx(m.pass_through(Bh, Bv, gam, sc), rel=1e-10)
    assert (st[1][1] - st[0][1]) / d == pytest.approx(e_num / sc, rel=1e-10)


def test_gamma_to_zero_recovers_one_resource_pinning() -> None:
    eta_s, S_s, Bh, Bv, sc, d = 2.0, 1.0, 1.0, 1.0, 1.0, 0.1
    gams = [1e-2, 1e-3, 1e-4]
    es = []
    for gam in gams:
        F0 = m.steady_flux(eta_s, S_s, Bh, Bv, gam, sc)
        F1 = m.steady_flux(eta_s + d, S_s, Bh, Bv, gam, sc)
        es.append(((eta_s + d - F1 / Bh) - (eta_s - F0 / Bh)) / d)
    orders = [log(es[i] / es[i + 1]) / log(gams[i] / gams[i + 1]) for i in range(2)]
    assert all(0.99 < p < 1.01 for p in orders)


def test_free_stability_limit() -> None:
    for Bv, tol in ((1e-2, 2e-2), (1e-4, 2e-4)):
        assert abs(1.0 - m.pass_through(1.0, Bv, 0.5, 1.0)) < tol


def test_subcritical_has_no_eddies() -> None:
    assert m.steady_flux(0.9, 1.0, 1.0, 1.0, 0.5, 1.0) == 0.0
    assert m.steady_flux(0.9, 1.0, 1.0, 1.0, 0.5, 1.0, k=0.3) == 0.0
