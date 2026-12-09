"""Physics tests for wave SD1 (03_lanes/open_system/uet_sun_sigma_i_d.py)."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANE = Path(__file__).resolve().parents[2] / "03_lanes/open_system"


def load(name):
    spec = importlib.util.spec_from_file_location(name, LANE / f"{name}.py")
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


sd = load("uet_sun_sigma_i_d")
RNG = np.random.default_rng(29)
# (lum W, t_s K, x = t0/t_s, t s, ds_sys J/K)
POINTS = [tuple(p) for p in RNG.uniform([1e20, 2e3, 1e-4, 1.0, -1e10], [1e28, 4e4, 0.7, 1e9, 1e10], size=(20, 5))]


@pytest.mark.parametrize("lum,t_s,x,t,ds", POINTS)
def test_sigma_is_i_plus_d(lum, t_s, x, t, ds):
    """Esposito identity: Sigma = I + D, with Sigma = Delta S_sys + Q / T0."""
    r = sd.ledger(lum, t_s, x * t_s, t, ds)
    assert r["sigma"] == pytest.approx(r["I"] + r["D"], rel=1e-10, abs=1e-6 * abs(r["sigma"]))
    assert r["sigma"] == pytest.approx(ds + lum * t / (x * t_s), rel=1e-10)


@pytest.mark.parametrize("lum,t_s,x,t,ds", POINTS)
def test_coarse_d_against_petela_exergy(lum, t_s, x, t, ds):
    """Second route: Petela exergy / T0 = D_c + (1/3) L t T0^3 / T_s^4 (independent textbook formula)."""
    t0 = x * t_s
    d_c = sd.ledger(lum, t_s, t0, t)["D"]
    ex_over_t0 = lum * t * sd.petela_exergy_fraction(t0, t_s) / t0
    assert ex_over_t0 == pytest.approx(d_c + lum * t * t0 ** 3 / (3.0 * t_s ** 4), rel=1e-10)


@pytest.mark.parametrize("x", np.linspace(0.0, 1.0, 21)[1:])
def test_exergy_nonnegative_and_coarse_d_sign(x):
    """Petela exergy = (x-1)^2 (x^2+2x+3)/3 >= 0 and vanishes at x = 1; coarse D >= 0 only for T0 <= 3 T_s / 4."""
    f = sd.petela_exergy_fraction(x, 1.0)
    assert f == pytest.approx((x - 1) ** 2 * (x * x + 2 * x + 3) / 3.0, rel=1e-10, abs=1e-15)
    assert f >= -1e-15
    d_c = sd.ledger(1.0, 1.0, x, 1.0)["D"]
    assert (d_c >= -1e-12) == (x <= 0.75 + 1e-12)


@pytest.mark.parametrize("t_s", [1000.0, 3000.0, 5772.0, 1e4, 3e4])
def test_light_entropy_from_planck_spectrum(t_s):
    """Second route: integrating the photon entropy per mode over the Planck spectrum gives (4/3) sigma_SB T^3."""
    flux = sd.planck_entropy_flux_numeric(t_s, 4000)
    assert flux == pytest.approx(4.0 / 3.0 * sd.SIGMA_SB * t_s ** 3, rel=1e-8)
    area = sd.L_SUN / (sd.SIGMA_SB * t_s ** 4)
    assert flux * area == pytest.approx(sd.light_entropy_rate(sd.L_SUN, t_s), rel=1e-8)


def test_planck_integral_converges():
    """Composite Simpson rule: error falls at order about 3 on three grids (not 4: the integrand u^2 s(u) has a
    u^3 ln u term at u -> 0, which limits Simpson to third order)."""
    exact = 4.0 / 3.0 * sd.SIGMA_SB * sd.T_SUN ** 3
    errs = [abs(sd.planck_entropy_flux_numeric(sd.T_SUN, n) / exact - 1.0) for n in (25, 50, 100)]
    assert errs[0] > errs[1] > errs[2]
    assert math.log2(errs[0] / errs[1]) > 2.5 and math.log2(errs[1] / errs[2]) > 2.5


@pytest.mark.parametrize("n,v,mass,temp", [tuple(p) for p in RNG.uniform([1e20, 1e-3, 1e-30, 10.0],
                                                                         [1e30, 1e3, 1e-26, 1e7], size=(20, 4))])
def test_sackur_tetrode_extensive_and_heat_capacity(n, v, mass, temp):
    """S(2N, 2V) = 2 S(N, V); T dS/dT = (3/2) N k (monatomic ideal gas, numerical derivative)."""
    s = sd.sackur_tetrode(n, v, mass, temp)
    assert sd.sackur_tetrode(2 * n, 2 * v, mass, temp) == pytest.approx(2 * s, rel=1e-10)
    h = 1e-4 * temp
    ds = (sd.sackur_tetrode(n, v, mass, temp + h) - sd.sackur_tetrode(n, v, mass, temp - h)) / (2 * h)
    assert temp * ds == pytest.approx(1.5 * n * sd.K_B, rel=1e-6)


@pytest.mark.parametrize("temp", [1e6, 3e6, 1e7, 1.5e7])
def test_araki_lieb_cap_meets_sigma_at_tx(temp):
    """At t_x the ledger's Sigma equals 2 S_sun; before it the cap exceeds Sigma, after it falls below."""
    s = sd.sun_entropy(temp)
    tx = sd.fine_bound_time(s, sd.L_SUN, sd.T_CMB)
    sig = lambda t: sd.ledger(sd.L_SUN, sd.T_SUN, sd.T_CMB, t)["sigma"]
    assert sig(tx) == pytest.approx(2 * s, rel=1e-12)
    assert sig(0.5 * tx) < 2 * s < sig(2 * tx)
