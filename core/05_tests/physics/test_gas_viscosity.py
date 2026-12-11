"""Physics tests for wave H3 (03_lanes/open_system/uet_gas_viscosity.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
gv = importlib.import_module("core.03_lanes.open_system.uet_gas_viscosity")
RNG = np.random.default_rng(3003)
GAS = [(float(10 ** RNG.uniform(-27, -25)), float(10 ** RNG.uniform(-1, 3)), float(10 ** RNG.uniform(-10.5, -9.5)))
       for _ in range(20)]


@pytest.mark.parametrize("m,T,d", GAS)
def test_hard_sphere_limit(m, T, d):
    """Known limit through the general Chapman-Enskog path: eta = (5/16) sqrt(pi m k T)/(pi d^2)."""
    exp = 5.0 / 16.0 * math.sqrt(math.pi * m * gv.K_B * T) / (math.pi * d * d)
    assert gv.eta_hard_sphere(m, T, d) == pytest.approx(exp, rel=1e-8)


@pytest.mark.parametrize("D", list(RNG.uniform(0.1, 5.0, size=20)))
def test_q2_isotropic_two_routes(D):
    """Second route: angular integral of (1 - cos^2) times an isotropic cross-section equals (8 pi/3) D."""
    assert gv.q2_numeric(lambda c: D) == pytest.approx(gv.q2_isotropic(D), rel=1e-10)


@pytest.mark.parametrize("m,T,d", GAS)
def test_contact_low_energy_limit(m, T, d):
    """k a << 1: eta = 5 sqrt(m k T)/(128 sqrt(pi) a^2) (a set small enough by scaling T down)."""
    a = d
    Tlow = 1e-6 * (gv.HBAR / a) ** 2 / (m * gv.K_B)
    assert gv.eta_contact(m, Tlow, a) == pytest.approx(gv.eta_contact_low(m, Tlow, a), rel=1e-4)


@pytest.mark.parametrize("m,T,d", GAS)
def test_contact_unitary_limit(m, T, d):
    """k a >> 1: eta = 15 (m k T)^(3/2)/(128 sqrt(pi) hbar^2), independent of a."""
    a = d
    Thigh = 1e6 * (gv.HBAR / a) ** 2 / (m * gv.K_B)
    assert gv.eta_contact(m, Thigh, a) == pytest.approx(gv.eta_unitary(m, Thigh), rel=1e-4)


def test_viscosity_grows_with_temperature():
    """Gas viscosity rises with T (unlike a liquid): sqrt(T) at low k a, T^(3/2) when unitary."""
    m, a = gv.M_HE4, gv.A_HE4
    Ts = [1e-9, 2e-9, 4e-9]
    e = [gv.eta_contact(m, T, a) for T in Ts]
    assert e[1] / e[0] == pytest.approx(math.sqrt(2), rel=1e-2)
    Ts = [100.0, 200.0]
    e = [gv.eta_contact(m, T, a) for T in Ts]
    assert e[1] / e[0] == pytest.approx(2 ** 1.5, rel=1e-4)


def test_scattering_length_from_lambda():
    """SI-1 relation: lam = 8 pi a m, so a = lam/(8 pi m) inverts it."""
    for lam, mev in RNG.uniform([1e-3, 1e8], [10.0, 1e10], size=(20, 2)):
        a = gv.scattering_length_from_lam(lam, mev)
        assert 8 * math.pi * a * mev == pytest.approx(lam, rel=1e-14)


def test_helium_numbers():
    """Report: contact He-4 gas, a = 100 Angstrom: 1.42e-6 Pa s at 4.2 K, 8.6e-4 Pa s at 300 K (k a = 59 and 500)."""
    e = gv.helium_examples()
    assert e[4.2]["eta_Pa_s"] == pytest.approx(1.42e-6, rel=1e-2)
    assert e[300.0]["eta_Pa_s"] == pytest.approx(8.59e-4, rel=1e-2)
    assert e[1e-6]["k_a"] < 0.05 < 50 < e[4.2]["k_a"]
