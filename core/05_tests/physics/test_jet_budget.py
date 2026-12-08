"""Physics tests for wave PB1 (core/03_lanes/persistence/uet_jet_budget.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))

import uet_cold_feeding as cf  # noqa: E402
import uet_hole_feeding as hf  # noqa: E402
import uet_jet_budget as jb  # noqa: E402
import uet_last_step as ls  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(91207)
ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize("i", range(20))
def test_scaling_of_cold_fraction_and_disc_alpha_with_efficiency_and_sound_speed(i):
    """The rescaling used by the budget equals a direct recomputation through CF1 and LS1."""
    p, l, kT = 10 ** RNG.uniform(42, 46), 10 ** RNG.uniform(42, 45), RNG.uniform(0.5, 6)
    eta, c_s = RNG.uniform(0.05, 1.5), RNG.uniform(3, 30)
    f0 = cf.fraction_needed(p, l, kT, 0.1)
    assert jb.scaled(f0, eta) == pytest.approx(cf.fraction_needed(p, l, kT, eta), rel=1e-12)
    a0 = ls.alpha_needed(cf.msun_per_yr(cf.hole_rate(p, 0.1)), 10.0)
    direct = ls.alpha_needed(cf.msun_per_yr(cf.hole_rate(p, eta)), c_s)
    assert jb.scaled(a0, eta, c_s, -3.0) == pytest.approx(direct, rel=1e-12)


@pytest.mark.parametrize("i", range(20))
def test_spin_store_time_scales_as_mass_over_power(i):
    m, p, k = 10 ** RNG.uniform(8, 10), 10 ** RNG.uniform(42, 46), 10 ** RNG.uniform(-1, 1)
    assert hf.spin_half_time_gyr(k * m, p) == pytest.approx(k * hf.spin_half_time_gyr(m, p), rel=1e-12)
    assert hf.spin_half_time_gyr(m, k * p) == pytest.approx(hf.spin_half_time_gyr(m, p) / k, rel=1e-12)


@pytest.mark.parametrize("i", range(20))
def test_a_more_efficient_jet_never_needs_more_gas(i):
    f0, a0, c_s = 10 ** RNG.uniform(-5, 0), 10 ** RNG.uniform(-4, 1), RNG.uniform(3, 30)
    if jb.cold_ok(f0, a0, jb.ETA_BASE, c_s, 0.1):
        assert jb.cold_ok(f0, a0, jb.ETA_MAD, c_s, 0.1)


def test_baseline_classes_from_the_raw_tables():
    """Second route: recompute f and alpha for each system from P_cav, L_cool and the Table 2 rate."""
    res = ROOT / "topics/0.2_Black_Hole_Physics/Result"
    cf1 = {s["name"]: s for s in json.loads((res / "cf1_cold_feeding_2026-12-07.json").read_text())["systems"]}
    pb1 = json.loads((res / "pb1_jet_budget_2026-12-07.json").read_text())["systems"]
    for s in pb1:
        c = cf1[s["name"]]
        mdot = cf.msun_per_yr(cf.hole_rate(c["P_cav"], 0.1))
        f = mdot / c["mdot_spectral"]
        a = ls.alpha_needed(mdot, 10.0)
        assert jb.classify(s["eta_hot"], f, a) == s["class"]["cs10_amax0.1"]
