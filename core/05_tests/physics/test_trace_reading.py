"""Physics checks for wave TR2 (core/03_lanes/persistence/uet_trace_reading.py): what one bit of trace is worth."""

from __future__ import annotations

import importlib
import math
import random

import numpy as np
import pytest

rd = importlib.import_module("core.03_lanes.persistence.uet_trace_reading")
l3 = importlib.import_module("core.03_lanes.persistence.uet_layer3_trace_feedback")

pytestmark = pytest.mark.physics


def _joint(rng: random.Random, E: int = 3, C: int = 4) -> tuple[np.ndarray, np.ndarray]:
    p = np.array([[rng.uniform(0.01, 1.0) ** 2 for _ in range(C)] for _ in range(E)])
    odds = np.array([rng.uniform(0.5, 5.0) for _ in range(E)])
    return p / p.sum(), odds


@pytest.mark.parametrize("seed", range(20))
def test_cue_adds_exactly_the_mutual_information(seed: int) -> None:
    """Result 1: proportional reading gains I(E; C) nats per generation for any payoffs."""
    p, odds = _joint(random.Random(12100 + seed))
    with_cue = rd.kelly_rate(p, rd.proportional_strategy(p), odds)
    pe = p.sum(axis=1, keepdims=True)
    without = rd.kelly_rate(p, np.repeat(pe, p.shape[1], axis=1), odds)
    assert abs((with_cue - without) / rd.mutual_information(p) - 1.0) < 1e-12


@pytest.mark.parametrize("seed", range(20))
def test_general_optimiser_finds_the_same_optimum(seed: int) -> None:
    """Independent route: BFGS over all strategies reaches the proportional rate with and without the cue."""
    p, odds = _joint(random.Random(12200 + seed))
    best_with = rd.best_rate_numerical(p, odds, True, seed)
    best_without = rd.best_rate_numerical(p, odds, False, seed)
    assert abs(best_with - rd.kelly_rate(p, rd.proportional_strategy(p), odds)) < 1e-8
    assert abs((best_with - best_without) - rd.mutual_information(p)) < 1e-8


@pytest.mark.parametrize("seed", range(20))
def test_no_other_reading_gains_more(seed: int) -> None:
    rng = random.Random(12300 + seed)
    p, odds = _joint(rng)
    best = rd.kelly_rate(p, rd.proportional_strategy(p), odds)
    for _ in range(50):
        b = np.array([[rng.uniform(0.001, 1.0) for _ in range(p.shape[1])] for _ in range(p.shape[0])])
        assert rd.kelly_rate(p, b / b.sum(axis=0, keepdims=True), odds) <= best + 1e-14


def test_population_simulation_converges_to_the_kelly_rate() -> None:
    """Second route: a simulated population's realised log growth approaches G*, error ~ n^(-1/2) on three grids."""
    p, odds = _joint(random.Random(12400))
    b = rd.proportional_strategy(p)
    target = rd.kelly_rate(p, b, odds)
    rms = []
    for n in (4_000, 16_000, 64_000):
        errs = [rd.simulate_growth(p, b, odds, n, seed) - target for seed in range(40)]
        rms.append(math.sqrt(np.mean(np.square(errs))))
    assert 1.6 < rms[0] / rms[1] < 2.5 and 1.6 < rms[1] / rms[2] < 2.5


def test_limits_useless_and_perfect_cues() -> None:
    """An independent cue gains nothing; a cue that names the state gains the full entropy H(E)."""
    pe = np.array([0.5, 0.3, 0.2]); pc = np.array([0.1, 0.6, 0.3])  # noqa: E702
    assert abs(rd.mutual_information(np.outer(pe, pc))) < 1e-15
    perfect = np.diag(pe)
    assert abs(rd.mutual_information(perfect) + float(np.sum(pe * np.log(pe)))) < 1e-14


@pytest.mark.parametrize("seed", range(20))
def test_beta_is_growth_gain_per_bit_at_the_resident_state(seed: int) -> None:
    """Result 2 through the layer-3 code: at R = R*(0) = d / a0 the growth per generation (a(E) R - d) / d equals
    beta E exactly, so the Kelly bound Delta G <= E ln 2 means beta <= ln 2 per relevant bit."""
    rng = random.Random(12500 + seed)
    a0, d, beta, E = rng.uniform(0.1, 3.0), rng.uniform(0.05, 2.0), rng.uniform(0.0, 2.0), rng.uniform(0.0, 3.0)
    R = d / a0
    a = float(l3.capture(np.array([a0]), np.array([beta]), E)[0])
    assert abs((a * R - d) / d - beta * E) < 1e-12 * max(1.0, beta * E)
    assert abs(rd.beta_max_per_bit() - math.log(2.0)) < 1e-15


def test_energy_scale_of_the_feedback() -> None:
    """Results 3-4: the writer energy for a full ln 2 gain is k_B T ln 2 / r (about 2.9e-21 J at 300 K), 10 to 11
    orders below a bacterium's energy per division; S_c rises as readability r or relevance rho fall."""
    e = rd.energy_for_full_gain(300.0)
    assert abs(e - 2.87e-21) < 1e-23
    assert 10.0 < math.log10(1e-10 / e) < 11.0 and 11.0 < math.log10(1e-9 / e) < 12.0
    f = rd.feedback_per_joule_max
    assert abs(f(300.0, 1.0, 1.0) / f(300.0, 0.5, 1.0) - 2.0) < 1e-12 and abs(f(300.0, 1.0, 1.0) / f(300.0, 1.0, 0.1) - 10.0) < 1e-12
    trace_part = 0.2 * (1.5 - 1.0) / f(300.0)       # kappa (R*_2(0)/R*_1 - 1) k_B T / (r rho)
    assert trace_part / (0.1 * 1.0) < 1e-19        # negligible next to delta R*_1 at 300 K (result 4)
    assert rd.switch_supply_lower_bound(0.1, 1.0, 1.5, 0.2, 300.0) >= 0.1
    assert abs(rd.feedback_per_joule_max(300.0) * rd.K_B * 300.0 - 1.0) < 1e-12
