"""Physics tests for core/03_lanes/scalar_tensor/uet_muon_g2_route_b.py: route-B psi in the muon g-2."""
import importlib
import math

import pytest

pytestmark = pytest.mark.physics
mg = importlib.import_module("core.03_lanes.scalar_tensor.uet_muon_g2_route_b")


def test_light_scalar_limit_is_three_halves():
    """Known limit through the general integral: r -> 0 gives 3/2."""
    assert mg.loop_integral(1e-12) == pytest.approx(1.5, rel=1e-9)


@pytest.mark.parametrize("r", [50.0, 200.0, 1000.0])
def test_heavy_scalar_limit(r):
    """Known limit: r >> 1 gives (ln r^2 - 7/6) / r^2, with corrections of order ln r / r^4."""
    asym = (math.log(r * r) - 7.0 / 6.0) / (r * r)
    assert mg.loop_integral(r) == pytest.approx(asym, rel=5.0 * math.log(r) / r**2)


def test_equal_mass_closed_form():
    """Independent route at r = 1: the numerical integral equals sympy's exact integral of (1-x)^2 (1+x) / (1 - x + x^2)."""
    import sympy as sp
    x = sp.symbols("x")
    exact = float(sp.integrate((1 - x) ** 2 * (1 + x) / ((1 - x) ** 2 + x), (x, 0, 1)))
    assert mg.loop_integral(1.0) == pytest.approx(exact, rel=1e-10)


def test_contribution_scales_as_beta_squared():
    """Identity: Delta a ~ beta_s^2 at fixed m_psi."""
    a = mg.delta_a_virtual(1e-5, 1e-29)
    assert mg.delta_a_virtual(3e-5, 1e-29) == pytest.approx(9 * a, rel=1e-12)
