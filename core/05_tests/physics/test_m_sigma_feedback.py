"""Physics tests for wave MS1 (core/03_lanes/persistence/uet_m_sigma_feedback.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics

ms = importlib.import_module("core.03_lanes.persistence.uet_m_sigma_feedback")
RNG = np.random.default_rng(20261205)


def _points(n=20):
    return list(zip(RNG.uniform(0.3, 5.0, n), RNG.uniform(0.0, 1.0, n), RNG.uniform(20.0, 2000.0, n)))


@pytest.mark.parametrize("x,eps,w", _points())
def test_steady_solution_solves_the_equations(x, eps, w):
    """Derivation check: R = v t, p = a v^2 t, E = (2/3) eps x w t makes every equation an identity."""
    if eps == 0.0 and x <= 1.0:
        pytest.skip("no steady expansion")
    for t in (0.7, 3.1):
        y = ms.steady_state(t, x, eps, w)
        d = ms.rhs(t, list(y) + [0.0, 0.0, 0.0], x, eps, w)[:3]
        assert np.allclose(d, y / t, rtol=1e-12, atol=0.0)


@pytest.mark.parametrize("x,t0,r0,v0", list(zip(RNG.uniform(0.2, 4.0, 20), RNG.uniform(0.01, 1.0, 20),
                                                  RNG.uniform(0.01, 1.0, 20), RNG.uniform(0.5, 3.0, 20))))
def test_momentum_limit_through_the_integrator(x, t0, r0, v0):
    """Known limit through the general path: eps = 0 must follow the closed form R(t) of a linearly growing push."""
    d_stop = math.inf if x >= 1.0 else SHELL_STOP(x, r0, v0)
    t1 = t0 + min(5.0, 0.9 * d_stop)
    sol = ms.run(x, 0.0, 300.0, t0, t1, r0, v0)
    assert abs(sol.y[0, -1] / ms.momentum_radius(t1, x, t0, r0, v0) - 1.0) < 1e-10


def SHELL_STOP(x, r0, v0):
    return ms.SHELL_A * r0 * v0 / (4.0 * (1.0 - x))


def test_below_m_sigma_the_shell_falls_back():
    """Identity: with eps = 0 and M < M_sigma the push is weaker than the weight; the shell turns at p0 / 4(1 - x)."""
    x, r0, v0 = 0.8, 0.5, 1.0
    t_turn = SHELL_STOP(x, r0, v0)
    sol = ms.run(x, 0.0, 300.0, 0.0, 1.5 * t_turn, r0, v0)
    p = sol.sol(t_turn)[1]
    assert abs(p) < 1e-9 * ms.SHELL_A * r0 * v0
    assert sol.y[1, -1] < 0.0


@pytest.mark.parametrize("x,eps,w", _points())
def test_energy_is_conserved(x, eps, w):
    """Conservation: energy put in = shell kinetic + bubble + swept-up loss + work against gravity."""
    sol = ms.run(max(x, 1.2), eps, w, 0.1, 20.0, 0.2, 1.0)
    assert ms.energy_residual(sol, max(x, 1.2), eps, w) < 1e-9


def test_late_time_speed_converges_to_steady():
    """Convergence: from a start off the steady solution, the mean speed R/t approaches the steady speed as 1/t
    (order 1 over three times), and the instantaneous speed faster still."""
    x, eps, w = 2.0, 0.05, 150.0
    vs = ms.steady_speed(x, eps, w)
    times = [1e2, 1e3, 1e4]
    sol = ms.run(x, eps, w, 1.0, times[-1], 0.5, 0.3 * vs, t_eval=times)
    errs = [abs(sol.y[0, i] / times[i] - vs) for i in range(3)]
    orders = [math.log10(errs[i] / errs[i + 1]) for i in range(2)]
    assert all(0.99 < o < 1.01 for o in orders)
    inst = [abs(sol.y[1, i] / (ms.SHELL_A * sol.y[0, i]) - vs) for i in range(3)]
    assert inst[2] < inst[1] < inst[0] < errs[0]


@pytest.mark.parametrize("eps,w", list(zip(RNG.uniform(0.0, 1.0, 20), RNG.uniform(20.0, 2000.0, 20))))
def test_critical_ratio_is_the_steady_speed(eps, w):
    """Second route: the closed-form critical mass, put back into the root solver, gives v = beta sigma."""
    beta = 1.3
    x = ms.critical_ratio(beta, eps, w)
    if eps == 0.0:
        assert abs(ms.steady_speed(x, eps, w) - beta) < 1e-12
    else:
        assert abs(ms.steady_speed(x, eps, w) / beta - 1.0) < 1e-12


@pytest.mark.parametrize("eps", [0.0, 0.003, 0.02, 0.1, 1.0])
def test_slope_from_finite_differences(eps):
    """d ln M / d ln sigma at fixed wind speed equals 4 + q/(1+q); 4 exactly when the wind is burned."""
    s, h = 200.0, 1e-5
    m = lambda sg: ms.critical_mass_msun(sg, 1.0, eps)
    num = (math.log(m(s * math.exp(h))) - math.log(m(s * math.exp(-h)))) / (2 * h)
    assert abs(num - ms.local_slope(1.0, eps, ms.wind_ratio(s))) < 1e-8
    if eps == 0.0:
        assert abs(num - 4.0) < 1e-8


def test_slope_tends_to_five_when_the_wind_is_kept():
    vals = [ms.local_slope(1.0, 1.0, w) for w in (1e2, 1e4, 1e6)]
    assert vals[0] < vals[1] < vals[2] < 5.0
    assert 5.0 - vals[2] < 1e-5


def test_energy_driven_speed_scales_as_cube_root():
    """eps = 1, v >> sigma: v / sigma ∝ w^(1/3), so the speed goes as sigma^(2/3) at fixed v_w."""
    v1, v2 = ms.steady_speed(1.0, 1.0, 1e9), ms.steady_speed(1.0, 1.0, 1e12)
    assert abs(math.log(v2 / v1) / math.log(1e3) - 1.0 / 3.0) < 1e-3


def test_reproduces_king_number():
    """External check: King & Nealon 2020 eq. 2 quote M_sigma ≈ 3e8 Msun at 200 km/s; ours within 10%."""
    assert abs(ms.m_sigma_msun(200.0) / 3e8 - 1.0) < 0.1


def test_shell_takes_a_small_part_of_the_wind_power():
    """With eps = 0 the shell receives 2 v / v_w of the wind power: about 2% at x = 2, sigma = 200 km/s."""
    w = ms.wind_ratio(200.0)
    v = ms.steady_speed(2.0, 0.0, w)
    assert abs(v - math.sqrt(2.0)) < 1e-14
    assert 0.015 < 2 * v / w < 0.025
