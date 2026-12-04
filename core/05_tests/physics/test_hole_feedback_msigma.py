"""Physics tests for wave MS1 (core/03_lanes/persistence/uet_hole_feedback_msigma.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics

ms = importlib.import_module("core.03_lanes.persistence.uet_hole_feedback_msigma")
RNG = np.random.default_rng(20261205)
KPC = 3.086e21


def _sig(n=20):
    return 10 ** RNG.uniform(np.log10(30e5), np.log10(400e5), n)


@pytest.mark.parametrize("sigma", _sig())
def test_weight_is_same_at_every_radius(sigma):
    """Identity of the isothermal sphere: G M(R) M_g(R) / R^2 = 4 f_g sigma^4 / G for every R."""
    for r in 10 ** RNG.uniform(19, 23, 5):
        assert abs(ms.weight(r, sigma) / (4 * ms.F_G * sigma**4 / ms.G) - 1) < 1e-12


@pytest.mark.parametrize("k", range(20))
def test_msigma_closed_form_against_balance(k):
    """Derivation check: King's M_sigma equals the numerically solved push = weight balance."""
    sigma, fg, kap = _sig(1)[0], RNG.uniform(0.02, 0.3), RNG.uniform(0.2, 0.4)
    r = 10 ** RNG.uniform(19, 23)
    assert abs(ms.m_sigma_from_balance(sigma, r, fg, kap) / ms.m_sigma(sigma, fg, kap) - 1) < 1e-10


@pytest.mark.parametrize("k", range(20))
def test_cooled_shell_closed_form(k):
    """Derivation check: d(R Rdot)/dt = 2 sigma^2 (mu - 1) integrated by the general shell code (eps = 0)."""
    sigma = _sig(1)[0]
    mu = RNG.uniform(0.3, 3.0)
    r0, v0 = RNG.uniform(0.05, 0.5) * KPC, RNG.uniform(50e5, 500e5)
    t = 0.5 * r0 / sigma
    if mu < 1:   # stay before the turnaround
        t = min(t, 0.5 * r0 * v0 / (sigma**2 * (1 - mu)))
    sol = ms.shell(mu * ms.m_sigma(sigma), sigma, r0, v0, t)
    assert abs(sol.y[0, -1] / ms.r_closed(t, mu, sigma, r0, v0) - 1) < 1e-10


@pytest.mark.parametrize("mu", RNG.uniform(0.05, 5.0, 20))
def test_stall_or_escape_switches_at_m_sigma(mu):
    """Known limit through the general right-hand side: d(R Rdot)/dt has the sign of mu - 1 at any radius."""
    sigma = _sig(1)[0]
    r, v = RNG.uniform(0.05, 2) * KPC, RNG.uniform(10e5, 300e5)
    y = [r, ms.m_gas(r, sigma) * v, 0.0]
    dr, dp, _ = ms.rhs(0.0, y, mu * ms.m_sigma(sigma), sigma)
    a = 2 * ms.F_G * sigma**2 / ms.G
    d_rrdot = dp / a                     # d/dt (R Rdot) = (1/a) d/dt (M_g Rdot)
    assert abs(d_rrdot / (2 * sigma**2 * (mu - 1)) - 1) < 1e-10


def test_rk4_converges_fourth_order():
    sigma, r0, v0 = 200e5, 0.1 * KPC, 300e5
    t, mu = 0.4 * r0 / sigma, 1.7
    ref = ms.r_closed(t, mu, sigma, r0, v0)
    errs = [abs(ms.rk4_radius(mu * ms.m_sigma(sigma), sigma, r0, v0, t, n) - ref) for n in (8, 16, 32)]
    orders = [math.log2(errs[i] / errs[i + 1]) for i in range(2)]
    assert min(orders) > 3.7


@pytest.mark.parametrize("lmu", RNG.uniform(-3, 1, 20))
def test_kept_wind_reaches_self_similar_speed(lmu):
    """Attractor: the uncooled shell tends to R = v t with 3 f_g sigma^2 v (v^2 + 2 sigma^2)/G = (eta/2) L,
    and passes exactly 2/3 of the wind power to the gas as P dV/dt."""
    sigma = _sig(1)[0]
    m = 10**lmu * ms.m_sigma(sigma)
    vs = ms.v_self_similar(m, sigma)
    r0 = 0.01 * KPC
    sol = ms.shell(m, sigma, r0, vs, 2e4 * r0 / vs, eps=1.0)
    r, p, e = sol.y[:, -1]
    v = p / ms.m_gas(r, sigma)
    assert v > 0
    assert abs(v / vs - 1) < 1e-6
    pdv = 4 * math.pi * r**2 * e / (2 * math.pi * r**3) * v
    assert abs(pdv / (0.5 * ms.ETA * ms.luminosity(m)) - 2 / 3) < 1e-5


def test_kept_wind_has_no_mass_threshold():
    """An uncooled wind drives the gas out even from a hole 1e4 times below M_sigma."""
    sigma = 200e5
    assert ms.v_self_similar(1e-4 * ms.m_sigma(sigma), sigma) > 0


def test_gravity_drops_out_for_fast_shells():
    """Known limit: with v >> sigma the 2 sigma^2 term is negligible; the gap closes as v grows."""
    sigma = 200e5
    gaps = [abs(ms.v_self_similar(f * ms.m_sigma(sigma), sigma) /
                ms.v_self_similar(f * ms.m_sigma(sigma), sigma, gravity=False) - 1) for f in (1, 1e3, 1e6)]
    assert gaps[0] > gaps[1] > gaps[2]
    assert gaps[2] < 1e-5


def test_reproduces_king_numbers():
    """External check: M_sigma ~ 3e8 sigma_200^4 M_sun and v_out ~ 1230 km/s (King & Nealon 2020 eqs. 2 and 11)."""
    n = ms.report()
    assert abs(n.m_sigma_200 / 3e8 - 1) < 0.1
    assert abs(n.v_forward_200 / 1230 - 1) < 0.01


@pytest.mark.parametrize("sigma", _sig(5))
def test_msigma_scales_as_fourth_power(sigma):
    assert abs(ms.m_sigma(2 * sigma) / ms.m_sigma(sigma) - 16) < 1e-10
