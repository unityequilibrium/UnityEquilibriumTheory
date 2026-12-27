"""Physics tests for wave FD1: the first difference (uet_first_difference.py)."""

from __future__ import annotations

import importlib
from math import exp, log

import numpy as np
import pytest

fd = importlib.import_module("core.03_lanes.persistence.uet_first_difference")
ms = importlib.import_module("core.03_lanes.observation.uet_motion_store")
hole = importlib.import_module("core.03_lanes.persistence.uet_space_capacity_used")
pytestmark = pytest.mark.physics
HOT, COLD, GAP = 10.0, 0.05, 1.293
FALL = log(HOT / COLD)


def cooling(s):
    return HOT * exp(-FALL * s)


def test_a_difference_opens_from_rest_and_the_balance_closes():
    for speed in (0.0, 0.01, 0.1, 1.0, 10.0):
        x, taken, burnt = fd.change(cooling, lambda T: FALL * speed * T**3, GAP)
        assert fd.store(x, COLD, GAP) == pytest.approx(taken - burnt, abs=1e-6)
        assert taken > burnt >= 0.0
        assert fd.store(x, COLD, GAP) == pytest.approx(COLD * ms.rel_entropy_2(x, ms.x_eq(GAP, COLD)), abs=1e-9)
    # the same from a start that is not at rest, and for a gap and pace of another kind
    x, taken, burnt = fd.change(lambda s: 2.0 - 1.5 * s, lambda T: 3.0, 0.7, x0=0.9)
    assert fd.store(x, 0.5, 0.7) - fd.store(0.9, 2.0, 0.7) == pytest.approx(taken - burnt, abs=1e-6) and burnt > 0.1


def test_the_intake_is_the_fall_of_store_with_the_dump():
    # derivative of T D at a fixed share against the entropy above rest
    rng = np.random.default_rng(1)
    for _ in range(40):
        x, T, gap, h = rng.uniform(0.02, 0.98), rng.uniform(0.2, 3), rng.uniform(0.3, 2), 1e-5
        slope = (fd.store(x, T + h, gap) - fd.store(x, T - h, gap)) / (2 * h)
        assert slope == pytest.approx(-(fd.disorder(x) - fd.disorder(ms.x_eq(gap, T))), abs=1e-7)


def test_no_lag_or_no_cooling_no_difference():
    left = [fd.store(fd.change(cooling, lambda T: FALL * r, GAP)[0], COLD, GAP) for r in (30.0, 300.0, 3000.0)]
    assert left[0] > 5 * left[1] > 25 * left[2] and left[2] < 1e-3
    x, taken, burnt = fd.change(lambda s: 0.5, lambda T: 5.0, GAP, x0=0.4)
    assert taken == pytest.approx(0.0, abs=1e-12) and burnt > 0
    # known relaxation in steady surroundings
    rest = ms.x_eq(GAP, 0.5)
    assert x - rest == pytest.approx((0.4 - rest) * exp(-5.0), rel=1e-5)
    assert fd.store(x, 0.5, GAP) < fd.store(0.4, 0.5, GAP)


def test_warming_again_takes_the_difference_back_from_a_frozen_thing():
    there_and_back = lambda s: cooling(2 * s) if s < 0.5 else cooling(2 - 2 * s)
    x, taken, burnt = fd.change(there_and_back, lambda T: 0.0, GAP)
    assert burnt == 0.0 and taken == pytest.approx(0.0, abs=1e-5) and fd.store(x, HOT, GAP) == pytest.approx(0.0, abs=1e-12)
    x, taken, burnt = fd.change(there_and_back, lambda T: 2.0, GAP)
    assert taken - burnt == pytest.approx(fd.store(x, HOT, GAP), abs=1e-5) and burnt > 0.05


def test_usable_energy_is_capped_but_the_room_is_not():
    x = 0.3
    T = np.array([1e-1, 1e-2, 1e-3])
    F = np.array([fd.store(x, t, GAP) for t in T])
    assert all(np.diff(F) > 0) and all(F < GAP * x)
    assert np.allclose(GAP * x - F, T * fd.disorder(x), rtol=1e-4)
    assert (F / T)[2] / (F / T)[1] == pytest.approx(10, rel=0.02)


def test_rest_state_of_matter():
    for T in (3.0, 0.3, 0.25, 0.2, 0.1):
        s = fd.at_rest(T)
        assert sum(s.values()) == pytest.approx(1.0, abs=1e-9)
        assert s["n"] / s["H"] == pytest.approx(exp(-1.293 / T))
    # deuteron-like independent form: helium from four at a time, number densities in units of the light
    T, m = 0.262, fd.M_N
    s = fd.at_rest(T)
    light = 2 * 1.2020569 / np.pi**2 * T**3
    wave = lambda mass: (mass * T / (2 * np.pi)) ** 1.5
    n_p, n_n = s["H"] * fd.ETA * light, s["n"] * fd.ETA * light
    n_he = wave(4 * m) * (n_p / (2 * wave(m))) ** 2 * (n_n / (2 * wave(m))) ** 2 * exp(28.2957 / T)
    assert 4 * n_he / (fd.ETA * light) == pytest.approx(s["He4"], rel=1e-6)
    he, fe = fd.turns("He4"), fd.turns("Fe56")
    assert he == pytest.approx(0.263, abs=0.001) and fe == pytest.approx(0.199, abs=0.001) and fd.turns("C12") is None
    # more nucleons for each photon: the turn comes hotter
    assert fd.turns("Fe56", eta=1e-7) > 1.1 * fe


def test_the_masses_and_the_bindings_agree():
    # binding from atom masses with the neutron at 1.00866492 u
    for k, (A, Z, binding) in fd.NUCLEI.items():
        mass = fd.MASS[k][0]
        assert (Z * fd.MASS["H"][0] + (A - Z) * 1.00866492 - mass) * fd.U == pytest.approx(binding, rel=1e-3)
    assert fd.fuel("Fe56") == 0.0 and fd.fuel("H") - fd.fuel("He4") == pytest.approx(26.731 / 4, abs=0.002)


def test_sizes_of_the_two_parts():
    q = fd.fuel_left(0.2436)
    assert q == pytest.approx(6.743, abs=0.002) and q / 938.27 == pytest.approx(0.00719, abs=1e-5)
    # 3.60 k for each photon of light; with neutrinos 7.04
    assert fd.disorder_now() * fd.ETA == pytest.approx(7.04, abs=0.01)
    burning = fd.disorder_of_burning(q)
    assert burning == pytest.approx(2.87e10, rel=0.01) and burning / fd.disorder_now() == pytest.approx(2.49, abs=0.01)
    assert q / 0.07 == pytest.approx(96.3, abs=0.1) and burning / (q / 0.07) == pytest.approx(2.98e8, rel=0.01)
    # the hole against our own Bekenstein-Hawking code
    for m in (1e20, fd.M_SUN):
        assert fd.disorder_in_hole(m) == pytest.approx(hole.hole_entropy(m) / hole.K_B / (m / fd.M_P), rel=1e-3)
    least = fd.hole_that_beats(q)
    assert fd.disorder_in_hole(least) == pytest.approx(burning) and least == pytest.approx(6.47e20, rel=0.01)
    # last stable orbit: energy 1 - 2/r over sqrt(1 - 3/r) at r = 6 M
    r = 6.0
    assert fd.freed_by_falling() == pytest.approx(1 - (1 - 2 / r) / (1 - 3 / r) ** 0.5) and fd.freed_by_falling() > 7 * q / 938.27
