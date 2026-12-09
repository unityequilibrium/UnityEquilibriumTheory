"""Physics tests for wave SR1 (03_lanes/observation/uet_seed_rule_bounds.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
sr = importlib.import_module("core.03_lanes.observation.uet_seed_rule_bounds")
sc1 = importlib.import_module("core.03_lanes.observation.uet_seed_count_inflation")
RNG = np.random.default_rng(61)
MUS = [float(RNG.uniform(0.2, 1.4)) for _ in range(20)]


@pytest.mark.parametrize("mu", MUS)
def test_slope_of_scale_with_slot_count(mu):
    """Derivation check through SC1's general path: d ln V^1/4 / d mu = 6 pi^2 exactly."""
    h = 1e-3
    slope = (sr.ln_v(mu + h) - sr.ln_v(mu - h)) / (2 * h)
    assert slope == pytest.approx(6 * math.pi ** 2, rel=1e-9)


@pytest.mark.parametrize("mu", MUS)
def test_inverse_of_scale(mu):
    assert sr.mu_of_l1(sr.ln_v(mu)) == pytest.approx(mu, rel=1e-12)


@pytest.mark.parametrize("mu,x,w", [(1.0, 1e-10, 0.0), (0.7, 1e-30, 1.0), (0.5, 1e-5, 0.6), (1.1, 1e-20, 0.2)])
def test_reheating_exponent(mu, x, w):
    """ln V^1/4 shifts by -e ln x with e = 1/(3(1+w)) - 1/4; w = 1/3 makes x drop out."""
    e = 1.0 / (3.0 * (1.0 + w)) - 0.25
    assert sr.ln_v(mu, x=x, w=w) - sr.ln_v(mu) == pytest.approx(-e * math.log(x), rel=1e-10, abs=1e-10)
    assert sr.ln_v(mu, x=x, w=1.0 / 3.0) == pytest.approx(sr.ln_v(mu), abs=1e-10)


def test_edges_meet_the_bounds():
    """At the upper edge (w <= 1/3) r equals the bound; at the lower edge instant reheating sits on the BBN floor."""
    lo, hi = sr.mu_range()
    assert sc1.tensor_ratio(math.exp(sr.ln_v(hi))) == pytest.approx(sr.R_BOUND, rel=1e-9)
    assert 4 * sr.ln_v(lo) == pytest.approx(sr.ln_rho_bbn(), rel=1e-12)


@pytest.mark.parametrize("stiff", [False, True])
def test_scan_over_reheating_agrees_with_closed_edges(stiff):
    """Second route: a brute-force search over (w, x) finds the same allowed interval."""
    lo, hi = sr.mu_range(stiff=stiff)
    ws = np.linspace(0.0, 1.0, 41) if stiff else np.linspace(0.0, 1.0 / 3.0, 21)
    for mu, expect in ((lo - 0.003, False), (lo + 0.003, True), (hi - 0.003, True), (hi + 0.003, False)):
        assert sr.allowed_by_scan(mu, ws=ws) is expect


def test_candidate_verdicts_follow_from_the_interval():
    lo, hi = sr.mu_range(stiff=True)
    rep = sr.report()["candidates"]
    for c in rep.values():
        assert c["allowed"] is (lo <= c["mu"] <= hi)
        assert c["allowed"] is sr.allowed_by_scan(c["mu"])
