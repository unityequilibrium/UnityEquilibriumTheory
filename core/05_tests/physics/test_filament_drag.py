"""Physics checks for wave FD1 (drag on a filament falling along its axis)."""

import sys
from math import exp, log, pi
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_filament_drag as fd  # noqa: E402
import uet_sheet_conduction as fc  # noqa: E402
import uet_shell_modes as sh  # noqa: E402
import uet_spherical_compression as sc  # noqa: E402
import uet_uplift as up  # noqa: E402

pytestmark = pytest.mark.physics


def _state(rng):
    r, v, s = float(rng.uniform(0.2, 1.0)), float(rng.uniform(-2, 2)), float(rng.uniform(-3, -0.01))
    a0, d0 = float(10 ** rng.uniform(-3, -1.5)), float(rng.uniform(1.0, 3.0))
    _, p = sc.profile(1.0)
    d = exp(-0.6 * s)
    a = a0 * (d0 / d) ** (1 / 3) * r ** (p / 3)
    return r, v, s, a0, d0, d, a, p


@pytest.mark.parametrize("seed", range(20))
def test_end_cap_and_side_friction_from_forces(seed):
    # force / mass of a cylinder (radius a, length A a, density rho (1 + delta)) against the code's drag term
    rng = np.random.default_rng(1000 + seed)
    r, v, s, a0, d0, d, a, _ = _state(rng)
    c_end, aspect, c_f = float(rng.uniform(0.5, 1.5)), float(10 ** rng.uniform(1, 3)), float(rng.uniform(0.002, 0.02))
    mass = pi * a**2 * aspect * a * d  # ambient density 1
    force = 0.5 * c_end * v * v * pi * a**2 + 0.5 * c_f * v * v * 2 * pi * a * aspect * a
    c_eq = fd.c_eq_end(c_end, aspect) + fd.c_eq_skin(c_f)
    acc_drag = fd.rhs(0, [r, v, s], 5.0, c_eq, 0.0, a0, d0)[1] - fd.rhs(0, [r, v, s], 5.0, 0.0, 0.0, a0, d0)[1]
    assert acc_drag == pytest.approx(-np.sign(v) * force / mass, rel=1e-10)


@pytest.mark.parametrize("seed", range(20))
def test_viscous_terminal_speed(seed):
    # buoyancy balances viscous shear at v_t = g delta a^2 / (2 nu)
    rng = np.random.default_rng(1100 + seed)
    r, _, s, a0, d0, d, a, p = _state(rng)
    nu0 = float(10 ** rng.uniform(-6, -2))
    delta = d - 1.0
    v_t = -2.0 * r ** -1.0 * delta * a * a / (2.0 * nu0 * r**p)
    assert fd.rhs(0, [r, v_t, s], 5.0, 0.0, nu0, a0, d0)[1] == pytest.approx(0.0, abs=1e-10 * 2.0 * delta / d / r)


@pytest.mark.parametrize("seed", range(20))
def test_no_drag_limit_is_the_uplift_sheet(seed):
    rng = np.random.default_rng(1200 + seed)
    u, R0 = float(10 ** rng.uniform(0.05, 1)), float(10 ** rng.uniform(-0.5, 1.5))
    o1, s1 = fd.evolve(R0, u)
    o2, s2 = sh.sheet_evolve(R0, 1.0, delta0=up.contrast_from_lift(u))
    assert o1 == o2 and s1.t[-1] == pytest.approx(s2.t[-1], rel=1e-5)


@pytest.mark.parametrize("seed", range(20))
def test_sphere_drag_limit_is_the_uplift_blob(seed):
    rng = np.random.default_rng(1300 + seed)
    u, R0 = float(10 ** rng.uniform(0.05, 1)), float(10 ** rng.uniform(-0.5, 1.5))
    o1, s1 = fd.evolve(R0, u, c_eq=sc.C_DRAG)
    o2, s2 = sc.evolve(R0, 0.0, sph=0.0, c=sc.C_DRAG, delta0=up.contrast_from_lift(u))
    assert o1 == o2 and s1.t[-1] == pytest.approx(s2.t[-1], rel=1e-5)


@pytest.mark.parametrize("seed", range(20))
def test_velocity_unit_is_radius_over_free_fall_time(seed):
    rng = np.random.default_rng(1400 + seed)
    kt, r0 = float(rng.uniform(1, 8)), float(rng.uniform(5, 80))
    assert fd.velocity_unit_kms(kt) == pytest.approx(r0 * fc.KPC / fc.free_fall_time(r0 * fc.KPC, kt) / 1e5, rel=1e-12)
