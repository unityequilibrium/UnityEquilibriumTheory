"""Physics tests for wave MC1 (03_lanes/observation/uet_horizon_mode_count.py)."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


mc = load("observation/uet_horizon_mode_count.py")
RNG = np.random.default_rng(1207)


def test_closed_form_event_horizon_matches_direct_integral_at_random_points():
    # derivation check: step 3 closed form against quadrature of the definition, 25 random (a, Q)
    for _ in range(25):
        Q = math.exp(RNG.uniform(1.0, 30.0))
        a = math.exp(RNG.uniform(-math.log(Q) - 3.0, 2.0 * math.log(Q) + 3.0))
        H = lambda x: mc.hubble_toy(x, Q)
        num = mc.event_horizon_numeric(a, H, breaks=(1.0, Q))
        assert abs(num - mc.event_horizon_toy(a, Q)) < 1e-10 * mc.event_horizon_toy(a, Q)


def test_mode_density_is_two_over_three_pi_per_log_k_for_any_horizon():
    # derivation check of step 1: (4 pi r^3/3) k^2 dk/(2 pi^2) at k = 1/r, against the closed count
    for _ in range(20):
        r1, r2 = math.exp(RNG.uniform(-5, 5)), math.exp(RNG.uniform(-5, 5))
        k = np.geomspace(1.0 / r1, 1.0 / r2, 200001)
        dens = (4.0 * math.pi / 3.0) * (1.0 / k) ** 3 * k**2 / (2.0 * math.pi**2)
        num = abs(float(np.sum(0.5 * (dens[1:] + dens[:-1]) * np.diff(k))))
        assert abs(num - mc.modes_crossed(r1, r2)) < 1e-8 * max(1.0, mc.modes_crossed(r1, r2))


def test_de_sitter_limit_event_horizon_equals_hubble_radius_through_general_path():
    # known limit: constant H everywhere; the general quadrature must give chi_h = 1/(aH) exactly
    for _ in range(10):
        h, a = math.exp(RNG.uniform(-3, 3)), math.exp(RNG.uniform(-5, 5))
        num = mc.event_horizon_numeric(a, lambda x: h, breaks=(a * 7.0, a * 50.0))
        assert abs(num - 1.0 / (a * h)) < 1e-10 / (a * h)


def test_event_horizon_shrinks_one_comoving_unit_per_unit_conformal_time():
    # identity of step 2: d chi_h/d eta = (d chi_h/da) a^2 H = -1, toy and LambdaCDM, finite differences
    for _ in range(12):
        Q = math.exp(RNG.uniform(2.0, 12.0))
        for a in (math.exp(RNG.uniform(-math.log(Q), -0.1)), math.exp(RNG.uniform(0.1, math.log(Q) - 0.1)),
                  math.exp(RNG.uniform(math.log(Q) + 0.1, 2 * math.log(Q)))):
            h = 1e-3 * a
            d = (mc.event_horizon_toy(a + h, Q) - mc.event_horizon_toy(a - h, Q)) / (2 * h)
            assert abs(d * a * a * mc.hubble_toy(a, Q) + 1.0) < 1e-5
    for a in (1e-5, 1e-3, 0.3, 1.0, 5.0):
        h = 1e-5 * a
        d = (mc.event_horizon_lcdm(a + h) - mc.event_horizon_lcdm(a - h)) / (2 * h)
        assert abs(d * a * a * mc.hubble_lcdm(a) + 1.0) < 1e-6


def test_hubble_counts_equal_in_three_phases_and_reproduce_padmanabhan():
    # field result reproduced: equal counts (2/3pi) ln Q, and Lambda L_P^2 = 3 exp(-24 pi^2 mu) = 3.4e-122
    # at mu = 1.19 (1210.4174 eq. 10; mu is quoted to two decimals)
    for lnQ in (5.0, 30.0, 70.0):
        c = mc.phase_counts(math.exp(lnQ), "hubble")
        assert max(abs(x - mc.TWO_OVER_3PI * lnQ) for x in c) < 1e-12 * lnQ
    mu = mc.TWO_OVER_3PI * mc.log_q_from_lambda(3.4e-122) / (4.0 * math.pi)
    assert abs(mu - 1.19) < 0.005
    lam = mc.lambda_planck_from_count(4.0 * math.pi * 1.19)
    assert 3.4e-122 / 4.0 < lam < 3.4e-122
    lnQ = mc.log_q_from_lambda(lam)
    assert abs(mc.lambda_planck_from_count(mc.TWO_OVER_3PI * lnQ) - lam) < 1e-12 * lam


def test_event_horizon_counts_in_early_phases_tend_to_log_three_halves_and_log_two():
    # limit Q -> infinity of step 4, through the general count; the late phase equals the Hubble count
    prev = None
    for lnQ in (10.0, 20.0, 40.0, 70.0):
        e = mc.phase_counts(math.exp(lnQ), "event")
        assert abs(e[2] - mc.TWO_OVER_3PI * lnQ) < 1e-12 * lnQ
        err = abs(e[0] - mc.TWO_OVER_3PI * math.log(1.5)) + abs(e[1] - mc.TWO_OVER_3PI * math.log(2.0))
        if prev is not None:
            assert err <= prev
        prev = err
    assert prev < 1e-12


def test_event_horizon_never_readmits_a_mode_while_hubble_radius_does():
    # physics of step 2: the comoving event horizon falls monotonically; the Hubble radius rises in the
    # radiation phase (re-entry)
    Q = math.exp(15.0)
    a = np.exp(np.linspace(-20.0, 35.0, 4001))
    ev = np.array([mc.event_horizon_toy(x, Q) for x in a])
    hb = np.array([mc.hubble_radius_toy(x, Q) for x in a])
    assert np.all(np.diff(ev) < 0)
    assert np.any(np.diff(hb) > 0)


def test_lcdm_event_horizon_quadrature_converges_at_second_order():
    # convergence on three grids (trapezoid in ln a) toward the adaptive quadrature
    ref = mc.event_horizon_lcdm(1e-3)
    errs = [abs(mc.event_horizon_grid(1e-3, n) - ref) for n in (400, 800, 1600)]
    p1, p2 = math.log2(errs[0] / errs[1]), math.log2(errs[1] / errs[2])
    assert 1.8 < p1 < 2.2 and 1.8 < p2 < 2.2


def test_lcdm_post_inflation_count_is_order_a_quarter():
    # number reported in the result: the event horizon shrinks by about 3.8 from the end of inflation to
    # today (N = 0.28), insensitive to when inflation ended once a_end << a_eq
    r1 = mc.lcdm_post_inflation_count(1e-28)
    r2 = mc.lcdm_post_inflation_count(1e-20)
    assert abs(r1["N"] - r2["N"]) < 1e-8
    assert 3.7 < r1["shrink_factor"] < 3.9
    assert abs(r1["chi_h_today"] - 1.1467) < 1e-3
