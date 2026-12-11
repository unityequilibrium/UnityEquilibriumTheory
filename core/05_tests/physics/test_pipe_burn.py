"""Physics tests for wave H2 (03_lanes/open_system/uet_pipe_burn.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
pb = importlib.import_module("core.03_lanes.open_system.uet_pipe_burn")
RNG = np.random.default_rng(2002)
PIPES = [tuple(RNG.uniform(0.3, 3.0, size=5)) for _ in range(20)]  # R, L, G, eta, rho


@pytest.mark.parametrize("R,L,G,eta,rho", PIPES)
def test_steady_burn_equals_energy_through(R, L, G, eta, rho):
    """Steady state: viscous burn Phi equals Delta P Q, and Q is Hagen-Poiseuille."""
    u = lambda r: pb.steady_u(r, R, G, eta)
    du = lambda r: -G * r / (2 * eta)
    Q = pb.flux(u, R)
    assert Q == pytest.approx(math.pi * R**4 * G / (8 * eta), rel=1e-12)
    assert pb.burn(du, R, L, eta) == pytest.approx(G * L * Q, rel=1e-12)


@pytest.mark.parametrize("R,L,G,eta,rho", PIPES)
def test_spinup_ledger_through_equals_kept_plus_burned(R, L, G, eta, rho):
    """At every instant of spin-up: dK/dt = Delta P Q - Phi (second route: K differentiated numerically)."""
    t = float(RNG.uniform(0.05, 1.0)) * R * R * rho / eta
    dK, net = pb.ledger(R, L, G, eta, rho, t)
    assert dK == pytest.approx(net, rel=1e-6)


@pytest.mark.parametrize("R,L,G,eta,rho", PIPES[:10])
def test_spinup_starts_from_rest_and_fills_store(R, L, G, eta, rho):
    """Limits: near t = 0 the flow is at rest; at late times K -> pi rho L G^2 R^6 / (96 eta^2)."""
    tau = R * R * rho / eta
    u0, _ = pb.spinup(R, G, eta, rho, 1e-4 * tau)
    assert abs(u0(np.array([0.0, 0.5 * R]))).max() < 1e-2 * G * R * R / eta
    uL, _ = pb.spinup(R, G, eta, rho, 5.0 * tau)
    assert pb.store(uL, R, L, rho) == pytest.approx(pb.steady_store(R, L, G, eta, rho), rel=1e-8)


def test_slowest_relaxation_rate():
    """Known limit: the late approach to steady flow decays at j1^2 nu / R^2, j1 = 2.4048."""
    R, G, eta, rho = 1.0, 1.0, 0.7, 1.3
    tau = R * R * rho / eta
    d = [pb.steady_u(0.0, R, G, eta) - pb.spinup(R, G, eta, rho, t * tau)[0](np.array([0.0]))[0] for t in (0.8, 1.0)]
    rate = math.log(d[0] / d[1]) / (0.2 * tau)
    assert rate == pytest.approx(2.404825557695773**2 * eta / (rho * R * R), rel=1e-6)


def test_finite_volume_converges_second_order():
    """Convergence: grid flux error falls as N^-2; the discrete burn equals G Q exactly (summation by parts)."""
    R, G, eta = 1.0, 2.0, 0.4
    exact = math.pi * R**4 * G / (8 * eta)
    errs = []
    for N in (20, 40, 80):
        Q, phi = pb.poiseuille_fd(R, G, eta, N)
        errs.append(abs(Q - exact))
        assert phi == pytest.approx(G * Q, rel=1e-10)
    assert errs[0] / errs[1] == pytest.approx(4.0, rel=0.02)
    assert errs[1] / errs[2] == pytest.approx(4.0, rel=0.02)


@pytest.mark.parametrize("a,c", [(float(RNG.normal()), float(RNG.uniform(0.1, 0.9))) for _ in range(20)])
def test_poiseuille_burns_least_at_fixed_flux(a, c):
    """Helmholtz minimum: adding any zero-flux change delta raises the burn by exactly Phi[delta] > 0."""
    R, L, G, eta = 1.0, 1.0, 1.0, 1.0
    # delta = a (R^2 - r^2)(r^2 - b) with b fixed by zero flux; c only sets a second shape term
    b = R * R / 3.0
    d = lambda r: a * (R * R - r * r) * (r * r - b) + c * a * (R * R - r * r) * (r**4 - R**4 / 6.0) / R**2
    dd = lambda r: a * (-2 * r * (r * r - b) + (R * R - r * r) * 2 * r) + c * a / R**2 * (
        -2 * r * (r**4 - R**4 / 6.0) + (R * R - r * r) * 4 * r**3)
    assert pb.flux(d, R) == pytest.approx(0.0, abs=1e-12)
    du0 = lambda r: -G * r / (2 * eta)
    base = pb.burn(du0, R, L, eta)
    new = pb.burn(lambda r: du0(r) + dd(r), R, L, eta)
    assert new - base == pytest.approx(pb.burn(dd, R, L, eta), rel=1e-9, abs=1e-14)
    assert new > base


def test_water_example_numbers():
    """Report: water, R = 5 mm, 0.1 m/s, 1 m: Delta P = 32 Pa, burn 2.51e-4 W, 8.6e-7 W/K, 9.0e16 bit/s."""
    e = pb.example_water()
    assert e["delta_p_Pa"] == pytest.approx(32.0, rel=1e-12)
    assert e["burn_W"] == pytest.approx(2.513e-4, rel=1e-3)
    assert e["bits_per_s"] == pytest.approx(8.96e16, rel=1e-2)
