"""Physics tests for wave NM1 (03_lanes/persistence/uet_burn_gravity.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import pi
from pathlib import Path

import numpy as np
import pytest
import sympy as sp

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


bg = load("persistence/uet_burn_gravity.py")
RNG = np.random.default_rng(8)


@pytest.mark.parametrize("radius", [0.5, 1.0, 3.0])
def test_trapped_light_and_its_walls_have_no_net_stress(radius):
    energy, photons, shell = bg.photon_gas_in_sphere(20000, radius, 30, np.random.default_rng(3))
    assert photons == pytest.approx(energy, rel=1e-9)  # 3 p V = E
    assert shell == pytest.approx(-photons, rel=1e-6)  # exact: impulse x radius per flight is the virial of each photon


def test_light_travel_time_vaidya_acceleration_by_christoffel_symbols():
    u, r, th, ph = sp.symbols("u r theta phi")
    m = sp.Function("m")(u)
    g = sp.Matrix([[-(1 - 2 * m / r), -1, 0, 0], [-1, 0, 0, 0], [0, 0, r**2, 0], [0, 0, 0, (r * sp.sin(th)) ** 2]])
    gi, x = g.inv(), (u, r, th, ph)
    gam = sum(gi[1, k] * (2 * sp.diff(g[k, 0], u) - sp.diff(g[0, 0], x[k])) for k in range(4)) / 2
    # at rest: dr = 0, (du/dtau)^2 = 1 / f, so d^2 r/dtau^2 = -Gamma^r_uu / f
    acc = sp.simplify(gam / (1 - 2 * m / r))
    M, L = sp.symbols("M L", positive=True)
    got = acc.subs(sp.diff(m, u), -L).subs(m, M)
    for mm, ll, rr in RNG.uniform([0.5, 1e-4, 10], [2, 1e-2, 1000], size=(20, 3)):
        want = float(got.subs({M: mm, L: ll, r: rr}))
        assert bg.vaidya_acceleration(mm, ll, rr) == pytest.approx(want, rel=1e-10)


@pytest.mark.parametrize("m,lum,r", [tuple(p) for p in RNG.uniform([0.5, 1e-9, 1e5], [2, 1e-7, 1e6], size=(20, 3))])
def test_flat_halo_speed(m, lum, r):
    # mass now m: m(u) at radius r is the older m + lum r
    acc = bg.vaidya_acceleration(m + lum * r, lum, r)
    assert r * acc == pytest.approx(bg.halo_speed_squared(m, lum, r), rel=1e-4)
    # the same from the active density 2 L / 4 pi r^2
    x = np.linspace(0, r, 2001)
    halo = np.trapezoid(4 * pi * x**2 * 2 * lum / (4 * pi * np.maximum(x, 1e-30) ** 2) * (x > 0), x)
    assert (m + halo) / r == pytest.approx(bg.halo_speed_squared(m, lum, r), rel=1e-3)


def test_sizes():
    share = bg.halo_share(30e3 * bg.PC, bg.GM_SUN / bg.L_SUN)
    assert share == pytest.approx(1.3e-8, rel=0.05)
    lum = bg.luminosity_for_speed(2e5)
    assert lum == pytest.approx(8.1e45, rel=0.01) and lum / bg.L_SUN == pytest.approx(2.1e19, rel=0.02)
    assert bg.rar_factor(1e-12) == pytest.approx(10.9, abs=0.1)
    # share in years: twice crossing time over rest-mass burn time
    cross = 30e3 * bg.PC / bg.C_SI
    rest = bg.GM_SUN / bg.G_SI * bg.C_SI**2 / bg.L_SUN
    assert share == pytest.approx(2 * cross / rest, rel=1e-9)


@pytest.mark.parametrize("r,t,rate,speed", [tuple(p) for p in RNG.uniform([0.1, 1, 1e-4, 1e-3], [1e3, 1e4, 1e-2, 1], size=(30, 4))])
def test_no_speed_makes_more_mass_than_there_was(r, t, rate, speed):
    src, trace = bg.enclosed(r, t, 1.0, rate, speed)
    # independent count: shells emitted at regular times
    n = 200000
    te = (np.arange(n) + 0.5) / n * min(t, 1.0 / rate)
    inside = np.sum(speed * (t - te) < r) * rate * min(t, 1.0 / rate) / n
    if t <= 1.0 / rate:
        assert trace == pytest.approx(inside, rel=1e-3, abs=2e-5)
    assert src + trace <= 1.0 + 1e-12
    assert inside <= 1.0 - src + 1e-9
    w = speed**2 / 3
    eps = 1 - src
    assert (src + (1 + 3 * w) * trace) <= bg.max_boost(eps, w) + 1e-12
    assert bg.max_boost(0.01, 1 / 3) < 1.03 < bg.rar_factor(1e-12)


@pytest.mark.parametrize("eps", [1e-5, 1e-3, 0.1])
@pytest.mark.parametrize("z", [0.5, 3.0, 1000.0])
def test_burn_lowers_the_late_expansion(eps, z):
    h = bg.hubble_after_burn(eps, z, 0.3, 0.7)
    assert h < 1
    assert h - 1 == pytest.approx(-0.5 * 0.3 * eps * z / (1 + z), rel=eps + 1e-6)


def test_spread_burn_agrees_with_the_mean_redshift_and_is_far_too_small():
    zs = np.linspace(0, np.log(6), 20001)
    mean = np.trapezoid(np.exp(-zs), zs) / np.log(6)
    h = bg.hubble_after_spread_burn(1e-3, 0.3, 0.7, 5.0)
    assert h - 1 == pytest.approx(-0.5 * 0.3 * 1e-3 * (1 - mean), rel=1e-3)
    cosmic = abs(bg.hubble_after_burn(5.3e-6 / 0.3, 1e9, 0.3, 0.7) - 1)  # every ash photon lost
    assert cosmic < 3e-6
    assert 5 * 1.04 / 73.04 > 0.07 > 1e4 * cosmic
