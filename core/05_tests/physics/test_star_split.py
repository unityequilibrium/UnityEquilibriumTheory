"""Physics checks for wave SF1 (the loop with stars: floor and allowed star share)."""

import sys
from math import exp, log
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_lift_spread as ls  # noqa: E402
import uet_star_split as sf  # noqa: E402

pytestmark = pytest.mark.physics

LIFTS = (1.05, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0)
UP1_DRAG = (1.542, 3.141, 5.524, 8.695, 13.408, 20.531, 34.253)  # UP1 R_crit with sphere drag, a0 = 5e-3


def _case(seed):
    rng = np.random.default_rng(2600 + seed)
    a, g = float(10 ** rng.uniform(-0.5, 1.0)), float(rng.uniform(0.5, 2.0))
    cv = ls.RCurve(LIFTS, [a * u ** g for u in LIFTS])
    m, w = float(rng.uniform(1.05, 4.0)), float(rng.uniform(0.1, 1.2))
    eps = float(10 ** rng.uniform(-1.2, 0))
    f = float(10 ** rng.uniform(-4, -2)) * eps
    s = float(10 ** rng.uniform(-3.5, -1)) * eps
    return rng, a, g, cv, m, w, eps, f, s


@pytest.mark.parametrize("seed", range(20))
def test_allowed_star_share_through_a_power_law_threshold(seed):
    # derivation: R = A u^g, ln u ~ N(ln m, w)  =>  s(x) = eps Q((ln(x/A)/g - ln m) / w) - f
    rng, a, g, cv, m, w, eps, f, _ = _case(seed)
    x = a * m ** g * exp(float(rng.uniform(-1.5, 1.5)))
    exact = eps * norm.sf((log(x / a) / g - log(m)) / w) - f
    assert sf.star_share(x, f, cv, "lognormal", m, w, eps) == pytest.approx(exact, rel=1e-9, abs=1e-14)


@pytest.mark.parametrize("seed", range(20))
def test_loglogistic_floor_shift_second_route(seed):
    # second route: closed-form odds ratio against the general pinning path
    _, a, g, cv, m, w, eps, f, s = _case(seed)
    x0, _ = sf.pinned_with_stars(0.0, f, cv, "loglogistic", m, w, eps)
    x1, _ = sf.pinned_with_stars(s, f, cv, "loglogistic", m, w, eps)
    assert x1 / x0 == pytest.approx(sf.floor_ratio_loglogistic(s, f, 1.0 / (w * g), eps), rel=1e-10)


@pytest.mark.parametrize("fam", ["lognormal", "loglogistic", "pareto"])
@pytest.mark.parametrize("seed", range(7))
def test_forward_then_inverse_returns_the_star_share(fam, seed):
    # identity: the floor pinned for s gives back s through the inverse relation
    _, _, _, cv, m, w, eps, f, s = _case(seed)
    xs, _ = sf.pinned_with_stars(s, f, cv, fam, m, w, eps)
    assert sf.star_share(xs, f, cv, fam, m, w, eps) == pytest.approx(s, rel=1e-8)


@pytest.mark.parametrize("fam", ["lognormal", "loglogistic", "pareto"])
def test_no_stars_limit_is_ld1_pinning(fam):
    # known limit through the general path: s -> 0 recovers LD1's pin at the hole's take
    cv = ls.RCurve(LIFTS, UP1_DRAG)
    f, eps, m, w = 2.648e-3, 0.0625, 1.5, 0.5
    xs_ld1, e_ld1 = ls.pinned(f, cv, fam, m, w, eps)
    for s in (1e-6, 1e-8, 1e-10):
        xs, e = sf.pinned_with_stars(s, f, cv, fam, m, w, eps)
        assert abs(xs / xs_ld1 - 1.0) < 2e3 * s / f
        assert abs(e - e_ld1) < 1e3 * s / f * max(1.0, e_ld1)


@pytest.mark.parametrize("seed", range(20))
def test_floor_falls_as_stars_take_more(seed):
    # sign: more condensate needed -> the floor sits at lower t_cool / t_ff
    _, _, _, cv, m, w, eps, f, s = _case(seed)
    xs = [sf.pinned_with_stars(k * s, f, cv, "lognormal", m, w, eps)[0] for k in (0.0, 0.5, 1.0)]
    assert xs[0] > xs[1] > xs[2]
