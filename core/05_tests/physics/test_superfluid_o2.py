"""Physics tests for wave H6 (03_lanes/open_system/uet_superfluid_o2.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest
from scipy.optimize import minimize_scalar

pytestmark = pytest.mark.physics
so = importlib.import_module("core.03_lanes.open_system.uet_superfluid_o2")
RNG = np.random.default_rng(6006)
PTS = [(float(RNG.uniform(1.01, 3.0)), float(RNG.uniform(0.5, 1.5)), float(RNG.uniform(0.05, 2.0))) for _ in range(20)]
PTS = [(mu * m, m, lam) for mu, m, lam in PTS]


@pytest.mark.parametrize("mu,m,lam", PTS)
def test_pressure_is_stationary_lagrangian(mu, m, lam):
    """Derivation check: P(mu) is the maximum of L over the condensate size rho."""
    res = minimize_scalar(lambda r: -so.lagrangian_rho(r, mu, m, lam), bounds=(0.0, 10.0 * math.sqrt(mu * mu / lam)),
                          method="bounded", options={"xatol": 1e-12})
    assert -res.fun == pytest.approx(so.pressure(mu, m, lam), rel=1e-9)
    assert res.x**2 == pytest.approx(so.rho0_sq(mu, m, lam), rel=1e-5)


@pytest.mark.parametrize("mu,m,lam", PTS)
def test_density_is_mu_derivative(mu, m, lam):
    """Thermodynamic identity: n = dP/dmu."""
    h = 1e-6 * mu
    dP = (so.pressure(mu + h, m, lam) - so.pressure(mu - h, m, lam)) / (2 * h)
    assert dP == pytest.approx(so.density(mu, m, lam), rel=1e-8)


@pytest.mark.parametrize("mu,m,lam", PTS)
def test_goldstone_is_sound_two_routes(mu, m, lam):
    """Symmetry: the Goldstone slope from fluctuations equals the EFT sound speed n/(mu dn/dmu) and the closed form."""
    c2 = so.cs2_closed(mu, m)
    assert so.cs2_eft(mu, m, lam) == pytest.approx(c2, rel=1e-8)
    assert so.cs2_fluct(mu, m, lam) == pytest.approx(c2, rel=1e-7)


@pytest.mark.parametrize("mu,m,lam", PTS[:10])
def test_gapped_mode(mu, m, lam):
    """The second root at k = 0 has gap w^2 = 2 lam rho0^2 + 4 mu^2."""
    assert so.dispersion(1e-9, mu, m, lam)[1] ** 2 == pytest.approx(so.gap2(mu, m, lam), rel=1e-10)


def test_sound_speed_limits():
    """Known limits: c_s^2 -> 1/3 when mu >> m (radiation-like), -> 0 as mu -> m (dilute, Bogoliubov)."""
    assert so.cs2_closed(1e4, 1.0) == pytest.approx(1 / 3, rel=1e-7)
    assert so.cs2_closed(1.0 + 1e-6, 1.0) < 1e-6


@pytest.mark.parametrize("mu,m,lam", PTS[:8])
def test_landau_critical_speed_is_sound(mu, m, lam):
    """No rotons at tree level: min w/k of the gapless branch equals c_s."""
    assert so.landau_critical_speed(mu, m, lam) ** 2 == pytest.approx(so.cs2_closed(mu, m), rel=1e-6)


@pytest.mark.parametrize("T", [1e-3, 2e-3, 4e-3])
def test_phonon_gas_thermodynamics(T):
    """Known limit: linear phonons give s = 2 pi^2 T^3/(45 c^3), rho_n = T s/c^2; the full branch agrees at T << gap."""
    mu, m, lam = 1.2, 1.0, 0.3
    c = math.sqrt(so.cs2_closed(mu, m))
    s_a, rn_a = so.phonon_analytic(T, c)
    s_l, rn_l = so.phonon_thermo(T, lambda k: c * k)
    assert s_l == pytest.approx(s_a, rel=1e-6)
    assert rn_l == pytest.approx(rn_a, rel=1e-6)
    s_f, rn_f = so.phonon_thermo(T, lambda k: so.dispersion(k, mu, m, lam)[0])
    assert s_f == pytest.approx(s_a, rel=50 * T)


def test_phonon_corrections_shrink_with_T():
    """Convergence: the full-branch correction to s falls as T^2 (dispersion curvature)."""
    mu, m, lam = 1.2, 1.0, 0.3
    c = math.sqrt(so.cs2_closed(mu, m))
    d = [abs(so.phonon_thermo(T, lambda k: so.dispersion(k, mu, m, lam)[0])[0] / so.phonon_analytic(T, c)[0] - 1)
         for T in (8e-3, 4e-3, 2e-3)]
    assert d[0] / d[1] == pytest.approx(4.0, rel=0.1)
    assert d[1] / d[2] == pytest.approx(4.0, rel=0.1)


@pytest.mark.parametrize("c", list(RNG.uniform(0.1, 0.9, size=10)))
def test_second_sound_low_temperature_limit(c):
    """Landau: with a phonon normal fluid and rho_s -> rho, second sound u2 -> c/sqrt(3)."""
    T, rho = 1e-3, 1.0
    s, rn = so.phonon_analytic(T, c)
    u2 = so.second_sound2(T, s, 3 * s, rho, rho - rn, rn)
    assert u2 == pytest.approx(c * c / 3 * (rho - rn) / rho, rel=1e-12)


@pytest.mark.parametrize("mu,m,lam", PTS)
def test_psi_force_same_as_h1(mu, m, lam):
    """Consistency with H1: the force on the superfluid is (1/2) g_c rho0^2 grad psi, the H1 formula with <|chi|^2> -> rho0^2."""
    g_c, grad = 1e-3, np.array([0.3, -1.0, 0.5])
    f = so.psi_force_superfluid(mu, m, lam, g_c, grad)
    np.testing.assert_allclose(f, 0.5 * g_c * so.rho0_sq(mu, m, lam) * grad, rtol=1e-6)
