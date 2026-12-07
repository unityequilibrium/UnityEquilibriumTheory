"""Physics checks for wave LD1 (the condensation switch's steepness from the spread of uplift)."""

import sys
from math import exp, log
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_hole_loop as hl  # noqa: E402
import uet_lift_spread as ls  # noqa: E402

pytestmark = pytest.mark.physics

LIFTS = (1.05, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0)
UP1_DRAG = (1.542, 3.141, 5.524, 8.695, 13.408, 20.531, 34.253)  # UP1 R_crit with sphere drag, a0 = 5e-3


def _power_curve(rng):
    a, g = float(10 ** rng.uniform(-0.5, 1.0)), float(rng.uniform(0.5, 2.0))
    return a, g, ls.RCurve(LIFTS, [a * u ** g for u in LIFTS])


def _params(seed):
    rng = np.random.default_rng(1600 + seed)
    a, g, cv = _power_curve(rng)
    return rng, a, g, cv, float(rng.uniform(1.05, 4.0)), float(rng.uniform(0.1, 1.2)), float(10 ** rng.uniform(-1, 0))


@pytest.mark.parametrize("seed", range(20))
def test_lognormal_share_through_a_power_law_threshold(seed):
    # derivation: R = A u^g, ln u ~ N(ln m, w)  =>  s(x) = eps Q((ln(x/A)/g - ln m) / w)
    rng, a, g, cv, m, w, eps = _params(seed)
    x = a * m ** g * exp(float(rng.uniform(-1.5, 1.5)))
    exact = eps * norm.sf((log(x / a) / g - log(m)) / w)
    assert ls.share(x, cv, "lognormal", m, w, eps) == pytest.approx(exact, rel=1e-10)
    z = (log(x / a) / g - log(m)) / w
    assert ls.steepness(x, cv, "lognormal", m, w) == pytest.approx(norm.pdf(z) / norm.sf(z) / (w * g), rel=1e-9)


@pytest.mark.parametrize("seed", range(20))
def test_loglogistic_spread_is_hl1s_switch(seed):
    # second route to HL1: a log-logistic spread through R = A u^g is exactly s = eps / (1 + (x/x*)^n),
    # x* = A m^g, n = 1/(w g); pinning and loop gain then equal hl.pinned_ratio and hl.loop_gain (eps = 1)
    rng, a, g, cv, m, w, _ = _params(seed)
    f = float(10 ** rng.uniform(-3.5, -1.3))
    xstar, n = a * m ** g, 1.0 / (w * g)
    x = xstar * exp(float(rng.uniform(-1.0, 1.0)))
    assert ls.share(x, cv, "loglogistic", m, w) == pytest.approx(hl.share(x, xstar, n), rel=1e-10)
    xs, e = ls.pinned(f, cv, "loglogistic", m, w)
    assert xs / xstar == pytest.approx(hl.pinned_ratio(f, n), rel=1e-10)
    assert hl.A_COOL * e == pytest.approx(hl.loop_gain(f, n), rel=1e-10)


@pytest.mark.parametrize("seed", range(20))
def test_power_law_tail_gives_constant_steepness(seed):
    # known limit: Q = u^(-1/w) through R = A u^g gives s = eps (x/A)^(-1/(w g)): steepness 1/(w g) at every x
    rng, a, g, cv, _, w, eps = _params(seed)
    f = eps * float(10 ** rng.uniform(-3, -0.5))
    xs, e = ls.pinned(f, cv, "pareto", 1.0, w, eps)
    assert e == pytest.approx(1.0 / (w * g), rel=1e-10)
    assert xs == pytest.approx(a * (eps / f) ** (w * g), rel=1e-9)
    w10, e10 = ls.pareto_for(xs, f, cv, eps)
    assert w10 == pytest.approx(w, rel=1e-9) and e10 == pytest.approx(e, rel=1e-9)


@pytest.mark.parametrize("seed", range(20))
def test_steepness_is_the_log_slope_of_the_share_on_the_up1_curve(seed):
    # identity on the tabulated UP1 curve: steepness = -d ln s / d ln x (central difference)
    rng = np.random.default_rng(1700 + seed)
    cv = ls.RCurve(LIFTS, UP1_DRAG)
    fam = ls.FAMILIES[seed % 3]
    m, w = float(rng.uniform(1.05, 2.5)), float(rng.uniform(0.2, 1.0))
    x = float(np.exp(rng.uniform(log(2.0), log(30.0))))
    h = 1e-5
    fd = -(log(ls.share(x * exp(h), cv, fam, m, w)) - log(ls.share(x * exp(-h), cv, fam, m, w))) / (2 * h)
    assert ls.steepness(x, cv, fam, m, w) == pytest.approx(fd, rel=1e-6)


@pytest.mark.parametrize("seed", range(20))
def test_pinned_state_holds_the_holes_share(seed):
    # identity: s(x_s) = f, and the steepness there is the one pinned() reports
    rng = np.random.default_rng(1800 + seed)
    cv = ls.RCurve(LIFTS, UP1_DRAG)
    fam = ls.FAMILIES[seed % 3]
    m, w, eps = float(rng.uniform(1.05, 2.5)), float(rng.uniform(0.2, 1.0)), float(rng.uniform(0.1, 1.0))
    f = eps * float(10 ** rng.uniform(-3.5, -1))
    xs, e = ls.pinned(f, cv, fam, m, w, eps)
    assert ls.share(xs, cv, fam, m, w, eps) == pytest.approx(f, rel=1e-9)
    assert ls.steepness(xs, cv, fam, m, w) == pytest.approx(e, rel=1e-9)


@pytest.mark.parametrize("tau", (0.1, 0.3, 1.0))
def test_narrowest_lognormal_sits_on_the_stability_edge(tau):
    # the spread lognormal_for returns pins x = 10 and puts the HL1 loop exactly at onset
    cv = ls.RCurve(LIFTS, UP1_DRAG)
    f = 2.648e-3
    w, med = ls.lognormal_for(10.0, f, cv, tau)
    xs, e = ls.pinned(f, cv, "lognormal", med, w)
    assert xs == pytest.approx(10.0, rel=1e-9)
    assert abs(hl.growth(hl.A_COOL * e, 5.0 / 3.0, 0.1, tau, 40)[0]) < 1e-7
    assert hl.growth(hl.A_COOL * e * 0.98, 5.0 / 3.0, 0.1, tau, 40)[0] < 0.0  # a wider spread is steady
