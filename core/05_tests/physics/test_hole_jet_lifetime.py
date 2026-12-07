"""Physics tests for wave JL1 (03_lanes/persistence/uet_hole_jet_lifetime.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"
sys.path.insert(0, str(LANES / "persistence"))


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


hx = load("persistence/uet_hole_engine.py")
jl = load("persistence/uet_hole_jet_lifetime.py")
RNG = np.random.default_rng(71)
POINTS = [tuple(p) for p in RNG.uniform([0.1, 0.1, 0.1], [0.995, 0.9, 0.95], size=(20, 3))]


@pytest.mark.parametrize("chi0,k,f", POINTS)
def test_time_route_matches_spin_route(chi0, k, f):
    """Second route: integrate (M, J) in time to the J-route time; the mass delivered must match f of the store share."""
    tau = jl.time_to_fraction(chi0, k, f)
    t = tau / jl.start_power(chi0, k)
    m, _ = jl.time_domain(chi0, k, t)
    assert abs((1.0 - m) - f * jl.jet_energy(chi0, k)) < 1e-9


@pytest.mark.parametrize("chi0,k,f", POINTS[:8])
def test_path_end_matches_bh2_emptying(chi0, k, f):
    """The J path emptied to the floor gives BH2's closed-form store share (quad route)."""
    sol = jl.spin_path(chi0, k)
    m_end = float(sol.y[0, -1])
    assert abs(m_end - hx.final_mass(chi0, k)) < 1e-9


@pytest.mark.parametrize("chi0,k", [(0.3, 0.5), (0.8, 0.3), (0.95, 0.7), (0.99, 0.5)])
def test_area_grows_by_the_burn(chi0, k):
    """Identity: the area written by the burn T dS = g (1 - k)^2 Omega^2 equals S(M, J) at the end (first law)."""
    sol = jl.spin_path(chi0, k)
    j = float(sol.t[-1])
    m, s_burn = float(sol.y[0, -1]), float(sol.y[2, -1])
    assert abs(s_burn - hx.entropy(m, j)) / hx.entropy(m, j) < 1e-9
    assert s_burn > hx.entropy(1.0, chi0)


@pytest.mark.parametrize("k", [0.2, 0.5, 0.8])
def test_small_spin_limit_is_exponential(k):
    """Known limit through the general path: at chi0 = 1e-3 the half-energy time is tau_J ln2 / 2 to O(chi0^2)."""
    chi0 = 1e-3
    assert abs(jl.time_to_fraction(chi0, k, 0.5) / jl.small_spin_half_time(chi0, k) - 1.0) < 1e-5


def test_power_falls_so_late_energy_is_slow():
    """Physics shape: half the energy arrives near E_jet / P0, 90% takes several times longer."""
    chi0, k = 0.998, 0.5
    e = jl.jet_energy(chi0, k)
    t50, t90 = jl.time_to_fraction(chi0, k, 0.5), jl.time_to_fraction(chi0, k, 0.9)
    assert 0.9 < t50 / e < 1.1
    assert t90 / e > 3.5
    assert jl.power_half_time(chi0, k) < t50
