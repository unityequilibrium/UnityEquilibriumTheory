"""Wave RC3: algebraic eddy-flux closure F = k (eta/S - s_c)^+ from the RC2 route equation.

(a) Derivation checks at 20 random draws: the closure evaluated at the RC2 steady resources returns the RC2
    steady flux; the relaxation rate lambda equals the numerical derivative of the route growth rate.
(b) Convergence: under slowly varying forcing the route-minus-closure error falls with order 1 in omega on
    three grids. Known limit: k -> infinity recovers RC2's threshold flux with order 1 in 1/k.
"""

from __future__ import annotations

import importlib
from math import log

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_eddy_closure")
rc2 = m.rc2
SEEDS = range(20)


def draw(seed: int):
    rng = np.random.default_rng(3000 + seed)
    sc = rng.uniform(0.5, 1.5)
    S_s = rng.uniform(0.5, 2.0)
    eta_s = sc * S_s * rng.uniform(1.2, 3.0)
    return eta_s, S_s, rng.uniform(0.3, 3.0), rng.uniform(0.3, 3.0), rng.uniform(0.1, 2.0), sc, rng.uniform(0.05, 2.0)


@pytest.mark.parametrize("seed", SEEDS)
def test_closure_reproduces_steady_flux(seed: int) -> None:
    eta_s, S_s, Bh, Bv, gam, sc, k = draw(seed)
    F = rc2.steady_flux(eta_s, S_s, Bh, Bv, gam, sc, k)
    eta, S = rc2.resources(F, eta_s, S_s, Bh, Bv, gam)
    assert m.closure(eta, S, k, sc) == pytest.approx(F, rel=1e-12)


@pytest.mark.parametrize("seed", SEEDS)
def test_relaxation_rate(seed: int) -> None:
    eta_s, S_s, Bh, Bv, gam, sc, k = draw(seed)
    g = 0.7
    F = rc2.steady_flux(eta_s, S_s, Bh, Bv, gam, sc, k)

    def growth(Fx):  # dF/dt
        eta, S = rc2.resources(Fx, eta_s, S_s, Bh, Bv, gam)
        return g * Fx * (eta / S - sc - Fx / k)

    h = 1e-6 * F
    num = -(growth(F + h) - growth(F - h)) / (2 * h)
    eta, S = rc2.resources(F, eta_s, S_s, Bh, Bv, gam)
    assert m.relaxation_rate(F, eta, S, Bh, Bv, gam, k, g) == pytest.approx(num, rel=1e-7)


def test_lag_error_first_order_in_omega() -> None:
    eta0, A, S_s, Bh, Bv, gam, sc, k, g = 2.0, 0.2, 1.0, 1.0, 1.0, 0.5, 1.0, 0.5, 1.0
    errs = []
    omegas = [4e-2, 2e-2, 1e-2]
    for w in omegas:
        t, Fr, Fq = m.run_forced(eta0, A, w, S_s, Bh, Bv, gam, sc, k, g, t_end=4 * 2 * np.pi / w)
        late = t > 2 * 2 * np.pi / w  # after the start-up transient
        errs.append(np.max(np.abs(Fr[late] - Fq[late])) / np.ptp(Fq[late]))
    orders = [log(errs[i] / errs[i + 1]) / log(omegas[i] / omegas[i + 1]) for i in range(2)]
    assert all(0.9 < p < 1.1 for p in orders)


def test_large_k_tends_to_threshold_flux() -> None:
    args = (2.0, 1.0, 1.0, 1.0, 0.5, 1.0)
    F_th = m.threshold_flux(*args)
    ks = [1e2, 1e3, 1e4]
    errs = [abs(rc2.steady_flux(*args, k) - F_th) for k in ks]
    orders = [log(errs[i] / errs[i + 1]) / log(ks[i + 1] / ks[i]) for i in range(2)]
    assert all(0.95 < p < 1.05 for p in orders)
