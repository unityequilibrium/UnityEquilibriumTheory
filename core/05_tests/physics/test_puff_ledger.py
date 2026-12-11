"""Physics tests for wave H7 (03_lanes/open_system/uet_puff_ledger.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
pl = importlib.import_module("core.03_lanes.open_system.uet_puff_ledger")
pb = importlib.import_module("core.03_lanes.open_system.uet_pipe_burn")
RNG = np.random.default_rng(7007)


def test_crossing_matches_published_point():
    """Reading the published fits: b = d at Re 2040 +- 10 (Avila 2011)."""
    rx = pl.crossing_re()
    assert abs(rx - 2040.0) <= 10.0
    assert pl.net_rate(rx) == pytest.approx(0.0, abs=1e-15)
    assert pl.net_rate(rx - 50) < 0 < pl.net_rate(rx + 50)


def test_ten_reynolds_above_gives_factor_four():
    """Superexponential rates: 10 above the crossing, splitting outweighs decay by about 4 (paper's statement)."""
    assert math.exp(pl.log_rate_ratio(pl.crossing_re() + 10.0)) == pytest.approx(4.0, rel=0.15)


def test_contact_process_shift_is_small():
    """The 1D contact-process threshold (b/d about 3.3) sits within 10 Re of the balance point."""
    shift = pl.crossing_re(pl.DP_RATIO_1D) - pl.crossing_re()
    assert 0.0 < shift < 10.0


@pytest.mark.parametrize("Re", list(RNG.uniform(1700, 2400, size=20)))
def test_log_ratio_two_routes(Re):
    """ln(b/d) from the closed form equals ln tau_d - ln tau_s from the fitted times."""
    assert pl.log_rate_ratio(Re) == pytest.approx(math.log(pl.tau_decay(Re)) - math.log(pl.tau_split(Re)),
                                                  rel=1e-10, abs=1e-12)


@pytest.mark.parametrize("b,d", [tuple(x) for x in RNG.uniform(0.2, 2.0, size=(20, 2))])
def test_extinction_gamblers_ruin_vs_monte_carlo(b, d):
    """Identity: a linear birth-death line from one puff hits 0 before M with the gambler's-ruin probability."""
    M, n = 25, 20000
    exact = pl.extinction_before(b, d, M)
    mc = pl.simulate_extinction(b, d, M, n, seed=int(1e6 * b))
    assert abs(mc - exact) < 4.5 * math.sqrt(exact * (1 - exact) / n) + 1e-3


@pytest.mark.parametrize("b,d", [tuple(x) for x in RNG.uniform(0.2, 2.0, size=10)[:, None] * np.array([[1.0, 0.5]])])
def test_extinction_limit_large_cap(b, d):
    """Known limit: as the cap M grows the ruin probability tends to min(1, d/b)."""
    assert pl.extinction_before(b, d, 400) == pytest.approx(pl.extinction_probability(b, d), rel=1e-12)


@pytest.mark.parametrize("R,G,eta,rho", [(float(10 ** RNG.uniform(-3, -1)), float(10 ** RNG.uniform(0, 3)),
                                          float(10 ** RNG.uniform(-3, -1)), float(RNG.uniform(500, 1500)))
                                         for _ in range(20)])
def test_laminar_friction_from_h2_ledger(R, G, eta, rho):
    """Second route: the H2 burn of Poiseuille flow equals f = 64/Re in Delta P = f (L/D) rho U^2/2, times Q."""
    L = 1.0
    Q = pb.flux(lambda r: pb.steady_u(r, R, G, eta), R)
    Phi = pb.burn(lambda r: -G * r / (2 * eta), R, L, eta)
    U, D = Q / (math.pi * R * R), 2 * R
    Re = rho * U * D / eta
    assert Phi == pytest.approx(pl.f_laminar(Re) * (L / D) * rho * U * U / 2 * Q, rel=1e-10)


def test_turbulent_burns_more_at_transition():
    """At equal flux the Blasius pipe burns about 1.5 times the laminar one at the crossing (ratio grows as Re^0.75)."""
    rx = pl.crossing_re()
    assert pl.burn_ratio(rx) == pytest.approx(1.50, rel=0.01)
    assert pl.burn_ratio(2 * rx) / pl.burn_ratio(rx) == pytest.approx(2 ** 0.75, rel=1e-12)
