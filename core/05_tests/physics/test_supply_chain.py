"""Physics checks for wave SC2: the supply chain and its top (core/03_lanes/persistence/uet_supply_chain.py)."""

from __future__ import annotations

import importlib
from math import log

import numpy as np
import pytest

pytestmark = pytest.mark.physics

sc = importlib.import_module("core.03_lanes.persistence.uet_supply_chain")


def test_chain_books_close_and_match_product_at_random_points():
    rng = np.random.default_rng(11)
    for _ in range(20):
        n = int(rng.integers(1, 7))
        f = list(rng.uniform(0.0, 1.0, n))
        Th = rng.uniform(300.0, 6000.0, n)
        eta = [sc.carnot(th, rng.uniform(3.0, th)) for th in Th]
        P0 = float(rng.uniform(0.1, 1e3))
        out = sc.chain(P0, f, eta)
        assert out["S"][-1] == pytest.approx(sc.chain_closed_form(P0, f, eta), rel=1e-12)
        total = out["S"][-1] + sum(out["uncaptured"]) + sum(out["heat"])
        assert total == pytest.approx(P0, rel=1e-12)
        assert all(b <= a for a, b in zip(out["S"], out["S"][1:]))


def test_closed_step_or_no_temperature_gap_cuts_supply():
    assert sc.chain(5.0, [0.3, 0.0, 0.8], [0.4, 0.5, 0.6])["S"][-1] == 0.0
    assert sc.chain(5.0, [0.3, 0.9], [0.4, sc.carnot(300.0, 300.0)])["S"][-1] == 0.0


def test_fast_rates_track_equilibrium_through_general_path():
    T = 0.3
    x = sc.neutron_share(T, scale=1e7, decay=False, steps=20000)
    assert x == pytest.approx(sc.x_eq(T), rel=1e-4)


def test_no_rates_keep_initial_share_through_general_path():
    x = sc.neutron_share(0.1, scale=0.0, decay=False, steps=200)
    assert x == pytest.approx(sc.x_eq(10.0), rel=1e-13)


def test_trapezoid_converges_at_second_order():
    T_end = sc.t_nuc()
    xs = [sc.neutron_share(T_end, steps=n) for n in (2000, 4000, 8000)]
    ref = sc.neutron_share(T_end, steps=128000)
    e = [abs(v - ref) for v in xs]
    order1 = log(e[0] / e[1]) / log(2.0)
    order2 = log(e[1] / e[2]) / log(2.0)
    assert 1.8 < order1 < 2.2 and 1.8 < order2 < 2.2


def test_faster_expansion_leaves_more_helium_less_fuel():
    hs = [0.8, 0.9, 1.0, 1.1, 1.25]
    Y = [sc.helium_share(h, steps=5000) for h in hs]
    assert all(b > a for a, b in zip(Y, Y[1:]))
    top = [sc.top_store(h) for h in (0.9, 1.0, 1.1)]
    assert top[0] > top[1] > top[2] > 0.0


def test_second_route_field_neff_sensitivity():
    """Extra radiation dN_eff raises g_star by (7/4) dN_eff, so h = sqrt(1 + 7 dN/(4 g*)); the field's
    dY ~ 0.013 dN_eff [recall, BBN reviews] must match the code's dY/dln h within 15%."""
    dN = 1.0
    h = (1.0 + 1.75 * dN / sc.G_STAR) ** 0.5
    dY_code = sc.helium_share(h, steps=20000) - sc.helium_share(1.0, steps=20000)
    assert dY_code == pytest.approx(0.013 * dN, rel=0.15)


def test_sudden_freeze_out_brackets_the_solved_share():
    """Independent route: equilibrium share at the sudden freeze-out temperature, decayed to T_nuc, is near the ODE."""
    from math import exp
    Tf = sc.freeze_temperature()
    Tn = sc.t_nuc()
    # radiation-era time t = 1 / (2 H)
    t = 1.0 / (2.0 * sc.hubble(Tn)) - 1.0 / (2.0 * sc.hubble(Tf))
    x_sudden = sc.x_eq(Tf) * exp(-t / sc.TAU_N)
    x_ode = sc.neutron_share(Tn)
    assert 0.7 < x_sudden / x_ode < 1.3
