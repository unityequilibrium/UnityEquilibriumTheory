"""Physics tests for core/03_lanes/scalar_tensor/uet_psi_loop_mass.py: one-loop psi mass from route B and xi_c."""
import importlib
import math

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
pm = importlib.import_module("core.03_lanes.scalar_tensor.uet_psi_loop_mass")

_x, _b, _m, _mu, _xi, _M = sp.symbols("x b m mu xi M", positive=True)


def _cw(m2):
    return -(4 * 3 / (64 * sp.pi ** 2)) * m2 ** 2 * (sp.log(m2 / _mu ** 2) - sp.Rational(3, 2))


_LIN = sp.lambdify((_b, _m, _mu), sp.diff(_cw(_m ** 2 * sp.exp(2 * _b * _x)), _x, 2).subs(_x, 0), "mpmath")
_QUAD = sp.lambdify((_xi, _m, _mu, _M), sp.diff(_cw(_m ** 2 / (1 + _xi * _x ** 2 / _M ** 2)), _x, 2).subs(_x, 0), "mpmath")


def test_closed_forms_match_symbolic_second_derivative():
    """Derivation check at 25 random points: closed forms against sympy's second derivative of the CW potential."""
    rng = np.random.default_rng(11)
    for _ in range(25):
        m, mu, beta, xi, mbar = rng.uniform(0.2, 3), rng.uniform(0.2, 3), rng.uniform(-2, 2), rng.uniform(-3, 3), \
            rng.uniform(1, 5)
        lin = pm.dm2_linear(m, beta, mu=mu, mbar=mbar)
        quad = pm.dm2_quadratic(m, xi, mu=mu, mbar=mbar)
        assert abs(lin - float(_LIN(beta / mbar, m, mu))) <= 1e-10 * max(1.0, abs(lin))
        assert abs(quad - float(_QUAD(xi, m, mu, mbar))) <= 1e-10 * max(1.0, abs(quad))


def test_finite_difference_of_the_coded_potential():
    """Second route: central differences of cw_potential itself, converging at second order on 3 grids."""
    m, mu, beta, mbar = 1.3, 0.9, 0.7, 2.0
    exact = pm.dm2_linear(m, beta, mu=mu, mbar=mbar)
    v = lambda psi: pm.cw_potential(m ** 2 * math.exp(2 * beta * psi / mbar), mu)  # noqa: E731
    errs = []
    for h in (0.08, 0.04, 0.02):
        errs.append(abs((v(h) - 2 * v(0) + v(-h)) / h ** 2 - exact))
    orders = [math.log2(errs[i] / errs[i + 1]) for i in range(2)]
    assert all(1.8 < o < 2.2 for o in orders)


def test_mu_dependence_is_the_running_of_the_mass():
    """Identity: dV''/dln mu = 2 N_c b^2 m^4 / pi^2 at every mu (the scale dependence is pure running)."""
    m, beta, mbar = 1.1, 0.5, 1.0
    b = beta / mbar
    for mu in (0.3, 1.0, 4.0):
        h = 1e-4
        d = (pm.dm2_linear(m, beta, mu=mu * math.exp(h), mbar=mbar) - pm.dm2_linear(m, beta, mu=mu * math.exp(-h),
                                                                                    mbar=mbar)) / (2 * h)
        assert d == pytest.approx(2 * 3 * b ** 2 * m ** 4 / math.pi ** 2, rel=1e-8)


def test_quadratic_sign_follows_the_classical_matter_term():
    """xi_c > 0 lowers the mass, as m_eff^2 = m^2 - xi_c kappa (rho - 3p) does; zero coupling gives zero by the general path."""
    assert pm.dm2_quadratic(pm.M_TOP_EV, 1.0) < 0 < pm.dm2_quadratic(pm.M_TOP_EV, -1.0)
    assert pm.dm2_linear(pm.M_TOP_EV, 0.0) == 0.0 and pm.dm2_quadratic(pm.M_TOP_EV, 0.0) == 0.0


def test_natural_bounds_invert_the_floor():
    """beta_s_natural_max and xi_c_natural_max return couplings whose loop mass equals m_psi."""
    for mpsi in (1e-22, 1e-18, 1e-12):
        assert pm.natural_floor(pm.beta_s_natural_max(mpsi), 0.0) == pytest.approx(mpsi, rel=1e-12)
        assert pm.natural_floor(0.0, pm.xi_c_natural_max(mpsi)) == pytest.approx(mpsi, rel=1e-12)
