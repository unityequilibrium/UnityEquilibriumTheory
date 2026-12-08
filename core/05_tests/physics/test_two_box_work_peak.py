"""Wave WP1: the openness ceiling (D13) against the work peak of the two-box climate model.

(a) Derivation checks at 20 random (T0*, T1*, B): the numeric work peak equals the closed form
    a - sqrt(a (a + c)/2); with the work taken out of the system (e = 0) the numeric peak equals D13's
    K (sqrt T_h - sqrt T_c)^2 with K = B/2, through D13's own code; the MaxEP closed form
    sqrt(a c)(sqrt a - sqrt c)/(sqrt a + sqrt c) gives the numeric maximum of S and is a local maximum.
(b) Known limits with convergence order: as the temperature gap d = 1 - T1*/T0* -> 0 the field model's
    work peak tends to the D13 ceiling with relative deficit d/4, and the work peak sits right of the
    MaxEP point by F_W/F_S - 1 = d/8; with sigma T^4 radiation the work peak tends to the D13 ceiling
    linearised at the reservoirs, with deviation of order d.
(c) Identities: W = T1 S at every transport (so the work peak lies at larger F than the MaxEP point);
    first law with the work taken out (cold side receives F - W); entropy production >= 0.
"""

from __future__ import annotations

import importlib
from math import sqrt

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_two_box_work_peak")


def draw(seed: int):
    rng = np.random.default_rng(24000 + seed)
    a = 10 ** rng.uniform(1, 3)
    c = a * rng.uniform(0.2, 0.98)
    B = 10 ** rng.uniform(-1, 1)
    return a, c, B


@pytest.mark.parametrize("seed", range(20))
def test_work_peak_closed_form(seed: int) -> None:
    a, c, B = draw(seed)
    _, W_num = m.work_peak_numeric(a, c, B)
    _, W_cf = m.work_peak_closed_form(a, c, B)
    assert abs(W_num / W_cf - 1.0) < 1e-10


@pytest.mark.parametrize("seed", range(20))
def test_work_taken_out_is_d13(seed: int) -> None:
    a, c, B = draw(seed)
    _, W0 = m.work_peak_numeric(a, c, B, e=0.0)
    assert abs(W0 / m.d13_ceiling(a, c, B) - 1.0) < 1e-10
    assert abs(m.d13_ceiling(a, c, B) / (0.5 * B * (sqrt(a) - sqrt(c)) ** 2) - 1.0) < 1e-12


@pytest.mark.parametrize("seed", range(20))
def test_maxep_closed_form(seed: int) -> None:
    a, c, B = draw(seed)
    F_cf = m.maxep_closed_form(a, c, B)
    _, S_num = m.maxep_numeric(a, c, B)
    S_cf = m.entropy_production(F_cf, a, c, B)
    assert abs(S_num / S_cf - 1.0) < 1e-10
    for f in (1 - 1e-4, 1 + 1e-4):
        assert m.entropy_production(f * F_cf, a, c, B) < S_cf


@pytest.mark.parametrize("seed", range(20))
def test_work_equals_cold_temperature_times_entropy(seed: int) -> None:
    a, c, B = draw(seed)
    F_max = B * (a - c) / 2
    for F in np.linspace(0.05, 0.95, 7) * F_max:
        _, T1 = m.box_temperatures(F, a, c, B)
        S = m.entropy_production(F, a, c, B)
        assert S > 0
        assert abs(m.work(F, a, c, B) / (T1 * S) - 1.0) < 1e-12
    F_W, _ = m.work_peak_closed_form(a, c, B)
    assert F_W > m.maxep_closed_form(a, c, B)


@pytest.mark.parametrize("seed", range(5))
def test_first_law_with_work_taken_out(seed: int) -> None:
    a, c, B = draw(seed)
    F = 0.3 * B * (a - c) / 2
    T0, T1 = m.box_temperatures(F, a, c, B, e=0.0)
    W = m.work(F, a, c, B, e=0.0)
    assert abs(B * (T1 - c) / (F - W) - 1.0) < 1e-12
    # reversible core: heat in over T0 equals heat out over T1
    assert abs((F / T0) / ((F - W) / T1) - 1.0) < 1e-12


def test_small_gap_limit_linear() -> None:
    a, B = 300.0, 2.0
    deficits, shifts = [], []
    for d in (1e-2, 1e-3, 1e-4):
        c = a * (1 - d)
        _, W = m.work_peak_closed_form(a, c, B)
        deficits.append((1 - W / m.d13_ceiling(a, c, B)) / d)
        F_W, _ = m.work_peak_closed_form(a, c, B)
        shifts.append((F_W / m.maxep_closed_form(a, c, B) - 1) / d)
    # coefficient converges to 1/4 and 1/8 with error of order d
    errs = [abs(x - 0.25) for x in deficits]
    assert errs[2] < 1e-4 and errs[1] / errs[2] > 5 and errs[0] / errs[1] > 5
    errs = [abs(x - 0.125) for x in shifts]
    assert errs[2] < 1e-4 and errs[1] / errs[2] > 5 and errs[0] / errs[1] > 5


def test_small_gap_limit_radiative() -> None:
    devs = []
    for d in (1e-1, 1e-2, 1e-3):
        p = m.radiative_peaks(1.0, 1.0 - d)
        devs.append(abs(p["W_peak"] / p["d13_ceiling_linearised"] - 1.0))
        assert p["F_work_peak"] > p["F_maxep"]
    assert devs[2] < 1e-3 and devs[0] / devs[1] > 5 and devs[1] / devs[2] > 5
