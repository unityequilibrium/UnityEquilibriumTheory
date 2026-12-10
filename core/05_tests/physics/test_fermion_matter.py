"""Physics tests for wave MS1 (03_lanes/scalar_tensor/uet_fermion_matter.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
fm = importlib.import_module("core.03_lanes.scalar_tensor.uet_fermion_matter")
h1 = importlib.import_module("core.03_lanes.open_system.uet_fluid_from_action")
RNG = np.random.default_rng(1101)
PTS = [(float(RNG.uniform(0.05, 2.0)), float(RNG.uniform(0.5, 2.0))) for _ in range(20)]  # (T, m)


@pytest.mark.parametrize("g_c,m,p", [tuple(x) for x in RNG.uniform([1e-3, 0.1, 0.0], [1.0, 10.0, 50.0], size=(20, 3))])
def test_source_per_particle_identical(g_c, m, p):
    """Derivation check: with y = g_c/(2m) a free fermion and a free scalar quantum source psi equally at every momentum."""
    E = math.hypot(p, m)
    assert fm.source_fermion(fm.yukawa_from_gc(g_c, m), m, E) == pytest.approx(fm.source_scalar(g_c, E), rel=1e-14)


@pytest.mark.parametrize("T,m", PTS)
def test_dP_dm_is_minus_scalar_density(T, m):
    """Thermodynamic identity for the ideal Fermi gas: dP/dm = -<psibar psi> (the fluid force route)."""
    h = 1e-5 * m
    dP = (fm.pressure_fermi(T, m + h) - fm.pressure_fermi(T, m - h)) / (2 * h)
    assert dP == pytest.approx(-fm.scalar_density(T, m), rel=1e-7)


@pytest.mark.parametrize("T,m", PTS)
def test_boltzmann_source_per_particle_two_routes(T, m):
    """Second route: <psibar psi>/(m n) from the integral equals the Bessel closed form K1/(m K2) in the Boltzmann limit."""
    r = fm.scalar_density(T, m, stat="boltz") / (m * fm.number_density(T, m, stat="boltz"))
    assert r == pytest.approx(fm.mean_inverse_energy_boltzmann(T, m), rel=1e-9)


@pytest.mark.parametrize("T,m", PTS[:10])
def test_fermion_force_matches_h1_scalar_force_in_boltzmann_limit(T, m):
    """Consistency with H1: per particle, y <psibar psi> equals (1/2) g_c <|chi|^2> (H1's force) when statistics are classical."""
    g_c = 1e-3
    Tc = T * 0.02  # m/T >= 25: Bose and Fermi occupations both classical
    scalar = 0.5 * g_c * h1.chi2(Tc, 0.0, m) / fm.number_density(Tc, m, stat="bose", g=1)
    ferm = fm.yukawa_from_gc(g_c, m) * fm.scalar_density(Tc, m) / fm.number_density(Tc, m)
    assert ferm == pytest.approx(scalar, rel=1e-6)


def test_statistics_split_when_degenerate():
    """Known limit: when quantum statistics matter the per-particle source differs between bosons and fermions."""
    T, m = 2.0, 1.0
    b = fm.scalar_density(T, m, stat="bose", g=1) / fm.number_density(T, m, stat="bose", g=1)
    f = fm.scalar_density(T, m) / fm.number_density(T, m)
    assert abs(b / f - 1) > 0.02


@pytest.mark.parametrize("m,alpha", [tuple(x) for x in RNG.uniform([0.5, 0.01], [3.0, 0.3], size=(20, 2))])
def test_hydrogen_size_from_qed(m, alpha):
    """Known limit through the general solver: E = -alpha^2 m/2 and <r> = 3/(2 alpha m)."""
    E, r = fm.hydrogen(m, alpha, 4000)
    assert E == pytest.approx(-alpha**2 * m / 2, rel=5e-5)
    assert r == pytest.approx(1.5 / (alpha * m), rel=5e-5)


def test_hydrogen_second_order_convergence():
    """Convergence: the energy error falls by 4 per grid halving."""
    err = [abs(fm.hydrogen(1.0, 0.1, N)[0] / (-0.005) - 1) for N in (1000, 2000, 4000)]
    assert err[0] / err[1] == pytest.approx(4.0, rel=0.02)
    assert err[1] / err[2] == pytest.approx(4.0, rel=0.02)


@pytest.mark.parametrize("eps", list(RNG.uniform(-1e-3, 1e-3, size=10)))
def test_psi_scales_atom_size(eps):
    """A common mass shift m -> m(1 + eps) shrinks the atom by the same factor: delta a/a = -delta m/m."""
    r0 = fm.hydrogen(1.0, 0.1, 3000)[1]
    r1 = fm.hydrogen(1.0 + eps, 0.1, 3000)[1]
    assert r1 / r0 == pytest.approx(1.0 / (1.0 + eps), rel=1e-10)
