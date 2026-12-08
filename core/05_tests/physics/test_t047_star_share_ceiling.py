"""Physics tests for the T047 estimator (03_lanes/persistence/t047_star_share_ceiling.py); no data are read."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import t047_star_share_ceiling as t47  # noqa: E402
import uet_star_split as ss  # noqa: E402

pytestmark = pytest.mark.physics
RNG = np.random.default_rng(471209)
CASES = [(10 ** RNG.uniform(0, 2.5), RNG.uniform(0.05, 0.6), RNG.uniform(1.5, 3.0), RNG.uniform(-1, 2),
          RNG.uniform(0.05, 0.4)) for _ in range(20)]


@pytest.mark.parametrize("mout,rel_err,logcool,logsfr,sig_sfr", CASES)
def test_margin_is_the_sf1_ceiling_written_per_cluster(mout, rel_err, logcool, logsfr, sig_sfr):
    """d < 0 exactly when s = SFR/Mdot_cool < eps - f, the SF1 ceiling (uet_star_split route)."""
    cool = 10.0 ** logcool
    r = t47.per_cluster((mout, rel_err * mout), (logcool, 0.1), (logsfr, sig_sfr))
    s, eps = 10.0 ** logsfr / cool, mout / cool
    ceiling = eps - ss.condensing_share(0.0, t47.F_HOLE)
    if ceiling > 0:
        assert r["d"] == pytest.approx(math.log10(s / ceiling), rel=1e-10, abs=1e-12)
    assert (r["d"] < 0) == (s < ceiling)
    assert r["eps"] == pytest.approx(eps, rel=1e-12)


@pytest.mark.parametrize("mout,rel_err,logcool,logsfr,sig_sfr", CASES)
def test_log_error_matches_a_numerical_derivative(mout, rel_err, logcool, logsfr, sig_sfr):
    """sigma_logout = err / (M ln 10) is the first-order propagation of the table error into log10."""
    err, h = rel_err * mout, 1e-6 * mout
    deriv = (math.log10(mout + h) - math.log10(mout - h)) / (2 * h)
    r = t47.per_cluster((mout, err), (logcool, 0.1), (logsfr, sig_sfr))
    assert r["sigma"] == pytest.approx(math.hypot(sig_sfr, deriv * err), rel=1e-8)


@pytest.mark.parametrize("k", range(20))
def test_scaling_all_rates_leaves_the_margin_unchanged(k):
    """Rates in any common unit (or a common distance error) cancel: d and sigma are scale-free."""
    mout, logcool, logsfr = 10 ** RNG.uniform(0, 2.5), RNG.uniform(1.5, 3), RNG.uniform(-1, 2)
    a = 10 ** RNG.uniform(-2, 2)
    r1 = t47.per_cluster((mout, 0.3 * mout), (logcool, 0.1), (logsfr, 0.2))
    r2 = t47.per_cluster((a * mout, 0.3 * a * mout), (logcool + math.log10(a), 0.1), (logsfr + math.log10(a), 0.2))
    assert r2["d"] == pytest.approx(r1["d"], rel=1e-10, abs=1e-10)
    assert r2["sigma"] == pytest.approx(r1["sigma"], rel=1e-12)


def test_no_room_left_counts_as_over():
    """If the hole's take exceeds the lifted gas there is no room for stars: d = +inf."""
    r = t47.per_cluster((1.0, 0.1), (math.log10(2.0 / t47.F_HOLE), 0.1), (-3.0, 0.1))
    assert math.isinf(r["d"]) and r["over"]
