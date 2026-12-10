"""Physics tests for wave MS3 (03_lanes/scalar_tensor/uet_atom_force.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = [pytest.mark.physics, pytest.mark.filterwarnings("ignore::scipy.integrate.IntegrationWarning")]
af = importlib.import_module("core.03_lanes.scalar_tensor.uet_atom_force")
gv = importlib.import_module("core.03_lanes.open_system.uet_gas_viscosity")
RNG = np.random.default_rng(3303)
PTS = [tuple(x) for x in RNG.uniform([0.05, 0.1, 0.2], [4.0, 3.0, 3.0], size=(20, 3))]  # (b, C, E)


@pytest.mark.parametrize("b,C,E", PTS)
def test_deflection_inverse_square_exact(b, C, E):
    """Second route: for V = C/r^2 the orbit is exact, chi = pi (1 - b / sqrt(b^2 + C/E))."""
    assert af.deflection(af.inverse_power(C, 2), b, E, 1.0) == pytest.approx(math.pi * (1 - b / math.sqrt(b * b + C / E)), abs=1e-11)


@pytest.mark.parametrize("b,C,E", PTS)
def test_deflection_coulomb_exact(b, C, E):
    """Known limit: repulsive Coulomb (Rutherford) chi = 2 arctan(C / (2 E b))."""
    assert af.deflection(af.inverse_power(C, 1), b, E, 1.0) == pytest.approx(2 * math.atan(C / (2 * E * b)), abs=1e-11)


@pytest.mark.parametrize("n", [6, 8, 12])
def test_inverse_power_cross_section_scaling(n):
    """Identity: for V = r^-n, Q2 scales as E^(-2/n) (classical similarity)."""
    V = af.inverse_power(1.0, n)
    q1, q2 = af.q2(V, 1.0, 1.0, bmax_factor=6.0, n=300), af.q2(V, 2.0, 1.0, bmax_factor=6.0, n=300)
    assert q2 / q1 == pytest.approx(2 ** (-2.0 / n), rel=2e-4)


def test_steep_wall_gives_hard_spheres():
    """Known limit through the general path: V = (d/r)^n tends to hard spheres (Q2 = 2 pi d^2/3) as n grows, error ~ 1/n."""
    hs = 2 * math.pi / 3
    err = [abs(af.q2(af.inverse_power(1.0, n), 1.0, 1.0, bmax_factor=1.5, n=400) / hs - 1) for n in (100, 200, 400)]
    assert err[2] < 0.01
    assert err[0] / err[1] == pytest.approx(2.0, rel=0.15) and err[1] / err[2] == pytest.approx(2.0, rel=0.15)


def test_viscosity_temperature_exponent_inverse_power():
    """Chapman-Cowling: for V ~ r^-12 (force ~ r^-13), eta ~ T^(1/2 + 2/12) through the full Chapman-Enskog chain."""
    sigma, eps, m = 2.5e-10, 1e-21, 6.6e-27
    V = af.inverse_power(4 * eps * sigma**12, 12)
    e1, e2 = af.viscosity(V, m, 100.0, sigma, npts=32, n=250), af.viscosity(V, m, 200.0, sigma, npts=32, n=250)
    assert math.log(e2 / e1) / math.log(2.0) == pytest.approx(0.5 + 2.0 / 12.0, rel=2e-3)


def test_lj_tail_matches_dispersion_order():
    """The LJ attraction stands for the QED dispersion force: its C6 is within 15% of the ab initio 1.46 au [recall]."""
    assert af.lj_c6_atomic_units() == pytest.approx(af.C6_HE_AU, rel=0.15)


def test_helium_viscosity_300K_and_contact_gap():
    """Report: LJ helium gives about 2.0e-5 Pa s at 300 K; the contact term (H3) is about 40 times larger."""
    eta = af.viscosity(af.lennard_jones(af.EPS_HE, af.SIGMA_HE), af.M_HE4, 300.0, af.SIGMA_HE)
    assert eta == pytest.approx(2.01e-5, rel=1e-2)
    assert gv.eta_contact(gv.M_HE4, 300.0, gv.A_HE4) / eta == pytest.approx(42.6, rel=2e-2)
