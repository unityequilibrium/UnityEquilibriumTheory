"""Physics tests for wave BT1 (03_lanes/observation/uet_slot_bits.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
bt = importlib.import_module("core.03_lanes.observation.uet_slot_bits")
he = bt.he
RNG = np.random.default_rng(73)
HS = [float(10 ** RNG.uniform(-3, 3)) for _ in range(20)]


@pytest.mark.parametrize("h", HS)
def test_entropy_bits_per_planck_area(h):
    """Bits = S / ln 2 with S = A / 4 (G = 1): per unit area 1 / (4 ln 2) at any horizon size."""
    area = 4 * math.pi / h ** 2
    bits = (area / 4) / bt.LN2
    assert bits / area == pytest.approx(bt.MU_ENTROPY_BITS, rel=1e-14)


@pytest.mark.parametrize("h", HS)
def test_landauer_bits_satisfy_gravity(h):
    """Second route through HE1's equilibrium: bits carrying k T ln 2 reproduce Friedmann only at mu = 1/(2 ln 2)."""
    h2 = he.friedmann_h2().subs({he.mu: bt.MU_LANDAUER_BITS, he.eta: bt.LN2, he.G: 1})
    rho_ = 3 * h ** 2 / (8 * math.pi)
    assert float(h2.subs(he.rho, rho_)) == pytest.approx(h ** 2, rel=1e-12)


def test_entropy_count_with_landauer_energy_misses_by_two():
    assert bt.gravity_product(bt.MU_ENTROPY_BITS, bt.LN2) == pytest.approx(0.25, rel=1e-14)
    assert he.mu_of_eta(bt.MU_ENTROPY_BITS) == pytest.approx(2 * bt.LN2, rel=1e-14)
    assert sp.nsimplify(bt.MU_LANDAUER_BITS / bt.MU_ENTROPY_BITS) == 2


def test_bit_rules_inside_sr1_window():
    assert bt.report()["both_in_sr1_window"] is True
