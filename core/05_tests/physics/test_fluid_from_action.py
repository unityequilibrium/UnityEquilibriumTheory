"""Physics tests for wave H1 (03_lanes/open_system/uet_fluid_from_action.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
fl = importlib.import_module("core.03_lanes.open_system.uet_fluid_from_action")
RNG = np.random.default_rng(1010)
STATES = [(float(RNG.uniform(0.05, 2.0)), float(RNG.uniform(0.5, 2.0))) for _ in range(20)]
STATES = [(T, m, float(RNG.uniform(-0.9, 0.9)) * m) for T, m in STATES]


@pytest.mark.parametrize("T,m,mu", STATES)
def test_mass_derivative_of_pressure_is_half_chi2(T, m, mu):
    """Identity behind the exchange force: dp/d(m^2) = -<|chi|^2>/2 (finite difference against direct integral)."""
    h = 1e-4 * m * m
    dp = (fl.pressure(T, mu, math.sqrt(m * m + h)) - fl.pressure(T, mu, math.sqrt(m * m - h))) / (2 * h)
    assert dp == pytest.approx(-0.5 * fl.chi2(T, mu, m), rel=1e-6)


@pytest.mark.parametrize("T,m,mu", STATES)
def test_charge_is_mu_derivative(T, m, mu):
    """Thermodynamic identity: n = dp/dmu (the conserved chi number)."""
    h = 1e-4 * T
    dp = (fl.pressure(T, mu + h, m) - fl.pressure(T, mu - h, m)) / (2 * h)
    assert dp == pytest.approx(fl.charge(T, mu, m), rel=1e-6, abs=1e-12)


@pytest.mark.parametrize("T,m,mu", STATES)
def test_entropy_is_T_derivative(T, m, mu):
    """Second route to s: dp/dT against (e + p - mu n)/T."""
    h = 1e-4 * T
    dp = (fl.pressure(T + h, mu, m) - fl.pressure(T - h, mu, m)) / (2 * h)
    assert dp == pytest.approx(fl.entropy(T, mu, m), rel=1e-6)


@pytest.mark.parametrize("T", [0.3, 1.0, 3.0])
def test_massless_limit(T):
    """Known limit: two real massless scalars give p = pi^2 T^4/45 and <|chi|^2> = T^2/6."""
    assert fl.pressure(T, 0.0, 1e-7 * T) == pytest.approx(math.pi**2 * T**4 / 45, rel=1e-6)
    assert fl.chi2(T, 0.0, 1e-7 * T) == pytest.approx(T * T / 6, rel=1e-5)


@pytest.mark.parametrize("r", [3e-3, 1e-3, 3e-4])
def test_nonrelativistic_limit(r):
    """Known limit T << m (dilute, mu = m - 8T): p = nT, <|chi|^2> = n/m, corrections O(T/m)."""
    m, T = 1.0, r
    mu = m - 8 * T
    n = fl.charge(T, mu, m)
    assert fl.pressure(T, mu, m) / (n * T) == pytest.approx(1.0, abs=3 * r)
    assert m * fl.chi2(T, mu, m) / n == pytest.approx(1.0, abs=3 * r)


@pytest.mark.parametrize("r", [3e-3, 1e-3])
def test_sound_speed_nonrelativistic(r):
    """Known limit: c_s^2 = 5T/(3m) for a dilute monatomic gas."""
    m, T = 1.0, r
    assert fl.sound_speed2(T, m - 8 * T, m) / (5 * T / 3) == pytest.approx(1.0, abs=6 * r)


def test_sound_speed_ultrarelativistic():
    """Known limit: c_s^2 = 1/3 for massless radiation."""
    assert fl.sound_speed2(1.0, 5e-4, 1e-3) == pytest.approx(1.0 / 3.0, rel=1e-5)


@pytest.mark.parametrize("r", [3e-3, 1e-3])
def test_force_is_minus_n_grad_meff(r):
    """Non-relativistic limit: (1/2) g_c <|chi|^2> grad psi -> -n grad m_eff, a second route via the mass shift."""
    m, T, g_c, psi = 1.0, r, 1e-3, 0.2
    n = fl.charge(T, m - 8 * T, m)
    f = fl.force_density(T, m - 8 * T, m, g_c, [1.0, 0.0, 0.0])[0]
    dm = (fl.m_eff(m, g_c, psi + 1e-4) - fl.m_eff(m, g_c, psi - 1e-4)) / 2e-4
    assert f == pytest.approx(-n * dm, rel=3 * r)


GRADS = [RNG.normal(size=(3, 3)) for _ in range(20)]


@pytest.mark.parametrize("G", GRADS)
def test_dissipation_nonnegative(G):
    """Second law: tau : grad u >= 0, and equals 2 eta S0:S0 + zeta (div u)^2."""
    eta, zeta = 0.7, 0.3
    S = 0.5 * (G + G.T)
    S0 = S - np.trace(G) / 3 * np.eye(3)
    D = fl.dissipation(G, eta, zeta)
    assert D >= 0.0
    assert D == pytest.approx(2 * eta * np.sum(S0 * S0) + zeta * np.trace(G) ** 2, rel=1e-12)


def test_rigid_rotation_burns_nothing():
    """Identity: rigid rotation (antisymmetric grad u) and uniform flow dissipate nothing."""
    W = np.array([[0, -2.0, 1.0], [2.0, 0, -0.5], [-1.0, 0.5, 0]])
    assert fl.dissipation(W, 1.3, 0.4) == pytest.approx(0.0, abs=1e-14)


MODES = [(RNG.normal(size=3) * 0.3, *RNG.uniform(0.5, 2.0, size=2), *RNG.uniform(0.0, 0.2, size=2)) for _ in range(20)]


@pytest.mark.parametrize("k,rho,c,eta,zeta", MODES)
def test_linear_modes_exact(k, rho, c, eta, zeta):
    """Derivation check: two shear modes w = -i nu k^2 and sound w = -i D k^2/2 +- sqrt(c^2 k^2 - D^2 k^4/4)."""
    kk = float(k @ k)
    nu, D = eta / rho, (4 * eta / 3 + zeta) / rho
    root = np.sqrt(complex(c * c * kk - D * D * kk * kk / 4))
    exp = np.sort_complex(np.array([-1j * nu * kk, -1j * nu * kk, -0.5j * D * kk + root, -0.5j * D * kk - root]))
    np.testing.assert_allclose(fl.linear_modes(k, rho, c, eta, zeta), exp, rtol=1e-10, atol=1e-12)


@pytest.mark.parametrize("k,rho,c,eta,zeta", MODES[:10])
def test_galilean_shift(k, rho, c, eta, zeta):
    """Galilean invariance: a uniform flow U shifts every frequency by k.U."""
    U = RNG.normal(size=3)
    a = fl.linear_modes(k, rho, c, eta, zeta)
    b = fl.linear_modes(k, rho, c, eta, zeta, U=U)
    np.testing.assert_allclose(np.sort_complex(b - k @ U), a, rtol=1e-10, atol=1e-12)


def test_hydrostatic_boltzmann_convergence():
    """Fluid at rest in a mass gradient follows n = n0 exp(-(m_eff(x) - m_eff(0))/T); RK error falls with the grid."""
    T, g_c = 0.05, 0.3
    meff = lambda x: fl.m_eff(1.0, g_c, math.sin(x))
    exact = math.exp(-(meff(2.0) - meff(0.0)) / T)
    errs = [abs(fl.hydrostatic_profile((0.0, 2.0), T, meff, 1.0, s) - exact) for s in (10, 20, 40)]
    assert errs[2] < errs[1] < errs[0]
    assert errs[0] / errs[1] > 10.0
