"""Physics tests for wave MB1 (03_lanes/observation/uet_motion_store.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


mb = load("observation/uet_motion_store.py")
RNG = np.random.default_rng(1204)


def random_protocol(rng):
    a, b, w = rng.uniform(-1.5, 1.5), rng.uniform(-2, 2), rng.uniform(0.5, 3)
    return lambda s: a + b * s + 0.3 * np.sin(w * s)


# 1 ledger -------------------------------------------------------------------------------------------------------------------
def test_ledger_excess_work_is_store_left_plus_burned():
    for _ in range(20):
        eps = random_protocol(RNG)
        T, g = RNG.uniform(0.3, 2), 10 ** RNG.uniform(-2, 1.5)
        ex, D, S = mb.ledger(eps, T, g, 1.0, 3000)
        assert abs(ex - (D + S)) < 1e-9 * max(1.0, abs(ex))
        assert D >= 0 and S >= -1e-14


def test_rk4_converges_at_fourth_order():
    eps = lambda s: 0.2 + 2.0 * np.sin(1.3 * s) ** 2
    r = [mb.drive(eps, 0.8, 3.0, 1.0, k)[0] for k in (50, 100, 200, 400)]
    for i in range(2):
        assert 14 < (r[i] - r[i + 1]) / (r[i + 1] - r[i + 2]) < 18


# 2 three regimes ------------------------------------------------------------------------------------------------------------
def test_sudden_change_keeps_everything_as_store():
    eps = lambda s: 0.2 + 2.0 * s
    ex, D, S = mb.ledger(eps, 1.0, 1e-4, 1.0, 2000)
    assert S / ex < 1e-3 and abs(D - ex) / ex < 1e-3


def test_middle_regime_burns_part_at_once():
    eps = lambda s: 0.2 + 2.0 * s
    ex, D, S = mb.ledger(eps, 1.0, 1.0, 1.0, 2000)
    assert 0.2 < S / ex < 0.8


def test_slow_change_burns_little_and_matches_sivak_crooks():
    eps = lambda s: 0.2 + 2.0 * s
    target = mb.slow_limit(eps, 0.7, 1.0)
    errs = []
    for dt in (100, 300, 1000):
        ex, D, S = mb.ledger(eps, 0.7, 1.0, dt, 40 * dt)
        assert D / ex < 1e-2
        errs.append(abs(ex * dt - target))
    assert errs[0] > errs[1] > errs[2] and errs[2] / target < 1e-3


def test_excess_work_falls_as_one_over_duration():
    eps = random_protocol(RNG)
    a = mb.ledger(eps, 1.0, 1.0, 400, 16000)[0]
    b = mb.ledger(eps, 1.0, 1.0, 800, 32000)[0]
    assert abs(a / b - 2) < 0.02


# 3 freeze-out ---------------------------------------------------------------------------------------------------------------
def test_fast_relaxation_tracks_equilibrium():
    x = mb.freeze_out(0.7, 3, T_end=2.0)
    assert abs(x - mb.x_eq(mb.DM_NP, 2.0)) < 0.01


def test_freeze_out_leaves_more_neutrons_than_equilibrium_and_a_store():
    x = mb.freeze_out(0.7, 3)
    assert x > mb.x_eq(mb.DM_NP, 0.7) > mb.x_eq(mb.DM_NP, 0.1)
    assert mb.kept_store(x, 0.1) > 0


def test_sharper_freeze_out_approaches_equilibrium_at_freeze_temperature():
    gaps = [mb.freeze_out(0.7, n) - mb.x_eq(mb.DM_NP, 0.7) for n in (12, 24, 48)]
    assert gaps[0] > gaps[1] > gaps[2] > 0 and gaps[2] < 0.02


# 4 sizes --------------------------------------------------------------------------------------------------------------------
def test_sizes():
    assert abs(mb.ratio(mb.x_eq(mb.DM_NP, 0.7)) - 0.15769) < 1e-4  # source: n/p about 1/6 at 0.7 MeV
    assert abs(mb.helium_fraction(1 / 7) - 0.25) < 1e-12  # source: n/p = 1/7 gives Yp about 25%
    x = mb.freeze_out(0.7, 3)
    assert abs(mb.ratio(x) - 0.219) < 0.002  # this model, neutron decay left out: overshoots 1/6
    assert abs(mb.kept_store(x, 0.1) - 0.185) < 0.002  # MeV per nucleon kept at 0.1 MeV
