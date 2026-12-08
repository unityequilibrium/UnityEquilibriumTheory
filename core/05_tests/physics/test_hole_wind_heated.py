"""Physics tests for wave WH1: proton heat of the dissipated magnetic wind (topic 0.2)."""

import importlib
import random
from math import exp, log, pi, sqrt

import pytest

pytestmark = pytest.mark.physics

wh = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_heated")
wc, cp, wm = wh.wc, wh.cp, wh.wm

S200 = 200.0 * wc.KM
RH = wc.r_influence(wc.m_sigma(S200), S200)
W = wh.make_wind()
SOL = wh.integrate(W, RH)
RNG = random.Random(20261205)
RADII = sorted(exp(RNG.uniform(log(W.r0 * 1.01), log(RH))) for _ in range(20))


def _y(r):
    return list(SOL.sol(log(r)))


@pytest.mark.parametrize("r", RADII)
def test_bernoulli_constant_conserved(r):
    """Kinetic + enthalpy + Poynting + radiated stays at its launch value (energy conservation)."""
    e0 = wh.energy_per_mass(_y(W.r0))
    assert wh.energy_per_mass(_y(r)) == pytest.approx(e0, rel=1e-6)


@pytest.mark.parametrize("r", RADII)
def test_joule_heating_from_physical_field(r):
    """Independent route: Q = B^2 / (4 pi t_k) with B = Phi/(v r), rho = Mdot/(4 pi r^2 v), t_k = r theta / v_A."""
    v, s, ue, up, er = _y(r)
    phi = sqrt(s * W.mdot)
    b = phi / (v * r)
    rho = W.mdot / (4 * pi * r**2 * v)
    va = b / sqrt(4 * pi * rho)
    q = b**2 / (4 * pi * (r * W.theta / va))
    qm_code = (s / v) * sqrt(s / v) / (W.theta * r * v)
    assert q / (rho * v) == pytest.approx(qm_code, rel=1e-10)
    # half of the Poynting flux lost to the sink is heat
    ds = wh.terms(r, [v, s, ue, up, er], W)[1]
    assert qm_code == pytest.approx(-0.5 * ds / v, rel=1e-10)


@pytest.mark.parametrize("seed", range(20))
def test_sink_matches_wd1_law_at_fixed_speed(seed):
    """d sigma/d ln r = -2 sigma^1.5 / theta at fixed v, the WD1 kink law."""
    r = random.Random(seed)
    v, sig, rad = r.uniform(1e9, 5e9), r.uniform(1e-3, 0.99), exp(r.uniform(log(W.r0), log(RH)))
    y = [v, sig * v**3, 1e15, 1e15, 0.0]
    ds = wh.terms(rad, y, W)[1]
    assert rad * ds / v**3 == pytest.approx(-2 * sig**1.5 / W.theta, rel=1e-10)


def test_no_dissipation_limit_keeps_michel_wind():
    """theta -> infinity, no coupling, no Compton heating (T_X = 0): the cold wind coasts unchanged.

    The 1e4 K launch heat (~1e-6 of the energy) is amplified by 1/(1 - sigma0) = 100 near the fast point, so the
    speed may move at the 1e-4 level."""
    w = wh.make_wind(sigma0=0.99, theta=1e15, coupling=False, t_x=0.0)
    st = wh.state_at(w, RH)
    assert st["v_over_v0"] == pytest.approx(1.0, abs=1e-4)
    assert st["sigma_w"] == pytest.approx(0.99, rel=3e-4)
    assert abs(st["radiated_share"]) < 1e-6


def test_converges_as_start_approaches_fast_point():
    vals = [wh.state_at(wh.make_wind(sigma0=s0), RH)["v_over_c"] for s0 in (0.99, 0.999, 0.9999, 0.99999)]
    d = [abs(vals[i + 1] - vals[i]) for i in range(3)]
    assert d[1] < d[0] / 5 and d[2] < d[1] / 5


@pytest.mark.parametrize("r", RADII)
def test_flow_stays_super_fast(r):
    v, s, ue, up, _ = _y(r)
    assert v**2 > (10.0 / 9.0) * (ue + up) + s / v


def test_coupling_is_what_burns():
    no = wh.state_at(wh.make_wind(coupling=False), RH)
    yes = wh.state_at(W, RH, SOL)
    assert no["radiated_share"] < 0.06 < 0.18 < yes["radiated_share"]


def test_burn_radius_reduces_to_wc2_at_launch_speed():
    assert wh.burn_radius_v(S200, W.v0, W.v0) == pytest.approx(cp.burn_radius(S200), rel=1e-6)


def test_burn_radius_reduces_to_wc2_fgq_density():
    v_in = 0.15 * wc.C
    assert wh.burn_radius_v(S200, v_in, v_in) == pytest.approx(cp.burn_radius(S200, eta=0.15), rel=1e-6)


def test_faster_wind_burns_less_far():
    r1 = wh.burn_radius_v(S200, 0.12 * wc.C, W.v0)
    r2 = wh.burn_radius_v(S200, 0.15 * wc.C, W.v0)
    assert r2 < r1 < wh.burn_radius_v(S200, W.v0, W.v0)


def test_report_numbers():
    n = wh.report()
    assert n.v_over_c_at_r_h == pytest.approx(0.1525, rel=2e-3)
    assert n.radiated_share == pytest.approx(0.213, rel=1e-2)
    assert n.kinetic_share_at_r_h == pytest.approx(0.776, rel=1e-2)
    assert n.proton_heat_share_at_r_h == pytest.approx(0.0010, rel=2e-2)
    assert n.peak_proton_heat_share == pytest.approx(0.0106, rel=2e-2)
    assert n.sigma_w_at_r_h == pytest.approx(0.0065, rel=1e-2)
    assert n.heated_share_at_shock == pytest.approx(0.885, rel=1e-2)
    assert n.beta_after_shock == pytest.approx(14.2, rel=1e-2)
    assert n.burn_radius_pc_v0 == pytest.approx(73.0, rel=1e-2)
    assert n.burn_radius_pc_heated == pytest.approx(54.6, rel=1e-2)
    assert n.burn_radius_pc_heated_fgq_density == pytest.approx(44.7, rel=1e-2)
    assert wm.post_shock(n.sigma_w_at_r_h)[3] == pytest.approx(n.heated_share_at_shock, rel=1e-12)
