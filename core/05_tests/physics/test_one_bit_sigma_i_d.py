"""Physics tests for wave SD2 (03_lanes/open_system/uet_one_bit_sigma_i_d.py)."""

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


ob = load("uet_one_bit_sigma_i_d")
RNG = np.random.default_rng(31)
RUNS = [tuple(p) for p in RNG.uniform([0.05, 2.0], [20.0, 12.0], size=(20, 2))]  # (tau G, Emax / kT)


@pytest.mark.parametrize("tau,emax", RUNS)
def test_second_law_and_generalised_landauer(tau, emax):
    """Sigma >= 0 for every protocol; hence W >= k T [ln 2 - h(p1_final)] (generalised Landauer bound)."""
    r = ob.erase(tau, emax)
    assert r["Sigma"] >= -1e-10
    assert r["W"] >= math.log(2.0) - ob.h(r["p1"]) - 1e-10


@pytest.mark.parametrize("emax", [3.0, 6.0, 10.0])
def test_quasistatic_limit_through_general_path(emax):
    """tau -> infinity in the finite-time code: W -> W_qs (closed form), p1 -> Boltzmann, Sigma -> 0 as B / tau."""
    rs = [ob.erase(tau, emax) for tau in (100.0, 400.0, 1600.0)]
    wq = ob.quasistatic_work(emax)
    errs = [r["W"] - wq for r in rs]
    assert all(e > 0 for e in errs)
    assert errs[0] / errs[1] == pytest.approx(4.0, rel=0.05) and errs[1] / errs[2] == pytest.approx(4.0, rel=0.02)
    assert rs[-1]["p1"] == pytest.approx(1.0 / (1.0 + math.exp(emax)), rel=0.05)
    assert rs[-1]["Sigma"] < 2e-3


@pytest.mark.parametrize("emax", [2.0, 5.0, 10.0, 15.0, 30.0])
def test_quasistatic_work_is_free_energy_change_minus_quench(emax):
    """Second route: W_qs = Delta F of the ramp, k T ln(Z0 / Z1), minus the quench term p1 Emax; Sigma_qs = 0."""
    z0, z1 = 2.0, 1.0 + math.exp(-emax)
    p1 = math.exp(-emax) / z1
    assert ob.quasistatic_work(emax) == pytest.approx(math.log(z0 / z1) - p1 * emax, rel=1e-12)
    assert ob.h(p1) - math.log(2.0) + ob.quasistatic_work(emax) == pytest.approx(0.0, abs=1e-12)


def test_rk4_simpson_converges_fourth_order():
    """With the stability floor inactive, the work error falls about 16 times per halving of the step."""
    ref = ob.erase(3.0, 4.0, n=20000)["W"]
    errs = [abs(ob.erase(3.0, 4.0, n=n)["W"] - ref) for n in (100, 200, 400)]
    assert math.log2(errs[0] / errs[1]) > 3.5 and math.log2(errs[1] / errs[2]) > 3.5


@pytest.mark.parametrize("eps", list(RNG.uniform(0.0, 0.5, size=20)))
def test_record_information_and_cycle_production(eps):
    """I = ln 2 - h(eps) equals the mutual information from the joint table; quasistatic cycle Sigma = h(eps)."""
    joint = np.array([[0.5 * (1 - eps), 0.5 * eps], [0.5 * eps, 0.5 * (1 - eps)]])
    px, pm = joint.sum(1), joint.sum(0)
    mi = sum(joint[i, j] * math.log(joint[i, j] / (px[i] * pm[j])) for i in range(2) for j in range(2) if joint[i, j] > 0)
    assert ob.record_information(eps) == pytest.approx(mi, rel=1e-10, abs=1e-14)
    assert ob.cycle(eps)["Sigma_cycle"] == pytest.approx(ob.h(eps), rel=1e-6, abs=1e-12)


def test_crossover_time_is_where_sigma_equals_one_bit():
    tx = ob.crossover_tau(lo=0.1, hi=100.0)
    assert ob.erase(tx)["Sigma"] == pytest.approx(math.log(2.0), rel=1e-6)
    assert ob.erase(0.5 * tx)["Sigma"] > math.log(2.0) > ob.erase(2.0 * tx)["Sigma"]
