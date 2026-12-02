"""Physics tests for wave FR1 (03_lanes/observation/uet_frame_store.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import log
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


fr = load("observation/uet_frame_store.py")
RNG = np.random.default_rng(1202)


def random_case(rng):
    n = int(rng.integers(3, 10))
    E, T = np.sort(rng.uniform(0, 4, n)), rng.uniform(0.2, 3)
    p = rng.dirichlet(np.ones(n))
    k = int(rng.integers(1, n + 1))
    frame = np.concatenate([np.arange(k), rng.integers(0, k, n - k)])
    rng.shuffle(frame)
    return E, T, p, frame


# 1 store seen by a frame ------------------------------------------------------------------------------------------------
def test_frame_store_is_free_energy_of_the_frame_description():
    for _ in range(40):
        E, T, p, frame = random_case(RNG)
        q = fr.gibbs(E, T)
        direct = fr.free_energy(fr.described_state(p, q, frame), E, T) - fr.free_energy(q, E, T)
        assert fr.frame_store(p, q, frame, T) == pytest.approx(direct, rel=1e-10, abs=1e-13)


def test_full_frame_sees_the_whole_store_and_one_cell_sees_none():
    for _ in range(30):
        E, T, p, _ = random_case(RNG)
        q = fr.gibbs(E, T)
        n = len(p)
        assert fr.frame_store(p, q, np.arange(n), T) == pytest.approx(fr.store(p, q, T), rel=1e-12)
        assert fr.frame_store(p, q, np.zeros(n, int), T) == pytest.approx(0.0, abs=1e-14)


# 2 finer frames see more ------------------------------------------------------------------------------------------------
def test_finer_frame_sees_at_least_as_much_store():
    for _ in range(60):
        E, T, p, fine = random_case(RNG)
        q = fr.gibbs(E, T)
        k = fine.max() + 1
        merge = RNG.integers(0, max(1, k // 2), k)
        coarse = merge[fine]
        s_full, s_fine, s_coarse = fr.store(p, q, T), fr.frame_store(p, q, fine, T), fr.frame_store(p, q, coarse, T)
        assert s_full >= s_fine - 1e-13 >= s_coarse - 2e-13


def test_frames_agree_when_matter_is_at_rest_inside_the_coarse_cells():
    for _ in range(30):
        E, T, p, coarse = random_case(RNG)
        q = fr.gibbs(E, T)
        rested = fr.described_state(p, q, coarse)
        assert fr.store(rested, q, T) == pytest.approx(fr.frame_store(rested, q, coarse, T), rel=1e-10, abs=1e-13)


# 3 Gibbs mixing ---------------------------------------------------------------------------------------------------------
def test_gibbs_mixing_two_frames_count_jaynes_work_and_zero():
    for f in RNG.uniform(0.01, 0.99, 30):
        T = RNG.uniform(0.2, 3)
        p, q, labels, side = fr.labelled_gas(f)
        assert fr.frame_store(p, q, labels, T) == pytest.approx(fr.jaynes_mixing_work(f, T), rel=1e-12)
        assert fr.frame_store(p, q, side, T) == pytest.approx(0.0, abs=1e-14)
        assert fr.store(p, q, T) == pytest.approx(fr.jaynes_mixing_work(f, T), rel=1e-12)


def test_gibbs_mixing_vanishes_for_a_trace_of_the_second_gas():
    T = 1.0
    for f in (1e-4, 1e-6, 1e-8):
        p, q, labels, _ = fr.labelled_gas(f)
        assert fr.frame_store(p, q, labels, T) == pytest.approx(f * (1 - log(f)), rel=1e-3)


# 4 widening a frame by reading -------------------------------------------------------------------------------------------
def test_reading_adds_temperature_times_mutual_information():
    for _ in range(40):
        nx, nm = int(RNG.integers(2, 7)), int(RNG.integers(2, 6))
        joint = RNG.dirichlet(np.ones(nx * nm)).reshape(nx, nm)
        E, T = np.sort(RNG.uniform(0, 4, nx)), RNG.uniform(0.2, 3)
        q = fr.gibbs(E, T)
        before = fr.store(joint.sum(1), q, T)
        assert fr.store_after_reading(joint, q, T) == pytest.approx(before + T * fr.mutual_information(joint), rel=1e-10)


def test_piston_work_converges_at_second_order():
    T, v0, v1 = 1.3, 0.5, 0.93
    exact = T * log(v1 / v0)
    errs = [abs(fr.piston_work(v0, v1, T, n) - exact) for n in (8, 16, 32)]
    assert errs[0] / errs[1] == pytest.approx(4.0, rel=0.05)
    assert errs[1] / errs[2] == pytest.approx(4.0, rel=0.05)


def test_szilard_best_work_by_piston_equals_temperature_times_information():
    for eps in (0.0, 0.02, 0.1, 0.25, 0.4):
        T = 0.8
        w, v = fr.best_szilard_work(eps, T, 4000)
        assert w == pytest.approx(T * fr.szilard_information(eps), rel=1e-6, abs=1e-9)
        assert v == pytest.approx(1 - eps, abs=1e-4)


def test_szilard_is_a_frame_widened_by_reading():
    T = 0.8
    q = np.array([0.5, 0.5])
    for eps in (0.02, 0.1, 0.3):
        joint = np.array([[(1 - eps) / 2, eps / 2], [eps / 2, (1 - eps) / 2]])
        assert fr.frame_store(q, q, np.array([0, 1]), T) == pytest.approx(0.0, abs=1e-15)
        assert fr.store_after_reading(joint, q, T) == pytest.approx(fr.best_szilard_work(eps, T, 4000)[0], rel=1e-6)


# 5 the price ------------------------------------------------------------------------------------------------------------
def test_a_full_cycle_gains_nothing_at_best():
    for _ in range(60):
        nx, nm = int(RNG.integers(2, 7)), int(RNG.integers(2, 6))
        joint = RNG.dirichlet(np.ones(nx * nm) * RNG.uniform(0.2, 3)).reshape(nx, nm)
        assert fr.cycle_net_work(joint, RNG.uniform(0.2, 3)) <= 1e-12


def test_cycle_shortfall_is_the_reading_error():
    T = 1.0
    exact = np.array([[0.5, 0.0], [0.0, 0.5]])
    assert fr.cycle_net_work(exact, T) == pytest.approx(0.0, abs=1e-14)
    for _ in range(20):
        a, b, c = RNG.dirichlet(np.ones(3))
        coarse_exact = np.array([[a, 0.0], [b, 0.0], [0.0, c]])  # an exact reading through a coarser frame
        assert fr.cycle_net_work(coarse_exact, T) == pytest.approx(0.0, abs=1e-14)
    for _ in range(30):
        joint = RNG.dirichlet(np.ones(12)).reshape(4, 3)
        h_m_given_x = fr.shannon(joint) - fr.shannon(joint.sum(1))
        assert fr.cycle_net_work(joint, T) == pytest.approx(-T * h_m_given_x, rel=1e-10)
    for eps in (0.01, 0.1, 0.3):
        noisy = np.array([[(1 - eps) / 2, eps / 2], [eps / 2, (1 - eps) / 2]])
        assert fr.cycle_net_work(noisy, T) < -1e-3


# 6 size -------------------------------------------------------------------------------------------------------------------
def test_size_one_mole_half_and_half_at_room_temperature():
    assert fr.molar_mixing_work(0.5, 300.0) == pytest.approx(8.314462618 * 300.0 * log(2), rel=1e-9)
    assert fr.molar_mixing_work(0.5, 300.0) == pytest.approx(1728.94, rel=1e-5)
