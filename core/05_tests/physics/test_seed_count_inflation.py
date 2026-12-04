"""Physics tests for wave SC1 (core/03_lanes/observation/uet_seed_count_inflation.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics

sc = importlib.import_module("core.03_lanes.observation.uet_seed_count_inflation")
RNG = np.random.default_rng(20261204)


def _random_points(n=20):
    om = RNG.uniform(0.1, 0.6, n)
    ol = RNG.uniform(0.3, 1.2, n)
    return list(zip(om, ol))


@pytest.mark.parametrize("om,ol", _random_points())
def test_rmax_matter_lambda_closed_form(om, ol):
    """Derivation check: the turning point of 1/(aE) for matter + Lambda (step 5)."""
    num = sc.rmax_numeric(om, 0.0, ol)
    assert abs(num / sc.rmax_closed(om, ol) - 1.0) < 1e-10


@pytest.mark.parametrize("k", range(20))
def test_forward_history_counts_4pi(k):
    """Second route: rebuild the history forward from the solved scale and count the modes."""
    om = RNG.uniform(0.2, 0.4)
    orad = 10 ** RNG.uniform(-5, -3.5)
    gf = sc.g_factor(RNG.uniform(10.0, 200.0))
    x = 10 ** RNG.uniform(-20, 0)
    w = RNG.uniform(-0.2, 1.0)
    mu = RNG.uniform(0.9, 1.1)
    rm = sc.rmax_numeric(om, orad)
    v4 = sc.inflation_scale(rm, orad=orad, mu=mu, gfac=gf, x=x, w=w)
    assert abs(sc.mode_count(v4, rm, orad=orad, gfac=gf, x=x, w=w) / (4 * math.pi * mu) - 1.0) < 1e-12


@pytest.mark.parametrize("om", RNG.uniform(0.15, 0.5, 20))
def test_padmanabhan_formula_limit(om):
    """Known limit: with no g correction, instant reheating and Omega_r -> 0 at the turn, the solved
    scale satisfies Padmanabhan's rho_L = (4/27) rho_in^1.5 rho_eq^-0.5 exp(-36 pi^2) (1603.08658 eq. 59)."""
    errs = []
    for orad in (1e-7, 1e-8, 1e-9):
        rm = sc.rmax_numeric(om, orad)
        v4 = sc.inflation_scale(rm, orad=orad)
        rho_l = 3.0 * (1.0 - om - orad) * sc.H0_GEV**2 * sc.M_P**2
        errs.append(abs(sc.padmanabhan_rho_lambda(v4, om, orad) / rho_l - 1.0))
    assert errs[2] < 1e-7
    assert errs[0] > errs[1] > errs[2]          # the gap closes with Omega_r


@pytest.mark.parametrize("x", 10 ** RNG.uniform(-30, 0, 20))
def test_radiation_like_reheating_is_instant(x):
    """Identity: reheating with w = 1/3 is radiation, so x drops out."""
    rm = sc.rmax_numeric(sc.OMEGA_M, sc.OMEGA_R)
    assert abs(sc.inflation_scale(rm, x=x, w=1 / 3) / sc.inflation_scale(rm) - 1.0) < 1e-12


@pytest.mark.parametrize("w,slope", [(0.0, -1 / 12), (1.0, 1 / 12), (-1 / 6, -0.15)])
def test_reheating_slope(w, slope):
    """d ln V^1/4 / d ln x = 1/4 - 1/(3(1+w)): matter-like reheating raises the scale, kination lowers it."""
    rm = sc.rmax_numeric(sc.OMEGA_M, sc.OMEGA_R)
    a, b = sc.inflation_scale(rm, x=1e-10, w=w), sc.inflation_scale(rm, x=1e-4, w=w)
    s = math.log(b / a) / math.log(1e6)
    assert abs(s - (0.25 - 1.0 / (3.0 * (1.0 + w)))) < 1e-12
    assert abs(s - slope) < 1e-12


def test_grid_maximum_converges():
    """Convergence of the grid maximum to the Brent maximum (order >= 2 with the parabola)."""
    ref = sc.rmax_numeric(sc.OMEGA_M, sc.OMEGA_R)
    errs = [abs(sc.rmax_grid(sc.OMEGA_M, sc.OMEGA_R, n) - ref) for n in (101, 201, 401)]
    orders = [math.log2(errs[i] / errs[i + 1]) for i in range(2)]
    assert min(orders) > 1.9
    assert errs[-1] < 1e-8


def test_reproduces_padmanabhan_number():
    """External check: his setting (instant reheating, no g) gives 1.16e15 GeV with his parameters;
    ours with Planck 2018 values must be within 5%."""
    v4 = sc.inflation_scale(sc.rmax_numeric(sc.OMEGA_M, sc.OMEGA_R))
    assert abs(v4 / 1.16e15 - 1.0) < 0.05


def test_g_correction_raises_scale():
    """More degrees of freedom at reheating than today make a_rh smaller, so the scale must rise."""
    rm = sc.rmax_numeric(sc.OMEGA_M, sc.OMEGA_R)
    gf = sc.g_factor()
    assert gf < 1.0
    assert abs(sc.inflation_scale(rm, gfac=gf) * gf / sc.inflation_scale(rm) - 1.0) < 1e-12


def test_r_scales_as_fourth_power():
    v = np.array([1e14, 1e15, 1e16])
    r = np.array([sc.tensor_ratio(x) for x in v])
    assert np.allclose(r[1:] / r[:-1], 1e4, rtol=1e-12)


def test_bound_reheating_ratio_hits_the_bound():
    """x_at_bound inverts the reheating law: at that x the predicted r equals the bound."""
    x = sc.x_at_bound(0.0)
    rm = sc.rmax_numeric(sc.OMEGA_M, sc.OMEGA_R)
    v = sc.inflation_scale(rm, gfac=sc.g_factor(), x=x, w=0.0)
    assert abs(sc.tensor_ratio(v) / sc.R_BOUND - 1.0) < 1e-10


def test_psi_lcdm_limit_through_general_path():
    """A vanishing psi must give back the matter + Lambda turning point through the C1 integrator."""
    bg, _ = sc.frw.calibrated(2.0, 0.0, 1e-4, omega_m0=0.30, steps=1200)
    assert abs(sc.rmax_psi(bg, 1e-4) / sc.rmax_closed(0.30, 0.70) - 1.0) < 1e-7


def test_psi_best_point_and_step_convergence():
    """T040 best point: R_max ratio near 0.98, converged in the integrator step."""
    psi_i, m_h, xi = sc.cf1.BEST
    bg, _ = sc.frw.calibrated(m_h, xi, psi_i, omega_m0=0.30, steps=1200)
    ref = sc.rmax_closed(0.30, 0.70)
    vals = [sc.rmax_psi(bg, psi_i, steps_past=s) / ref for s in (600, 1200, 2400)]
    assert abs(vals[2] - vals[1]) < abs(vals[1] - vals[0]) + 1e-12
    assert abs(vals[2] - vals[1]) < 1e-6
    assert 0.97 < vals[2] < 0.99


def test_thawing_psi_lowers_rmax():
    """A thawing psi (w0 above -1) makes today's acceleration weaker than Lambda with the same Omega_m,
    so the comoving Hubble radius peaks lower: ratio below 1 and falling as w0 rises."""
    out = []
    for psi_i in (0.4, 0.8, 1.0):
        bg, h = sc.frw.calibrated(3.0, 0.0, psi_i, omega_m0=0.30, steps=1200)
        w0, _ = sc.frw.cpl_fit(h)
        out.append((w0, sc.rmax_psi(bg, psi_i) / sc.rmax_closed(0.30, 0.70)))
    out.sort()
    assert all(r < 1.0 for _, r in out)
    assert out[0][1] > out[1][1] > out[2][1]
