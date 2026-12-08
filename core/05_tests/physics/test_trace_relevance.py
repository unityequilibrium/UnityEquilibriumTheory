"""Physics checks for wave TR3 (core/03_lanes/persistence/uet_trace_relevance.py): relevance rho of a fading trace."""

from __future__ import annotations

import importlib
import math
import random

import numpy as np
import pytest
from scipy import integrate

rel = importlib.import_module("core.03_lanes.persistence.uet_trace_relevance")
rd = importlib.import_module("core.03_lanes.persistence.uet_trace_reading")

pytestmark = pytest.mark.physics


def _entropy_quadrature(theta: float) -> float:
    """Independent route to I(theta): ln 2 - E[h(u)] by adaptive quadrature over the stationary density."""
    def f(y: float) -> float:
        u = 0.5 * (1.0 + y)
        h = -(u * math.log(u) + (1.0 - u) * math.log(1.0 - u))
        return rel.stationary_density(y, theta) * h
    return rel.LN2 - integrate.quad(f, -1.0, 1.0, limit=400, epsabs=1e-14, epsrel=1e-13)[0]


def _bin_table(theta: float, bins: int) -> np.ndarray:
    """Exact joint table p[x, bin] by quadrature of p(x, y) over each bin."""
    edges = np.linspace(-1.0, 1.0, bins + 1)
    table = np.zeros((2, bins))
    for j in range(bins):
        for i, x in enumerate((1, -1)):
            table[i, j] = integrate.quad(lambda y: rel.joint_density(y, theta, x), edges[j], edges[j + 1],
                                         epsabs=1e-14, epsrel=1e-12, limit=200)[0]
    return table


@pytest.mark.parametrize("seed", range(20))
def test_closed_form_matches_quadrature(seed: int) -> None:
    """Result 2: ln 2 - psi(2 theta + 1) + psi(theta + 1) equals the entropy integral at random theta."""
    theta = math.exp(random.Random(13100 + seed).uniform(math.log(0.3), math.log(30.0)))
    assert abs(rel.relevance_nats(theta) / _entropy_quadrature(theta) - 1.0) < 1e-10


@pytest.mark.parametrize("seed", range(20))
def test_density_solves_the_stationary_master_equation(seed: int) -> None:
    """Result 1: p(+, y), p(-, y) make both stationary two-state Fokker-Planck equations vanish (complex-step
    derivatives, random y, theta, k)."""
    rng = random.Random(13200 + seed)
    theta, y, k = rng.uniform(0.2, 8.0), rng.uniform(-0.95, 0.95), rng.uniform(0.1, 10.0)
    kappa, h = k / theta, 1e-30

    def flux(x: int, yy):
        return kappa * (x - yy) * rel.joint_density(yy, theta, x)

    pp, pm = rel.joint_density(y, theta, 1), rel.joint_density(y, theta, -1)
    dplus = (flux(1, complex(y, h))).imag / h
    dminus = (flux(-1, complex(y, h))).imag / h
    scale = abs(dplus) + abs(dminus) + k * (pp + pm)
    assert abs(-dplus - k * pp + k * pm) / scale < 1e-10
    assert abs(-dminus - k * pm + k * pp) / scale < 1e-10


@pytest.mark.parametrize("theta", [0.3, 0.7, 1.0, 2.5, 6.0])
def test_density_is_normalised_and_correlation_matches_the_moment_equation(theta: float) -> None:
    """Identity: P integrates to 1, and E[x y] = int y^2 P = kappa / (kappa + 2k) = 1 / (1 + 2 theta), the solution
    of the moment equation d<xy>/dt = kappa (1 - <xy>) - 2 k <xy>."""
    norm = integrate.quad(lambda y: rel.stationary_density(y, theta), -1, 1, limit=400)[0]
    exy = integrate.quad(lambda y: y * y * rel.stationary_density(y, theta), -1, 1, limit=400)[0]
    assert abs(norm - 1.0) < 1e-9
    assert abs(exy * (1.0 + 2.0 * theta) - 1.0) < 1e-9


def test_fast_fading_limit_is_one_bit() -> None:
    """Known limit through the general formula: theta -> 0 gives I -> ln 2 linearly, slope -pi^2/6."""
    for theta in (1e-4, 1e-5, 1e-6):
        assert abs((rel.LN2 - rel.relevance_nats(theta)) / theta / (math.pi ** 2 / 6.0) - 1.0) < 3.0 * theta * 4


def test_slow_fading_limit_converges_at_first_order() -> None:
    """Known limit: 4 theta I -> 1 with error O(1/theta) (ratio about 2 per doubling of theta)."""
    errs = [abs(4.0 * t * rel.relevance_nats(t) - 1.0) for t in (50.0, 100.0, 200.0, 400.0)]
    ratios = [errs[i] / errs[i + 1] for i in range(3)]
    assert all(1.8 < r < 2.2 for r in ratios)


def test_value_at_equal_rates() -> None:
    """rho(1) = 1 - 1 / (2 ln 2): psi(3) - psi(2) = 1/2."""
    assert abs(rel.relevance_fraction(1.0) - (1.0 - 1.0 / (2.0 * rel.LN2))) < 1e-14


@pytest.mark.parametrize("theta", [0.4, 1.0, 3.0])
def test_exact_simulation_reproduces_correlation_and_information(theta: float) -> None:
    """Independent route: event-driven exact simulation of telegraph state and trace. E[x y] within 5 standard
    errors of 1 / (1 + 2 theta); plug-in information on 20 bins within 0.006 nats of the exact binned value."""
    k = 1.0
    x, y = rel.simulate_exact(k, k / theta, 200_000, 40.0 * max(1.0, theta), seed=int(1000 * theta))
    prod = x * y
    assert abs(prod.mean() - 1.0 / (1.0 + 2.0 * theta)) < 5.0 * prod.std() / math.sqrt(prod.size)
    exact_binned = rd.mutual_information(_bin_table(theta, 20))
    assert abs(rel.binned_information(x, y, 20) - exact_binned) < 6e-3


@pytest.mark.parametrize("theta", [1.5, 3.0])
def test_kelly_gain_of_a_binned_reader_converges_to_the_closed_form(theta: float) -> None:
    """Result 2 with TR2: a Kelly reader of the trace on b bins gains the binned information, which rises to
    I(theta) with error O(1/b^2) (ratio about 4 per doubling of bins)."""
    errs = []
    for bins in (8, 16, 32):
        p = _bin_table(theta, bins)
        odds = np.array([2.0, 2.0])
        pe = p.sum(axis=1, keepdims=True)
        gain = rd.kelly_rate(p, rd.proportional_strategy(p), odds) - rd.kelly_rate(
            p, np.repeat(pe, bins, axis=1), odds)
        assert gain < rel.relevance_nats(theta) + 1e-12
        errs.append(rel.relevance_nats(theta) - gain)
    assert 3.5 < errs[0] / errs[1] < 4.5 and 3.5 < errs[1] / errs[2] < 4.5


@pytest.mark.parametrize("seed", range(20))
def test_noise_never_adds_information(seed: int) -> None:
    """Data processing: reading through Gaussian noise gives at most I(theta) and at least 0."""
    rng = random.Random(13300 + seed)
    theta = rng.uniform(0.2, 5.0)
    q = math.exp(rng.uniform(math.log(0.3), math.log(60.0 / theta)))  # amplitude q theta up to 60
    i_noisy = rel.noisy_information(theta, q)
    assert -1e-10 < i_noisy < rel.relevance_nats(theta) + 1e-9


@pytest.mark.parametrize("theta", [0.5, 2.0])
def test_noisy_reading_limits(theta: float) -> None:
    """Known limits through the general path: no signal gives no information; as the amplitude grows
    (A = 10, 20, 40, 80) the noisy information rises to I(theta) and the gap shrinks each time."""
    assert abs(rel.noisy_information(theta, 1e-6)) < 1e-9
    gaps = [rel.relevance_nats(theta) - rel.noisy_information(theta, A / theta) for A in (10.0, 20.0, 40.0, 80.0)]
    assert all(g > 0 for g in gaps) and gaps[0] > gaps[1] > gaps[2] > gaps[3]
    assert gaps[3] < 0.02 * rel.relevance_nats(theta)


def test_noisy_information_grid_convergence() -> None:
    """Convergence: doubling Jacobi nodes and z points changes I(x; z) less each time (three grids)."""
    vals = [rel.noisy_information(0.3, 50.0, n, z) for n, z in ((6, 41), (12, 81), (25, 161), (50, 321))]
    d = [abs(vals[i + 1] - vals[i]) for i in range(3)]
    assert d[0] > d[1] > d[2] and d[2] < 1e-6


@pytest.mark.parametrize("q", [10.0, 100.0, 1e3, 1e4, 1e5])
def test_selected_fade_follows_leading_order(q: float) -> None:
    """Result 3: theta*(q) is a true interior maximum, and q theta* / sqrt(2 ln q) stays within 10 percent of 1
    over four decades of q (leading order only; the log corrections are not derived)."""
    theta_star, i_star = rel.best_fade(q)
    assert i_star > rel.noisy_information(0.5 * theta_star, q)
    assert i_star > rel.noisy_information(2.0 * theta_star, q)
    assert abs(theta_star / rel.best_fade_leading_order(q) - 1.0) < 0.10
