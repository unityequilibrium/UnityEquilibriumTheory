"""Physics tests for wave TH1: hole-mass threshold with a partly burned shocked wind (topic 0.2)."""

import importlib
import random
from math import exp, log, sqrt

import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

th = importlib.import_module("core.03_lanes.persistence.uet_hole_threshold")
wc = th.wc
S200 = 200.0 * wc.KM


@pytest.mark.parametrize("seed", range(20))
def test_eddington_push_equals_weight_times_mass_ratio(seed):
    """L_Edd(m M_sigma)/c = m * 4 f_g sigma^4 / G: the identity behind King's threshold."""
    r = random.Random(seed)
    sigma, m = r.uniform(50, 400) * wc.KM, r.uniform(1e-3, 10)
    assert wc.luminosity(m * wc.m_sigma(sigma)) / wc.C == pytest.approx(m * th.weight(sigma), rel=1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_burned_wind_reduces_to_king(seed):
    """b = 1 through the general shell equations: R^2 = R0^2 + 2 R0 v0 t + 2 sigma^2 (m - 1) t^2 (King 2010 eq. 26)."""
    r = random.Random(100 + seed)
    m, v0 = r.uniform(0.5, 3.0), r.uniform(300, 1500) * wc.KM
    a = 2.0 * wc.F_G * S200**2 / wc.G
    t_end = r.uniform(0.2, 1.0) * th.R0 * 50 / v0
    sol = solve_ivp(th.shell_rhs, (0, t_end), [th.R0, a * th.R0 * v0, 0.0], args=(m, S200, lambda x: 1.0),
                    method="LSODA", rtol=1e-12, atol=1e-30, dense_output=True)
    for f in (0.3, 0.7, 1.0):
        t = f * t_end
        exact = sqrt(th.R0**2 + 2 * th.R0 * v0 * t + 2 * S200**2 * (m - 1) * t**2)
        assert sol.sol(t)[0] == pytest.approx(exact, rel=1e-7)


def test_burned_threshold_is_king_closed_form():
    """Known limit: with everything burned, the numerical threshold equals 1 + R_out^2/(2 sigma^2 t_S^2)."""
    m = th.threshold(S200, th.const_factory(1.0), xtol=1e-5)
    assert m == pytest.approx(th.king_threshold_closed(S200), rel=1e-4)


@pytest.mark.parametrize("m", [0.003, 0.03, 0.3, 1.0, 3.0])
def test_kept_wind_approaches_coasting_speed(m):
    """b = 0: the shell speed tends to the root of v^3 + 2 sigma^2 v = eta G L/(6 f_g sigma^2)."""
    a = 2.0 * wc.F_G * S200**2 / wc.G
    v_c = th.coasting_speed(m, S200)
    t_end = 2e3 * th.R0 / v_c
    sol = solve_ivp(th.shell_rhs, (0, t_end), [th.R0, a * th.R0 * v_c * 0.5, 0.0], args=(m, S200, lambda x: 0.0),
                    method="LSODA", rtol=1e-10, atol=1e-30)
    r, p, _ = sol.y[:, -1]
    assert p / (a * r) == pytest.approx(v_c, rel=2e-2)


def test_salpeter_time_from_growth_equation():
    """Independent route: integrate dM/dt = (1 - eta) L_Edd/(eta c^2) for one e-fold."""
    sol = solve_ivp(lambda t, y: [(1 - wc.ETA) * wc.luminosity(y[0]) / (wc.ETA * wc.C**2)],
                    (0, 3 * th.salpeter_time()), [1.0], rtol=1e-11, atol=1e-14,
                    events=lambda t, y: y[0] - exp(1.0))
    assert sol.t_events[0][0] == pytest.approx(th.salpeter_time(), rel=1e-7)


@pytest.mark.parametrize("k", [1e-3, 1e-2, 1.0])
def test_lift_time_matches_resting_heat(k):
    """Resting at R0 the bubble heat grows as k eta L/2; the shell lifts when b L/c + 2E/R0 = W."""
    m = 0.3
    t = th.lift_time(m, S200, lambda r: 1 - k, 0.0)
    w = th.weight(S200)
    e = k * wc.ETA * w * m * wc.C / 2.0 * t
    assert (1 - k) * w * m + 2 * e / th.R0 == pytest.approx(w, rel=1e-12)


def test_more_kept_heat_lowers_threshold():
    """Ordering: kept everywhere < 1% kept < burned everywhere (King)."""
    m0 = th.threshold(S200, th.const_factory(0.0), xtol=1e-2)
    m1 = th.threshold(S200, th.const_factory(0.99), xtol=1e-2)
    m2 = th.threshold(S200, th.const_factory(1.0), xtol=1e-2)
    assert m0 < m1 < m2
    assert m2 > 1.0 > 0.1 > m0
