"""Wave RC4: baroclinicity store plus eddy store (predator-prey) on the RC2 route equation.

(a) Derivation checks at 20 random draws: the fixed point equals the long-time ODE state; the closed-form
    Jacobian equals a numerical one; the closed-form swing frequency equals the period measured from a small
    oscillation of the full ODE.
(b) Known limits with convergence order: weak damping gives period 2 pi/sqrt(c g F) (order 1 in the damping);
    fast refill at fixed kappa = c tau_b returns RC3's one-variable motion (order 1 in tau_b).
"""

from __future__ import annotations

import importlib
from math import log, pi

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_baroclinic_store")
SEEDS = range(20)


def draw(seed: int):
    rng = np.random.default_rng(4000 + seed)
    sc = rng.uniform(0.5, 1.5)
    bs = sc * rng.uniform(1.5, 3.0)
    return bs, sc, rng.uniform(2.0, 20.0), rng.uniform(0.2, 2.0), rng.uniform(0.5, 3.0), rng.uniform(2.0, 20.0)


@pytest.mark.parametrize("seed", SEEDS)
def test_fixed_point_equals_ode(seed: int) -> None:
    bs, sc, tau, c, g, k = draw(seed)
    b0, F0 = m.fixed_point(bs, sc, tau, c, k)
    _, rate = m.swing(bs, sc, tau, c, g, k)
    t = np.array([0.0, 60.0 / rate])
    y = m.run([1.2 * b0, 0.5 * F0], t, bs, sc, tau, c, g, k)
    assert y[0, -1] == pytest.approx(b0, rel=1e-8)
    assert y[1, -1] == pytest.approx(F0, rel=1e-8)


@pytest.mark.parametrize("seed", SEEDS)
def test_jacobian(seed: int) -> None:
    bs, sc, tau, c, g, k = draw(seed)
    y0 = np.array(m.fixed_point(bs, sc, tau, c, k))
    J = np.zeros((2, 2))
    for j in range(2):
        dy = np.zeros(2)
        dy[j] = 1e-20
        J[:, j] = np.imag(np.array(m.rhs(0.0, y0 + 1j * dy, bs, sc, tau, c, g, k))) / 1e-20
    assert np.allclose(J, m.jacobian(bs, sc, tau, c, g, k), rtol=1e-12, atol=1e-14)


@pytest.mark.parametrize("seed", SEEDS)
def test_swing_frequency_from_ode(seed: int) -> None:
    bs, sc, tau, c, g, k = draw(seed)
    w, rate = m.swing(bs, sc, tau, c, g, k)
    if w == 0.0:
        pytest.skip("overdamped draw")
    b0, F0 = m.fixed_point(bs, sc, tau, c, k)
    t = np.linspace(0.0, 3 * 2 * pi / w, 60001)
    y = m.run([b0 * (1 + 1e-6), F0], t, bs, sc, tau, c, g, k)
    x = y[0] - b0
    zc = np.where(np.sign(x[:-1]) != np.sign(x[1:]))[0]  # every zero crossing is half a period apart
    tc = t[zc] - x[zc] * (t[zc + 1] - t[zc]) / (x[zc + 1] - x[zc])
    keep = np.exp(-rate * tc) > 1e-4  # stay above integration noise
    period = 2 * np.mean(np.diff(tc[keep]))
    assert period == pytest.approx(2 * pi / w, rel=1e-4)


def test_weak_damping_period_order_one() -> None:
    bs, sc, c, g = 2.0, 1.0, 1.0, 1.0
    errs, eps = [], [1e-2, 5e-3, 2.5e-3]
    for e in eps:  # damping terms 1/tau and gF/k scale with e
        tau, k = 1.0 / e, 1.0 / e
        w, _ = m.swing(bs, sc, tau, c, g, k)
        errs.append(abs(2 * pi / w - m.weak_damping_period(bs, sc, tau, c, g, k)) / (2 * pi / w))
    orders = [log(errs[i] / errs[i + 1]) / log(eps[i] / eps[i + 1]) for i in range(2)]
    assert all(0.9 < p < 1.1 for p in orders)


def test_fast_refill_returns_rc3() -> None:
    bs, sc, kappa, g, k = 2.0, 1.0, 0.5, 1.0, 2.0
    t = np.linspace(0.0, 20.0, 401)
    errs, taus = [], [1e-2, 5e-3, 2.5e-3]
    for tau in taus:
        F_start = 0.2
        b_start = bs - kappa * F_start  # start on the slow manifold's leading order
        y = m.run([b_start, F_start], t, bs, sc, tau, kappa / tau, g, k)
        Fq = m.run_quasi_static(F_start, t, bs, sc, kappa, g, k)
        errs.append(np.max(np.abs(y[1] - Fq)))
    orders = [log(errs[i] / errs[i + 1]) / log(taus[i] / taus[i + 1]) for i in range(2)]
    assert all(0.9 < p < 1.1 for p in orders)


@pytest.mark.parametrize("seed", SEEDS)
def test_measurable_period_is_large_k_limit(seed: int) -> None:
    bs, sc, tau, c, g, _ = draw(seed)
    sigma_E = g * (bs - sc)
    target = m.period_measurable(tau, sigma_E)
    ks = [1e4, 1e5, 1e6]
    errs = [abs(m.weak_damping_period(bs, sc, tau, c, g, k) - target) / target for k in ks]
    orders = [log(errs[i] / errs[i + 1]) / log(ks[i + 1] / ks[i]) for i in range(2)]
    assert all(0.95 < p < 1.05 for p in orders)


@pytest.mark.parametrize("seed", SEEDS)
def test_linearised_pair_is_moon_eq51(seed: int) -> None:
    bs, sc, tau, c, g, k = draw(seed)
    J = m.jacobian(bs, sc, tau, c, g, k)
    r, gam, lam = m.moon_parameters(bs, sc, tau, c, g, k)
    # characteristic polynomial s^2 - tr(J) s + det(J) against s^2 + (1/r + gamma) s + (gamma + lambda)/r
    assert -np.trace(J) == pytest.approx(1 / r + gam, rel=1e-13)
    assert np.linalg.det(J) == pytest.approx((gam + lam) / r, rel=1e-12)


@pytest.mark.parametrize("seed", SEEDS)
def test_memory_time_tied_to_forcing(seed: int) -> None:
    bs, sc, tau, c, g, k = draw(seed)
    r, _, lam = m.moon_parameters(bs, sc, tau, c, g, k)
    assert m.memory_time_from_forcing(lam, tau, g * (bs - sc)) == pytest.approx(r, rel=1e-13)


@pytest.mark.parametrize("seed", SEEDS)
def test_natural_frequency_set_by_forcing_alone(seed: int) -> None:
    bs, sc, tau, c, g, k = draw(seed)
    D = np.linalg.det(m.jacobian(bs, sc, tau, c, g, k))
    assert D == pytest.approx(m.natural_frequency_sq(bs, sc, tau, g), rel=1e-12)
    # independent of the eddy constants c and k
    D2 = np.linalg.det(m.jacobian(bs, sc, tau, 3.7 * c, g, 0.3 * k))
    assert D2 == pytest.approx(D, rel=1e-12)
