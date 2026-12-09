"""Physics tests for wave HK2 (03_lanes/observation/uet_half_kt_komar.py)."""

from __future__ import annotations

import importlib

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
kq = importlib.import_module("core.03_lanes.observation.uet_half_kt_komar")
hk = importlib.import_module("core.03_lanes.observation.uet_half_kt")
RNG = np.random.default_rng(84)
PTS = [(int(RNG.integers(4, 12)), float(10 ** RNG.uniform(-2, 3)), float(RNG.uniform(0.5, 5.0)),
        float(RNG.uniform(1.0, 20.0))) for _ in range(20)]


def test_komar_equals_adm_mass_in_four_dimensions():
    """Known limit: the Komar normalisation used reduces to K = M for Schwarzschild."""
    assert sp.simplify(kq.komar_energy().subs(kq.D, 4) - kq.M) == 0


@pytest.mark.parametrize("d", [4, 5, 6, 7, 10])
def test_komar_is_twice_heat_content_symbolic(d):
    """Identity: K = 2 T S in every dimension."""
    assert sp.simplify(kq.komar_over_ts().subs(kq.D, d) - 2) == 0


@pytest.mark.parametrize("d,m,g,om", PTS)
def test_komar_and_adm_routes_at_random_points(d, m, g, om):
    """Second route: K / M = 2 (D-3)/(D-2) from the Komar integral equals 2 T S / M from the Smarr relation of HK1."""
    subs = {kq.D: d, kq.G: g, kq.OMEGA: om, kq.M: m}
    k = float(kq.komar_energy().subs(subs))
    ts = float((hk.temperature() * hk.entropy()).subs(subs))
    assert k == pytest.approx(2 * (d - 3) / (d - 2) * m, rel=1e-12)
    assert k == pytest.approx(2 * ts, rel=1e-12)
    assert k / (4 * float(hk.entropy().subs(subs)) * float(hk.temperature().subs(subs))) == pytest.approx(0.5, rel=1e-12)


@pytest.mark.parametrize("d", [5, 6, 8, 11])
def test_adm_and_komar_slots_differ_off_four_dimensions(d):
    assert kq.eta_komar(d) == pytest.approx(0.5, rel=1e-14)
    assert hk.eta_d(d) != pytest.approx(0.5, rel=1e-6)
