"""Physics tests for wave VT1 (03_lanes/open_system/uet_trace_in_radiation.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import log, pi
from pathlib import Path

import numpy as np
import pytest
from scipy.special import zeta

pytestmark = pytest.mark.physics
PATH = Path(__file__).resolve().parents[2] / "03_lanes/open_system/uet_trace_in_radiation.py"
SPEC = importlib.util.spec_from_file_location("uet_trace_in_radiation", PATH)
vt = sys.modules.setdefault("uet_trace_in_radiation", importlib.util.module_from_spec(SPEC))
SPEC.loader.exec_module(vt)
RNG = np.random.default_rng(12)


def random_field(seed):
    """A smooth positive occupation, not thermal."""
    rng = np.random.default_rng(seed)
    w, s, a, c = rng.uniform(0.2, 0.9), rng.uniform(0.7, 1.4), rng.uniform(0.05, 0.4), rng.uniform(1.0, 5.0)
    return lambda x: w * vt.planck(x, s) * (1 + a * np.sin(x / c))


# vacuum route ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("row", RNG.uniform(0.1, 3.0, size=(20, 4)))
def test_energy_conserving_burn_has_no_current_so_lambda_keeps_nothing(row):
    burn, matter, radiation, hubble = row
    total, current = vt.exchange_residual(burn, matter, radiation, hubble)
    assert abs(current) < 1e-12
    # the same ledger written as dE + p dV for the two fluids
    assert total == pytest.approx(-3 * hubble * (matter + radiation) - 3 * hubble * radiation / 3, rel=1e-12)


def test_half_of_the_burn_missing_is_recorded_in_full():
    g = 2.5
    shift = vt.lambda_shift(lambda t: -0.5 * np.exp(-t), 0.0, 30.0, g)
    assert shift == pytest.approx(-0.5 * g, rel=1e-9)


def test_josset_perez_sudarsky_csl_number_is_recovered():
    # they used standard Planck 2015 values without listing them; the ones here are from memory. Published: Delta Lambda = -xi / 4.3e-31 s^-1 * 1.1e-52 m^-2
    xi = 4.3e-31
    closed = -3 * 0.0486 * (67.74e3 / vt.MPC) * xi * 7e11 / (np.sqrt(9.0e-5) * vt.C_LIGHT**2)
    numeric = vt.csl_lambda_shift(xi, 67.74, 0.0486, 0.3089, 9.0e-5, 0.6910, 7e11)
    assert numeric == pytest.approx(closed, rel=1e-6, abs=0)  # radiation-era dominance of their eq. 12
    assert numeric == pytest.approx(-1.1e-52, rel=0.05, abs=0)


# radiation route ------------------------------------------------------------------------------------------------------
def test_blackbody_integrals():
    assert vt.number(vt.planck) == pytest.approx(2 * zeta(3) / pi**2, rel=1e-10)
    assert vt.energy(vt.planck) == pytest.approx(pi**2 / 15, rel=1e-10)
    assert vt.entropy(vt.planck) == pytest.approx(4 * pi**2 / 45, rel=1e-9)
    for k in (2, 3, 4):
        assert vt.moment(k) == pytest.approx(vt.integral(lambda x: vt.planck(x) * (1 + vt.planck(x)), k), rel=1e-9)


@pytest.mark.parametrize("seed", range(20))
def test_record_is_the_entropy_still_to_be_made(seed):
    n = random_field(seed)
    t = vt.equal_energy_blackbody(n)
    missing = 4 * pi**2 / 45 * t**3 - vt.entropy(n)  # entropy of the equal-energy blackbody minus that of n
    d = vt.relative_entropy(n, lambda x: vt.planck(x, t))
    assert d > 0
    assert d == pytest.approx(missing, rel=1e-6)
    for other in (0.9 * t, 1.1 * t):  # the equal-energy reference gives the least D per unit of beta F
        free = vt.energy(n) / other - vt.entropy(n) + pi**2 / 45 * other**3
        assert vt.relative_entropy(n, lambda x: vt.planck(x, other)) == pytest.approx(free, rel=1e-7)
        assert free > d


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("a", [1.7, 5.0, 40.0])
def test_free_streaming_conserves_the_record_and_fades_the_energy(seed, a):
    # after expansion by a: n'(k) = n(a k), reference temperature 1/a; comoving volume grows as a^3
    n = random_field(seed)

    def grid(occ, ref_t, top):
        k, w = np.polynomial.legendre.leggauss(400)
        k, w = 0.5 * top * (k + 1), 0.5 * top * w
        m, b = occ(k), 1.0 / np.expm1(k / ref_t)
        d = m * np.log(m / b) - (1 + m) * (np.log1p(m) - np.log1p(b))
        return np.sum(w * k**2 * d) / pi**2, np.sum(w * k**3 * m) / pi**2
    d0, e0 = grid(n, 1.0, 40.0)
    d1, e1 = grid(lambda k: n(a * k), 1.0 / a, 40.0 / a)
    assert d1 * a**3 == pytest.approx(d0, rel=1e-11)
    assert e1 * a**3 == pytest.approx(e0 / a, rel=1e-11)


def test_mu_coefficient_is_the_published_one():
    assert vt.mu_per_release() == pytest.approx(1.401, abs=6e-4)  # Chluba 2016


def test_mu_record_and_release_converge_to_the_coefficients():
    eps = np.array([0.02, 0.01, 0.005, 0.0025])
    ratio_mu, ratio_d, r = [], [], []
    for e in eps:
        mu, s = vt.number_conserving_release(e)
        n = lambda x, m=mu, q=s: vt.bose_einstein(x, m, q)  # noqa: E731
        assert vt.number(n) == pytest.approx(vt.N_PLANCK, rel=1e-7)
        t = vt.equal_energy_blackbody(n)
        d = vt.relative_entropy(n, lambda x, q=t: vt.planck(x, q)) / vt.N_PLANCK
        ratio_mu.append(mu / e)
        ratio_d.append(d / mu**2)
        r.append(d / vt.heat_count_per_photon(e) / vt.readable_fraction_mu(e))
    for seq, limit in ((ratio_mu, vt.mu_per_release()), (ratio_d, vt.record_per_photon_mu()), (r, 1.0)):
        err = np.abs(np.array(seq) / limit - 1)
        assert err[-1] < 0.03 and np.all(np.diff(err) < 0)
        order = np.log2(err[:-1] / err[1:])  # below 1: the Bose infrared region x < mu gives mu ln mu corrections
        assert np.all(order > 0.6) and np.all(np.diff(order) > 0)
    assert vt.record_per_photon_mu() == pytest.approx(0.26773, abs=2e-5)
    assert vt.readable_fraction_mu(1e-5) / 1e-5 == pytest.approx(0.19445, abs=2e-5)
    assert vt.readable_fraction_y(1e-5) / 1e-5 == pytest.approx(0.54995, abs=2e-5)


def test_y_distortion_energy_and_record():
    y = 1e-3
    n = lambda x: vt.y_occupation(x, y)  # noqa: E731
    assert vt.energy(n) / vt.RHO_PLANCK - 1 == pytest.approx(4 * y, rel=1e-6)
    assert vt.number(n) == pytest.approx(vt.N_PLANCK, rel=1e-8)
    errs = []
    for v in (4e-3, 2e-3, 1e-3, 5e-4):
        m = lambda x, q=v: vt.y_occupation(x, q)  # noqa: E731
        t = vt.equal_energy_blackbody(m)
        d = vt.relative_entropy(m, lambda x, q=t: vt.planck(x, q)) / vt.N_PLANCK
        errs.append(abs(d / v**2 / vt.record_per_photon_y() - 1))
    assert errs[-1] < 0.02 and np.all(np.diff(errs) < 0)


def test_heat_count_is_the_entropy_of_the_fully_thermalised_release():
    err = []
    for e in (0.02, 0.01, 0.005):
        gained = 4 * pi**2 / 45 * ((1 + e) ** 0.75 - 1) / vt.N_PLANCK
        err.append(abs(gained / vt.heat_count_per_photon(e) - 1))
    assert np.allclose(np.log2(np.array(err[:-1]) / np.array(err[1:])), 1.0, atol=0.05)


# fading and late light ------------------------------------------------------------------------------------------------
def test_half_record_redshift_squares_the_visibility():
    z_th = 2e6
    z = vt.half_record_redshift(z_th)
    assert vt.visibility(z, z_th) ** 2 == pytest.approx(0.5, rel=1e-12)
    assert z / z_th == pytest.approx(0.6546, abs=2e-4)


def test_visibility_solves_the_decay_law():
    z_th, z, h = 2e6, 1.1e6, 10.0
    slope = (log(vt.visibility(z + h, z_th)) - log(vt.visibility(z - h, z_th))) / (2 * h)
    assert slope == pytest.approx(-2.5 / z * (z / z_th) ** 2.5, rel=1e-6)


@pytest.mark.parametrize("w", [1e-3, 1e-6, 1e-9])
def test_dilute_entropy_follows_the_dilution_logarithm(w):
    # for w << 1 the entropy per photon is s(w) ~ -ln w + const
    s1, s2 = vt.dilute_entropy_per_photon(w), vt.dilute_entropy_per_photon(w / 10)
    assert s2 - s1 == pytest.approx(log(10.0), rel=2e-2)
    assert vt.dilute_entropy_per_photon(1.0) == pytest.approx((4 * pi**2 / 45) / vt.N_PLANCK, rel=1e-8)


def test_dilute_fraction_is_the_relative_entropy_route():
    w, ratio = 1e-6, 2000.0
    # bath at T_0 = 1/ratio in units of T_s: D = E / T_0 - S + ln Z_0, bath terms are negligible here
    n = lambda x: w * vt.planck(x)  # noqa: E731
    d = vt.energy(n) * ratio - vt.entropy(n) + pi**2 / 45 / ratio**3
    assert d / (vt.energy(n) * ratio) == pytest.approx(vt.dilute_readable_fraction(w, ratio), rel=1e-7)
