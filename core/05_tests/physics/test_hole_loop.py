"""Physics checks for wave HL1 (the hole-cluster loop in the one store law)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_hole_feeding as hf  # noqa: E402
import uet_hole_loop as hl  # noqa: E402

pytestmark = pytest.mark.physics


def _params(seed):
    rng = np.random.default_rng(1500 + seed)
    return (float(10 ** rng.uniform(-3, -1.3)), float(rng.uniform(1.5, 12)), float(rng.uniform(0.5, 3)),
            float(rng.uniform(0.05, 0.5)), float(rng.uniform(0.05, 1.0)), int(rng.integers(1, 7)))


@pytest.mark.parametrize("seed", range(20))
def test_steady_state_is_the_t045_balance_with_the_pinned_share(seed):
    f, n, t_e, t_c, tau, k = _params(seed)
    y0 = [0.0, 1.0] + [1.0] * k  # P = L_s, cold store full, delay stages carry P
    assert np.allclose(hl.rhs(0, y0, f, n, t_e, t_c, tau, k), 0.0, atol=1e-12)
    assert hl.share(hl.pinned_ratio(f, n), 1.0, n) == pytest.approx(f, rel=1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_characteristic_roots_match_the_jacobian(seed):
    # second route: finite-difference Jacobian of the nonlinear loop at its steady state
    f, n, t_e, t_c, tau, k = _params(seed)
    y0 = np.array([0.0, 1.0] + [1.0] * k)
    h = 1e-7
    J = np.column_stack([(np.array(hl.rhs(0, y0 + h * e, f, n, t_e, t_c, tau, k)) -
                          np.array(hl.rhs(0, y0 - h * e, f, n, t_e, t_c, tau, k))) / (2 * h) for e in np.eye(len(y0))])
    ev = np.linalg.eigvals(J)
    re, im = hl.growth(hl.loop_gain(f, n), t_e, t_c, tau, k)
    assert ev.real.max() == pytest.approx(re, rel=1e-5, abs=1e-6)


@pytest.mark.parametrize("seed", range(20))
def test_eigenvalues_are_roots_of_the_characteristic_polynomial(seed):
    f, n, t_e, t_c, tau, k = _params(seed)
    G = hl.loop_gain(f, n)
    poly = hl.char_poly(G, t_e, t_c, tau, k)
    for s in np.linalg.eigvals(hl.linear_matrix(G, t_e, t_c, tau, k)):
        scale = sum(abs(c) * abs(s) ** i for i, c in enumerate(poly))
        assert abs(np.polynomial.polynomial.polyval(s, poly)) < 1e-9 * scale


def test_pure_delay_limit_converges():
    # t_c -> 0 and many chain stages: x' = a x - b x(t - tau) (Hopf delay arccos(a/b)/sqrt(b^2-a^2))
    t_e, G = 5.0 / 3.0, 4.0
    exact, _ = hl.pure_delay_critical(0.9 / t_e, G / t_e)
    err = [abs(hl.critical_delay(G, t_e, 1e-9, k) - exact) / exact for k in (25, 50, 100)]
    assert err[2] < 0.02
    assert err[0] / err[1] == pytest.approx(2.0, rel=0.2) and err[1] / err[2] == pytest.approx(2.0, rel=0.2)


@pytest.mark.parametrize("seed", range(20))
def test_loop_holds_only_if_gain_beats_the_runaway(seed):
    # no delay, fast cold store: stable iff G > 0.9, i.e. n (1 - f) > 1
    rng = np.random.default_rng(1600 + seed)
    f, t_e = float(10 ** rng.uniform(-3, -1)), float(rng.uniform(0.5, 3))
    n_edge = 1.0 / (1.0 - f)
    assert hl.growth(hl.loop_gain(f, 0.97 * n_edge), t_e, 1e-6, 1e-6, 1)[0] > 0
    assert hl.growth(hl.loop_gain(f, 1.03 * n_edge), t_e, 1e-6, 1e-6, 1)[0] < 0


@pytest.mark.parametrize("seed", range(20))
def test_spin_store_drain_is_jl1(seed):
    rng = np.random.default_rng(1700 + seed)
    m, p = float(10 ** rng.uniform(8, 10.5)), float(10 ** rng.uniform(43, 46.5))
    store = hf.JL1_HALF * m * hf.M_SUN * hf.C**2
    t = hl.drain_time(store / 1e60, p / 1e60) / (1e9 * hf.YR)
    assert t == pytest.approx(hf.spin_half_time_gyr(m, p), rel=1e-8)
