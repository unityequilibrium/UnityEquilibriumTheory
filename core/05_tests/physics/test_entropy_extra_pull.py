"""Physics tests of wave EN1: entropy assumptions that add a pull."""

from __future__ import annotations

import importlib
import math
import random

import pytest
import sympy as sp

pytestmark = pytest.mark.physics

m = importlib.import_module("core.03_lanes.open_system.uet_entropy_extra_pull")
SUN = 1.98892e30
KPC = 3.0857e19


def test_flat_condition_and_slope() -> None:
    p, q, K, GM, r = sp.symbols("p q K GM r", positive=True)
    V2 = K * (GM / r**2) ** p * r**q * r
    exponent_r = sp.simplify(r * sp.diff(sp.log(V2), r))
    assert sp.solve(exponent_r, q) == [2 * p - 1]
    exponent_M = sp.simplify(GM * sp.diff(sp.log(V2), GM))
    assert sp.simplify(exponent_M - p) == 0  # V^2 ~ M^p, so M ~ V^(2/p)
    centre = m.power_index(m.SLOPE)
    err = centre * m.SLOPE_ERR / m.SLOPE
    assert abs(centre - 0.5) < 2 * err and (1 - centre) / err > 15


def test_geometry_only_entropy_gives_a_pull_linear_in_mass() -> None:
    A, M, G, hb, c, kB, l2 = sp.symbols("A M G hbar c k l2", positive=True)
    S = sp.Function("S")(A)
    N = A / l2                                # bits, l2 = G hbar/c^3
    T = 2 * M * c**2 / (N * kB)               # E = N k T/2
    # displacement law dS/dx = 2 pi k m c/hbar at S = k A/(4 l2), scaled by 4 l2 S'(A)/k for another S
    g = T * 2 * sp.pi * kB * c / hb * 4 * l2 * sp.diff(S, A) / kB
    g = g.subs(l2, G * hb / c**3)
    r = sp.symbols("r", positive=True)
    assert sp.simplify(sp.diff(g, M, 2)) == 0
    einstein = g.subs(S, kB * A * c**3 / (4 * G * hb)).doit().subs(A, 4 * sp.pi * r**2)
    assert sp.simplify(einstein - G * M / r**2) == 0


@pytest.mark.parametrize("seed", range(20))
def test_volume_term_factor_and_flat_speed(seed) -> None:
    rng = random.Random(seed)
    L, r = 1.0, rng.uniform(1e-6, 1.0)
    h = 1e-6 * r
    S = lambda x: math.pi * x**2 + 3 / (4 * L) * 4 / 3 * math.pi * x**3  # noqa: E731  A/4 + s V
    A = lambda x: 4 * math.pi * x**2  # noqa: E731
    dS_dA = (S(r + h) - S(r - h)) / (A(r + h) - A(r - h))
    assert math.isclose(dS_dA, m.volume_entropy_slope(r, L), rel_tol=1e-8)
    assert math.isclose(m.screen_factor(m.volume_entropy_slope(r, L)), 1 + 1.5 * r / L, rel_tol=1e-12)
    M = 10 ** rng.uniform(38, 42)
    R = 10 * KPC
    extra = m.G * M / R**2 * (m.screen_factor(m.volume_entropy_slope(R, m.C / m.H_L)) - 1)
    assert math.isclose(extra * R, m.flat_speed_volume(M) ** 2, rel_tol=1e-6)


def test_de_sitter_unruh_route() -> None:
    g, b, gN = sp.symbols("g b gN", positive=True)
    sol = [s for s in sp.solve(sp.sqrt(g**2 + b**2) - b - gN, g) if s.subs({b: 1, gN: 1}) > 0]
    assert len(sol) == 1 and sp.simplify(sol[0] ** 2 - gN * (gN + 2 * b)) == 0
    assert sp.limit(sol[0] / sp.sqrt(2 * b * gN), gN, 0) == 1        # deep: a0 = 2b
    assert sp.limit(sol[0] - gN, gN, sp.oo) == b                     # high g: constant extra pull
    for x in (1e-14, 1e-10, 1e-3):
        assert math.isclose(math.sqrt(m.ds_unruh(x) ** 2 + m.B_DS**2) - m.B_DS, x, rel_tol=1e-4)
    # the same acceleration from the recorded de Sitter temperature (wave D6)
    k = m.k
    T = k.hbar * m.H_L / (2 * math.pi * k.k)
    assert math.isclose(2 * math.pi * k.c * k.k * T / k.hbar, m.B_DS, rel_tol=1e-12)
    # T^2 - T_dS^2 gives no effect
    assert sp.simplify(sp.sqrt((g**2 + b**2) - b**2) - g) == 0
    assert 8 < 2 * m.B_DS / m.A0_SPARC < 10
    assert (m.A0_SPARC / 2) / m.SATURN_BOUND > 1e4


def test_verlinde_relation_solves_its_integral_equation() -> None:
    M0, s = 1e11 * SUN, 5 * KPC
    profiles = (lambda x: M0 * (x / (x + s)) ** 2,                    # Hernquist-like
                lambda x: M0 * (x / (x + s)) ** 3)                    # shallower centre
    for mass in profiles:
        r = 30 * KPC
        target = mass(r) * 6 * m.A_M_H0 * r / 6
        errs = [abs(m.verlinde_integral(mass, r, n=n) / target - 1) for n in (200, 800, 3200)]
        assert errs[-1] < 1e-5 and errs[0] > 4 * errs[1]
    r = 20 * KPC
    point = m.verlinde(M0, 0.0, r)
    assert math.isclose(point**2, m.A_M_H0 * m.G * M0 / r**2, rel_tol=1e-12)
    uniform = m.verlinde(M0, 3 * M0 / r, r)
    assert math.isclose(uniform / point, 2.0, rel_tol=1e-12)


def test_local_lambda_energy_cannot_pay_inside_the_pay_radius() -> None:
    for M in (1e9 * SUN, 1e11 * SUN):
        rp = m.pay_radius(M)
        md = lambda r: math.sqrt(m.A_M_HL * M / m.G) * r  # noqa: E731
        assert math.isclose(md(rp), m.lambda_mass(rp), rel_tol=1e-10)
        assert md(rp / 10) / m.lambda_mass(rp / 10) > 99
        assert rp > 1000 * KPC
    M = 1e11 * SUN
    assert md(30 * KPC) / m.lambda_mass(30 * KPC) > 1e3
