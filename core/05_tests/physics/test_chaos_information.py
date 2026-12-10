"""Physics tests for wave H5 (03_lanes/open_system/uet_chaos_information.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
ci = importlib.import_module("core.03_lanes.open_system.uet_chaos_information")
RNG = np.random.default_rng(5005)


def test_logistic_map_exponent_is_ln2():
    """Known exact case: the logistic map at r = 4 makes ln 2 nats (one bit) per step."""
    assert ci.logistic_lyapunov() == pytest.approx(math.log(2.0), abs=5e-3)


@pytest.fixture(scope="module")
def lorenz():
    return ci.lorenz_spectrum()


def test_lorenz_exponents_sum_to_contraction(lorenz):
    """Identity: the exponents add up to the phase-space contraction -(sigma + 1 + beta) = -13.667."""
    assert lorenz.sum() == pytest.approx(-(10.0 + 1.0 + 8.0 / 3.0), rel=1e-3)


def test_lorenz_largest_and_zero_exponent(lorenz):
    """Known values: largest about 0.906, one exponent zero (time shift); so h_KS = 0.906 nats per unit time."""
    assert lorenz[0] == pytest.approx(0.906, abs=0.03)
    assert abs(lorenz[1]) < 0.02


@pytest.mark.parametrize("nu,eps,rho", [tuple(RNG.uniform([1e-7, 1e-5, 0.5], [1e-4, 1.0, 2000.0])) for _ in range(20)])
def test_burn_over_wipe_is_eddy_energy_over_kT(nu, eps, rho):
    """Second route: eps / (k_B T h) equals the Kolmogorov eddy energy rho eta^3 u_K^2 over k_B T."""
    T = 300.0
    s = ci.ct.kolmogorov_scales(nu, eps)
    direct = eps / ci.least_wipe_power(nu, eps, rho, T)
    assert direct == pytest.approx(rho * s["eta"] ** 3 * s["u"] ** 2 / (ci.K_B * T), rel=1e-12)
    assert ci.burn_over_wipe(nu, eps, rho, T) == pytest.approx(direct, rel=1e-12)


def test_killed_bit_doubles_the_least_cost():
    """Author's killed bit (2 k_B T ln 2 per bit) doubles the Landauer floor."""
    assert ci.least_wipe_power(1e-6, 1e-3, 1000.0, 300.0, per_nat=2.0) == pytest.approx(
        2.0 * ci.least_wipe_power(1e-6, 1e-3, 1000.0, 300.0), rel=1e-15)


def test_everyday_turbulence_burns_far_more_than_its_information_needs():
    """Report: air and water at eps = 1e-3 W/kg burn about 1e8 times the least wiping power."""
    e = ci.examples()
    assert e["air"]["burn_over_least_wipe"] == pytest.approx(9.04e7, rel=1e-2)
    assert e["water"]["burn_over_least_wipe"] == pytest.approx(4.39e7, rel=1e-2)


@pytest.fixture(scope="module")
def cascade():
    return {nu: ci.sabra_lyapunov(nu) for nu in (1e-4, 1e-5)}


def test_cascade_chaos_grows_as_viscosity_falls(cascade):
    """K41 / Ruelle: lambda grows about as 1/tau_K; a 10-fold drop in nu raises lambda 2 to 4 times (K41: 3.1)."""
    ratio = cascade[1e-5][0] / cascade[1e-4][0]
    assert 2.0 < ratio < 4.0


def test_cascade_lambda_tau_k_steady(cascade):
    """lambda tau_K stays within a factor 1.5 between the two viscosities (about 0.02)."""
    lt = [l * math.sqrt(nu / e) for nu, (l, e) in cascade.items()]
    assert max(lt) / min(lt) < 1.5
