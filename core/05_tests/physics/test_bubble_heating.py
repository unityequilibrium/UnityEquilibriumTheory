"""Physics tests for wave EH1 (03_lanes/persistence/uet_bubble_heating.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import log
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


eh = load("persistence/uet_bubble_heating.py")
RNG = np.random.default_rng(84)
POINTS = [tuple(p) for p in RNG.uniform([0.01, 0.3, 0.4, 0.1], [0.5, 30.0, 1.0, 0.4], size=(20, 4))]


@pytest.mark.parametrize("x0,x,beta,a", POINTS)
def test_released_fraction_is_integral_of_shell_heating(x0, x, beta, a):
    """Derivation check: the closed form 1 - (p/p0)^a equals the integral of the per-shell heating."""
    lo, hi = sorted((x0, x0 + x))
    num = quad(eh.heating_shell, lo, hi, args=(lo, beta, a), epsabs=0, epsrel=1e-12, limit=200)[0]
    assert abs(num - eh.released_inside(hi, lo, beta, a)) < 1e-10


@pytest.mark.parametrize("gamma", [4.0 / 3.0, 1.4, 5.0 / 3.0])
def test_adiabatic_bubble_enthalpy_goes_as_p_to_a(gamma):
    """Identity: p V^gamma fixed gives enthalpy ~ p^((gamma-1)/gamma); flux drop equals heat given."""
    a = (gamma - 1.0) / gamma
    for ratio in (0.9, 0.3, 0.01):
        assert abs(eh.bubble_enthalpy(ratio, 1.0, gamma) - ratio**a) < 1e-12


@pytest.mark.parametrize("beta", [0.5, 2.0 / 3.0, 0.8])
def test_outer_slope_through_general_path(beta):
    """Known limit: outside the core the heating / cooling ratio goes as x^(6 beta - 3 a beta - 3)."""
    x1, x2 = 1e4, 2e4
    s = log(eh.balance_ratio(x2, 0.1, 10.0, beta) / eh.balance_ratio(x1, 0.1, 10.0, beta)) / log(x2 / x1)
    assert abs(s - eh.outer_slope(beta)) < 1e-6


@pytest.mark.parametrize("beta", [0.5, 2.0 / 3.0, 0.8])
def test_inner_ratio_goes_as_one_over_x(beta):
    """Known limit: deep inside the core heating per shell ~ x, cooling ~ x^2, so the ratio ~ 1/x."""
    x0 = 1e-7
    s = log(eh.balance_ratio(2e-5, x0, 10.0, beta) / eh.balance_ratio(1e-5, x0, 10.0, beta)) / log(2.0)
    assert abs(s + 1.0) < 1e-6


def test_global_balance_holds_by_construction_and_profile_shape():
    """Normalisation: heating equals cooling over [x0, x_out]; beta = 2/3 dips below 1 near x = sqrt 2."""
    beta, x0, xo = 2.0 / 3.0, 0.1, 10.0
    total_h = quad(lambda x: eh.balance_ratio(x, x0, xo, beta) * eh.cooling_shell(x, beta), x0, xo, limit=200)[0]
    total_c = quad(eh.cooling_shell, x0, xo, args=(beta,), limit=200)[0]
    assert abs(total_h / total_c - 1.0) < 1e-8
    xm, rm = eh.ratio_minimum(x0, xo, beta)
    assert abs(xm - 2**0.5) < 1e-5 and 0.8 < rm < 0.82
