"""Physics checks for wave TR1 (core/03_lanes/persistence/uet_trace_in_action.py): the trace in a closed action."""

from __future__ import annotations

import importlib
import math
import random

import numpy as np
import pytest

tr = importlib.import_module("core.03_lanes.persistence.uet_trace_in_action")

pytestmark = pytest.mark.physics

N, D = 800, 300


def _system(rng: random.Random, kc2: float):
    M1 = rng.uniform(20.0, 80.0)
    K1 = rng.uniform(0.5, 2.0)
    M2, K2 = rng.uniform(0.5, 3.0), rng.uniform(0.3, 2.0)
    masses, K = tr.build(N, M1, K1, D, M2, K2, kc2)
    x0 = np.zeros(N + 2); x0[0] = rng.uniform(0.5, 2.0)  # noqa: E702
    v0 = np.zeros(N + 2); v0[0] = rng.uniform(-0.2, 0.2)  # noqa: E702
    return tr.Solution(masses, K, x0, v0), K1, K2


@pytest.mark.parametrize("seed", range(5))
def test_closed_action_conserves_total_energy(seed: int) -> None:
    """Result 1: one Lagrangian, no dissipation by hand; total energy is constant to roundoff."""
    sol, _, _ = _system(random.Random(11100 + seed), 0.2)
    E0 = sol.total_energy(0.0)
    for t in (5.0, 150.0, 450.0, 750.0):
        assert abs(sol.total_energy(t) / E0 - 1.0) < 1e-12


def test_writer_friction_converges_to_chain_impedance() -> None:
    """Result 2, known limit through the general path: the heavy writer's energy decays at Z / M1 (Rubin 1960); the
    relative error falls as 1 / M1 on three grids."""
    errs = []
    for M1 in (25.0, 100.0, 400.0):
        errs.append(abs(tr.writer_decay_rate(M1, N=1100) * M1 / tr.impedance() - 1.0))
    assert errs[2] < 2e-3
    assert 2.8 < errs[0] / errs[1] < 4.5 and 2.8 < errs[1] / errs[2] < 4.5


@pytest.mark.parametrize("seed", range(5))
def test_energy_used_is_the_energy_written(seed: int) -> None:
    """Result 2: before anything reaches the far end, what the writer lost is in the chain (plus coupling springs)."""
    sol, K1, _ = _system(random.Random(11200 + seed), 0.0)
    E0 = sol.total_energy(0.0)
    for t in (100.0, 250.0, 500.0):
        lost = E0 - tr.writer_energy(sol, t, K1)
        written = sol.total_energy(t) - tr.writer_energy(sol, t, K1)
        assert abs(written / lost - 1.0) < 1e-10 and lost > 0


@pytest.mark.parametrize("seed", range(5))
def test_trace_is_seen_only_later(seed: int) -> None:
    """Result 3: the later system at distance d gets less than 1e-8 of its later energy before t = 0.8 d / c."""
    sol, _, K2 = _system(random.Random(11300 + seed), 0.2)
    before = max(tr.later_energy(sol, t, K2) for t in np.linspace(0.0, 0.8 * D, 120))
    after = max(tr.later_energy(sol, t, K2) for t in np.linspace(D, 2.5 * D, 240))
    assert after > 0 and before / after < 1e-8


@pytest.mark.parametrize("seed", range(5))
def test_reading_the_trace_does_not_push_the_writer(seed: int) -> None:
    """Result 4: attaching the later system changes the writer's motion by less than 1e-8 before 1.8 d / c (a reply
    needs the round trip 2 d / c), while the later system itself is changed by order one."""
    rng = random.Random(11400 + seed)
    state = rng.getstate()
    with_reader, K1, K2 = _system(rng, 0.2)
    rng.setstate(state)
    without_reader, _, _ = _system(rng, 0.0)
    for t in np.linspace(10.0, 1.8 * D, 40):
        xa, _ = with_reader.state(t)
        xb, _ = without_reader.state(t)
        assert abs(xa[0] - xb[0]) < 1e-8 * max(1.0, abs(xb[0]))
    assert tr.later_energy(with_reader, 2.0 * D, K2) > 1e3 * tr.later_energy(without_reader, 2.0 * D, K2) + 1e-30


def test_readable_fraction_of_a_trace() -> None:
    """Result 5: readable bits log2(1 + x) never exceed the Landauer count x / ln 2; r = 1 - x/2 + x^2/3 + ... for small
    traces and r x / ln x -> 1 with error about 1 / (x ln x) for large ones."""
    for x in np.logspace(-4, 6, 60):
        assert tr.readable_bits(x) <= tr.written_bits(x) * (1 + 1e-15)
    for x in (1e-2, 5e-3, 2.5e-3):
        assert abs((tr.readable_fraction(x) - (1.0 - x / 2.0)) / x**2 - 1.0 / 3.0) < x
    for x in (1e3, 1e5, 1e7):
        assert abs(tr.readable_fraction(x) * x / math.log(x) - 1.0) < 2.0 / (x * math.log(x))
