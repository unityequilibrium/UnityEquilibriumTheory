"""Physics tests for wave CM1 (03_lanes/observation/uet_cosmin_2017.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
cm = importlib.import_module("core.03_lanes.observation.uet_cosmin_2017")
RNG = np.random.default_rng(85)
PTS = [(10 ** RNG.uniform(-126, -118), 10 ** RNG.uniform(-116, -110), 10 ** RNG.uniform(1, 5)) for _ in range(20)]


def test_closed_form_constants_from_symbolic_derivation():
    """h(a_L)/h(a_QG) with radiation at a_QG and rho_m = 2 rho_L at a_L gives k1; eq. (4) prefactor is k1^-6."""
    e, rl, req = sp.symbols("E rho_L rho_eq", positive=True)
    rho_qg = 3 * e ** 4 / (8 * sp.pi)
    a_qg = (req / rho_qg) ** sp.Rational(1, 4)        # a_eq = 1
    a_l = (req / (2 * rl)) ** sp.Rational(1, 3)
    h_qg = 1 / (a_qg * e ** 2)
    h_l = 1 / (a_l * sp.sqrt(8 * sp.pi * rl))
    k1 = sp.simplify(e / ((h_l / h_qg) * (rl ** 2 * req) ** sp.Rational(1, 12)))
    assert float(k1) == pytest.approx(cm.K1, rel=1e-14)
    assert float(k1) ** -6 == pytest.approx(cm.PREF, rel=1e-13)


@pytest.mark.parametrize("rl,req,nu", PTS)
def test_lambda_and_information_are_inverse(rl, req, nu):
    """Identity: eq. (4) inverts eq. (3) at random points."""
    ic = cm.ic_closed(rl, req, nu)
    assert cm.rho_lambda(nu, req, ic) == pytest.approx(rl, rel=1e-9)
    assert cm.nu_from_lambda(rl, req, ic) == pytest.approx(nu, rel=1e-10)


@pytest.mark.parametrize("rl,req,nu", PTS[:8])
def test_closed_form_against_full_expansion_history(rl, req, nu):
    """Second route: direct maximum of h(a) for radiation + matter + Lambda; the abrupt-transition closed form holds
    when the scales are well separated."""
    assert cm.ic_numeric(rl, req, nu) == pytest.approx(cm.ic_closed(rl, req, nu), rel=2e-4)


def test_paper_value_of_nu_reproduced():
    """Published check: their inputs (1.14e-123, 2.41e-113) give nu = (6.2 +- 0.3) e3."""
    assert cm.nu_from_lambda(1.14e-123, 2.41e-113) == pytest.approx(6.2e3, abs=0.3e3)


def test_amplitude_prefactor_radiation():
    assert cm.amp_prefactor(1 / 3) == pytest.approx(0.19, abs=0.005)


def test_planck_numbers_and_needed_c1():
    r = cm.report()
    assert r["rho_lambda"] == pytest.approx(1.14e-123, rel=0.02)
    assert r["ic_numeric"] == pytest.approx(4 * math.pi, rel=1e-5)
    assert r["c1_needed"] == pytest.approx(1.51, rel=0.01)
    assert r["rhoL_ratio_c1_1"] == pytest.approx(r["c1_needed"] ** 6, rel=1e-10)


def test_scale_invariant_spectrum_is_far_from_measured_tilt():
    for mean, sig in cm.NS_DATA.values():
        assert (1 - mean) / sig > 7
